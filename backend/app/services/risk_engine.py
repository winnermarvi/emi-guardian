
import calendar
from datetime import date, timedelta
from decimal import Decimal


def generate_cashflow_events(
    incomes,
    expenses,
    loans,
    start_date: date,
    projection_days: int = 30,
):
    events = []
    end_date = start_date + timedelta(days=projection_days)

    # Income events
    for income in incomes:
        if (
            income.status == "expected"
            and start_date < income.expected_date <= end_date
        ):
            events.append({
                "date": income.expected_date,
                "type": "income",
                "description": income.source,
                "amount": Decimal(str(income.amount)),
            })

    # Expense events
    for expense in expenses:
        if expense.expense_date > end_date:
            continue

        occurrence_date = expense.expense_date
        original_day = expense.expense_date.day

        while occurrence_date <= end_date:
            if occurrence_date > start_date:
                events.append({
                    "date": occurrence_date,
                    "type": "expense",
                    "description": expense.description,
                    "amount": -Decimal(str(expense.amount)),
                })

            if expense.frequency == "one_time":
                break

            elif expense.frequency == "weekly":
                occurrence_date += timedelta(days=7)

            elif expense.frequency == "monthly":
                # Calculate each occurrence from the original expense date
                months_elapsed = (
                    (occurrence_date.year - expense.expense_date.year) * 12
                    + occurrence_date.month - expense.expense_date.month
                    + 1
                )

                year = expense.expense_date.year + (
                    expense.expense_date.month - 1 + months_elapsed
                ) // 12

                month = (
                    expense.expense_date.month - 1 + months_elapsed
                ) % 12 + 1

                if month > 12:
                    month = 1
                    year += 1

                last_day = calendar.monthrange(year, month)[1]

                occurrence_date = date(
                    year,
                    month,
                    min(original_day, last_day),
                )

            else:
                break

    # Loan EMI events
    for loan in loans:
        if loan.status != "active":
            continue

        occurrence_date = loan.next_due_date

        while occurrence_date <= end_date:
            if occurrence_date > start_date:
                events.append({
                    "date": occurrence_date,
                    "type": "emi",
                    "description": f"{loan.lender_name} EMI",
                    "amount": -Decimal(str(loan.emi_amount)),
                })

            month = occurrence_date.month + 1
            year = occurrence_date.year

            if month > 12:
                month = 1
                year += 1

            last_day = calendar.monthrange(year, month)[1]

            occurrence_date = date(
                year,
                month,
                min(loan.due_day, last_day),
            )

    # Sort events chronologically
    events.sort(key=lambda event: event["date"])

    return events


def calculate_daily_balances(
    current_balance: Decimal,
    start_date: date,
    projection_days: int,
    events: list,
):
    balance = Decimal(str(current_balance))
    daily_balances = []

    events_by_date = {}

    for event in events:
        events_by_date.setdefault(event["date"], []).append(event)

    for day_offset in range(1, projection_days + 1):
        current_date = start_date + timedelta(days=day_offset)

        daily_events = sorted(
            events_by_date.get(current_date, []),
            key=lambda event: event["amount"] > 0,
        )

        for event in daily_events:
            balance += event["amount"]

        daily_balances.append({
            "date": current_date,
            "balance": balance,
        })

    projected_min_balance = min(
        (item["balance"] for item in daily_balances),
        default=Decimal(str(current_balance)),
    )

    return daily_balances, projected_min_balance



def classify_risk(
    projected_min_balance: Decimal,
    safety_buffer: Decimal = Decimal("5000.00"),
):
    projected_min_balance = Decimal(str(projected_min_balance))
    safety_buffer = Decimal(str(safety_buffer))

    if projected_min_balance < 0:
        return "HIGH"

    if projected_min_balance < safety_buffer:
        return "MEDIUM"

    return "LOW"


def generate_risk_reasons(
    current_balance: Decimal,
    start_date: date,
    events: list,
    safety_buffer: Decimal = Decimal("5000.00"),
):
    balance = Decimal(str(current_balance))
    safety_buffer = Decimal(str(safety_buffer))
    risk_reasons = []

    events_by_date = {}

    for event in events:
        events_by_date.setdefault(event["date"], []).append(event)

    for current_date in sorted(events_by_date):
        daily_events = sorted(
            events_by_date[current_date],
            key=lambda event: event["amount"] > 0,
        )

        for event in daily_events:
            balance += event["amount"]

            if event["amount"] >= 0:
                continue

            if balance < safety_buffer:
                if balance < 0:
                    reason = "Projected balance becomes negative after this obligation"
                else:
                    reason = "Projected balance falls below the safety buffer after this obligation"

                risk_reasons.append({
                    "date": current_date.isoformat(),
                    "obligation": event["description"],
                    "amount": abs(event["amount"]),
                    "projected_balance": balance,
                    "shortfall": max(Decimal("0.00"), -balance),
                    "reason": reason,
                })

    return risk_reasons


def generate_recommendations(risk_reasons: list):
    recommendations = []

    if not risk_reasons:
        return ["Your projected balance stays above the safety buffer."]

    for reason in risk_reasons:
        obligation = reason["obligation"]
        shortfall = reason["shortfall"]

        if shortfall > 0:
            recommendations.append(
                f"Arrange an additional ₹{shortfall:.2f} "
                f"before {reason['date']} to cover {obligation}."
            )
        else:
            recommendations.append(
                f"Consider reducing expenses or arranging funds "
                f"before {reason['date']} to maintain your safety buffer "
                f"for {obligation}."
            )

    return list(dict.fromkeys(recommendations))


def analyze_cashflow(
    current_balance: Decimal,
    balance_as_of: date,
    incomes,
    expenses,
    loans,
    projection_days: int = 30,
    safety_buffer: Decimal = Decimal("5000.00"),
):
    events = generate_cashflow_events(
        incomes=incomes,
        expenses=expenses,
        loans=loans,
        start_date=balance_as_of,
        projection_days=projection_days,
    )

    daily_balances, projected_min_balance = calculate_daily_balances(
        current_balance=current_balance,
        start_date=balance_as_of,
        projection_days=projection_days,
        events=events,
    )

    risk_level = classify_risk(
        projected_min_balance,
        safety_buffer,
    )

    risk_reasons = generate_risk_reasons(
        current_balance=current_balance,
        start_date=balance_as_of,
        events=events,
        safety_buffer=safety_buffer,
    )

    recommendations = generate_recommendations(risk_reasons)

    return {
        "risk_level": risk_level,
        "projected_min_balance": projected_min_balance,
        "daily_balances": daily_balances,
        "risk_reasons": risk_reasons,
        "recommendations": recommendations,
    }

