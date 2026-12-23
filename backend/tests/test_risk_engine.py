
from datetime import date
from decimal import Decimal
from types import SimpleNamespace

from app.services.risk_engine import generate_cashflow_events

from app.services.risk_engine import (
    generate_cashflow_events,
    calculate_daily_balances,
)

from app.services.risk_engine import (
    generate_cashflow_events,
    calculate_daily_balances,
    classify_risk,
    generate_risk_reasons,
    generate_recommendations,
    analyze_cashflow,
)


def test_expected_income_generates_event():
    incomes = [
        SimpleNamespace(
            status="expected",
            expected_date=date(2027, 1, 5),
            source="Freelance payment",
            amount=Decimal("15000.00"),
        )
    ]

    events = generate_cashflow_events(
        incomes=incomes,
        expenses=[],
        loans=[],
        start_date=date(2027, 1, 1),
    )

    assert len(events) == 1
    assert events[0]["type"] == "income"
    assert events[0]["amount"] == Decimal("15000.00")



def test_cancelled_income_is_excluded():
    incomes = [
        SimpleNamespace(
            status="cancelled",
            expected_date=date(2027, 1, 5),
            source="Cancelled payment",
            amount=Decimal("10000.00"),
        )
    ]

    events = generate_cashflow_events(
        incomes, [], [], date(2027, 1, 1)
    )

    assert events == []


def test_one_time_expense_generates_event():
    expenses = [
        SimpleNamespace(
            expense_date=date(2027, 1, 5),
            frequency="one_time",
            description="Electricity",
            amount=Decimal("2000.00"),
        )
    ]

    events = generate_cashflow_events(
        [], expenses, [], date(2027, 1, 1)
    )

    assert len(events) == 1
    assert events[0]["amount"] == Decimal("-2000.00")


def test_weekly_expense_generates_repeated_events():
    expenses = [
        SimpleNamespace(
            expense_date=date(2027, 1, 2),
            frequency="weekly",
            description="Groceries",
            amount=Decimal("1000.00"),
        )
    ]

    events = generate_cashflow_events(
        [], expenses, [], date(2027, 1, 1), 21
    )

    assert len(events) == 3


def test_monthly_expense_handles_month_end():
    expenses = [
        SimpleNamespace(
            expense_date=date(2027, 1, 31),
            frequency="monthly",
            description="Rent",
            amount=Decimal("12000.00"),
        )
    ]

    events = generate_cashflow_events(
        [], expenses, [], date(2027, 1, 1), 90
    )

    assert [event["date"] for event in events] == [
        date(2027, 1, 31),
        date(2027, 2, 28),
        date(2027, 3, 31),
    ]


def test_closed_loan_is_excluded():
    loans = [
        SimpleNamespace(
            status="closed",
            next_due_date=date(2027, 1, 5),
            lender_name="HDFC",
            emi_amount=Decimal("12000.00"),
            due_day=5,
        )
    ]

    events = generate_cashflow_events(
        [], [], loans, date(2027, 1, 1)
    )

    assert events == []


def test_multiple_events_on_same_date_are_preserved():
    incomes = [
        SimpleNamespace(
            status="expected",
            expected_date=date(2027, 1, 5),
            source="Salary",
            amount=Decimal("20000.00"),
        )
    ]

    expenses = [
        SimpleNamespace(
            expense_date=date(2027, 1, 5),
            frequency="one_time",
            description="Rent",
            amount=Decimal("10000.00"),
        )
    ]

    events = generate_cashflow_events(
        incomes, expenses, [], date(2027, 1, 1)
    )

    assert len(events) == 2
    assert all(event["date"] == date(2027, 1, 5) for event in events)


def test_daily_balance_with_income_and_expense():
    events = [
        {
            "date": date(2027, 1, 5),
            "type": "income",
            "amount": Decimal("10000.00"),
        },
        {
            "date": date(2027, 1, 5),
            "type": "expense",
            "amount": Decimal("-3000.00"),
        },
    ]

    daily_balances, minimum = calculate_daily_balances(
        Decimal("5000.00"),
        date(2027, 1, 1),
        5,
        events,
    )

    assert daily_balances[-1]["balance"] == Decimal("12000.00")
    assert minimum == Decimal("5000.00")


def test_daily_balance_with_multiple_emis():
    events = [
        {
            "date": date(2027, 1, 5),
            "type": "emi",
            "amount": Decimal("-4000.00"),
        },
        {
            "date": date(2027, 1, 5),
            "type": "emi",
            "amount": Decimal("-3000.00"),
        },
    ]

    daily_balances, minimum = calculate_daily_balances(
        Decimal("10000.00"),
        date(2027, 1, 1),
        5,
        events,
    )

    assert daily_balances[-1]["balance"] == Decimal("3000.00")
    assert minimum == Decimal("3000.00")


def test_daily_balance_can_become_negative():
    events = [
        {
            "date": date(2027, 1, 5),
            "type": "emi",
            "amount": Decimal("-12000.00"),
        }
    ]

    daily_balances, minimum = calculate_daily_balances(
        Decimal("5000.00"),
        date(2027, 1, 1),
        5,
        events,
    )

    assert daily_balances[-1]["balance"] == Decimal("-7000.00")
    assert minimum == Decimal("-7000.00")



def test_high_risk_classification():
    assert classify_risk(Decimal("-1000.00")) == "HIGH"


def test_medium_risk_classification():
    assert classify_risk(Decimal("3000.00")) == "MEDIUM"


def test_low_risk_classification():
    assert classify_risk(Decimal("10000.00")) == "LOW"


def test_zero_balance_is_medium_risk():
    assert classify_risk(Decimal("0.00")) == "MEDIUM"


def test_exact_safety_buffer_is_low_risk():
    assert classify_risk(Decimal("5000.00")) == "LOW"


def test_risk_reason_when_safety_buffer_is_breached():
    events = [
        {
            "date": date(2027, 1, 5),
            "type": "emi",
            "description": "HDFC EMI",
            "amount": Decimal("-7000.00"),
        }
    ]

    reasons = generate_risk_reasons(
        Decimal("8000.00"),
        date(2027, 1, 1),
        events,
    )

    assert len(reasons) == 1
    assert reasons[0]["obligation"] == "HDFC EMI"
    assert reasons[0]["projected_balance"] == Decimal("1000.00")
    assert reasons[0]["shortfall"] == Decimal("0.00")


def test_risk_reason_when_balance_becomes_negative():
    events = [
        {
            "date": date(2027, 1, 5),
            "type": "emi",
            "description": "Personal Loan EMI",
            "amount": Decimal("-7000.00"),
        }
    ]

    reasons = generate_risk_reasons(
        Decimal("5000.00"),
        date(2027, 1, 1),
        events,
    )

    assert len(reasons) == 1
    assert reasons[0]["projected_balance"] == Decimal("-2000.00")
    assert reasons[0]["shortfall"] == Decimal("2000.00")


def test_multiple_obligations_generate_separate_reasons():
    events = [
        {
            "date": date(2027, 1, 5),
            "type": "expense",
            "description": "Rent",
            "amount": Decimal("-6000.00"),
        },
        {
            "date": date(2027, 1, 6),
            "type": "emi",
            "description": "Car EMI",
            "amount": Decimal("-3000.00"),
        },
    ]

    reasons = generate_risk_reasons(
        Decimal("10000.00"),
        date(2027, 1, 1),
        events,
    )

    assert len(reasons) == 2
    assert reasons[0]["obligation"] == "Rent"
    assert reasons[0]["projected_balance"] == Decimal("4000.00")
    assert reasons[1]["obligation"] == "Car EMI"
    assert reasons[1]["projected_balance"] == Decimal("1000.00")



def test_recommendation_when_no_risk_exists():
    recommendations = generate_recommendations([])

    assert len(recommendations) == 1
    assert "above the safety buffer" in recommendations[0]


def test_recommendation_for_buffer_breach():
    risk_reasons = [
        {
            "date": "2027-01-05",
            "obligation": "Rent",
            "amount": Decimal("6000.00"),
            "projected_balance": Decimal("4000.00"),
            "shortfall": Decimal("0.00"),
            "reason": "Projected balance falls below the safety buffer",
        }
    ]

    recommendations = generate_recommendations(risk_reasons)

    assert len(recommendations) == 1
    assert "safety buffer" in recommendations[0]


def test_recommendation_for_negative_balance():
    risk_reasons = [
        {
            "date": "2027-01-05",
            "obligation": "HDFC EMI",
            "amount": Decimal("12000.00"),
            "projected_balance": Decimal("-5000.00"),
            "shortfall": Decimal("5000.00"),
            "reason": "Projected balance becomes negative",
        }
    ]

    recommendations = generate_recommendations(risk_reasons)

    assert len(recommendations) == 1
    assert "5000.00" in recommendations[0]
    assert "HDFC EMI" in recommendations[0]


def test_duplicate_recommendations_are_removed():
    risk_reasons = [
        {
            "date": "2027-01-05",
            "obligation": "Rent",
            "amount": Decimal("6000.00"),
            "projected_balance": Decimal("4000.00"),
            "shortfall": Decimal("0.00"),
            "reason": "Buffer breach",
        },
        {
            "date": "2027-01-05",
            "obligation": "Rent",
            "amount": Decimal("6000.00"),
            "projected_balance": Decimal("4000.00"),
            "shortfall": Decimal("0.00"),
            "reason": "Buffer breach",
        },
    ]

    recommendations = generate_recommendations(risk_reasons)

    assert len(recommendations) == 1



def test_analyze_cashflow_low_risk():
    result = analyze_cashflow(
        current_balance=Decimal("20000.00"),
        balance_as_of=date(2027, 1, 1),
        incomes=[],
        expenses=[],
        loans=[],
    )

    assert result["risk_level"] == "LOW"
    assert result["projected_min_balance"] == Decimal("20000.00")
    assert result["risk_reasons"] == []


def test_analyze_cashflow_medium_risk():
    expenses = [
        SimpleNamespace(
            expense_date=date(2027, 1, 5),
            frequency="one_time",
            description="Rent",
            amount=Decimal("17000.00"),
        )
    ]

    result = analyze_cashflow(
        current_balance=Decimal("20000.00"),
        balance_as_of=date(2027, 1, 1),
        incomes=[],
        expenses=expenses,
        loans=[],
    )

    assert result["risk_level"] == "MEDIUM"
    assert result["projected_min_balance"] == Decimal("3000.00")
    assert len(result["risk_reasons"]) == 1


def test_analyze_cashflow_high_risk():
    loans = [
        SimpleNamespace(
            status="active",
            next_due_date=date(2027, 1, 5),
            lender_name="HDFC",
            emi_amount=Decimal("25000.00"),
            due_day=5,
        )
    ]

    result = analyze_cashflow(
        current_balance=Decimal("10000.00"),
        balance_as_of=date(2027, 1, 1),
        incomes=[],
        expenses=[],
        loans=loans,
    )

    assert result["risk_level"] == "HIGH"
    assert result["projected_min_balance"] == Decimal("-15000.00")
    assert len(result["risk_reasons"]) == 1

def test_monthly_expense_preserves_original_day_after_february():
    expense = SimpleNamespace(
        expense_date=date(2027, 1, 31),
        description="Rent",
        amount=Decimal("1000.00"),
        frequency="monthly",
    )

    events = generate_cashflow_events(
        incomes=[],
        expenses=[expense],
        loans=[],
        start_date=date(2027, 1, 1),
        projection_days=90,
    )

    expense_dates = [
        event["date"]
        for event in events
        if event["type"] == "expense"
    ]

    assert expense_dates == [
        date(2027, 1, 31),
        date(2027, 2, 28),
        date(2027, 3, 31),
    ]