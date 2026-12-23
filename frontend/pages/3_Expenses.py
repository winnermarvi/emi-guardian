
import streamlit as st
from datetime import date
from decimal import Decimal

from services.api_client import api_request

st.set_page_config(page_title="Expense Management", page_icon="💸")

st.title("💸 Expense Management")

token = st.session_state.get("token")

if not token:
    st.warning("Please log in from the home page first.")
    st.stop()


st.subheader("Add Expense")

with st.form("expense_form"):
    description = st.text_input("Expense description")

    amount = st.number_input(
        "Amount (₹)",
        min_value=0.01,
        step=100.0
    )

    expense_date = st.date_input(
        "Expense date",
        value=date.today()
    )

    frequency = st.selectbox(
        "Frequency",
        ["one_time", "weekly", "monthly"],
        format_func=lambda value: value.replace("_", " ").title()
    )

    submitted = st.form_submit_button("Add Expense")

    if submitted:
        if not description.strip():
            st.error("Please enter an expense description.")
        else:
            try:
                api_request(
                    "POST",
                    "/expenses/",
                    token=token,
                    data={
                        "description": description,
                        "amount": str(Decimal(str(amount))),
                        "expense_date": expense_date.isoformat(),
                        "frequency": frequency
                    }
                )

                st.success("Expense added successfully.")
                st.rerun()

            except Exception as error:
                st.error(str(error))


st.divider()
st.subheader("Your Expenses")

try:
    expenses = api_request("GET", "/expenses/", token=token)

    if not expenses:
        st.info("No expenses found.")

    for expense in expenses:
        with st.expander(
            f"{expense['description']} | ₹{expense['amount']}"
        ):
            st.write(f"Date: {expense['expense_date']}")

            new_description = st.text_input(
                "Description",
                value=expense["description"],
                key=f"description_{expense['id']}"
            )

            new_amount = st.number_input(
                "Amount (₹)",
                min_value=0.01,
                value=float(expense["amount"]),
                key=f"amount_{expense['id']}"
            )

            new_date = st.date_input(
                "Expense date",
                value=date.fromisoformat(expense["expense_date"]),
                key=f"date_{expense['id']}"
            )

            frequencies = ["one_time", "weekly", "monthly"]

            new_frequency = st.selectbox(
                "Frequency",
                frequencies,
                index=frequencies.index(expense["frequency"]),
                key=f"frequency_{expense['id']}"
            )

            if st.button("Update Expense", key=f"update_{expense['id']}"):
                try:
                    api_request(
                        "PUT",
                        f"/expenses/{expense['id']}",
                        token=token,
                        data={
                            "description": new_description,
                            "amount": str(Decimal(str(new_amount))),
                            "expense_date": new_date.isoformat(),
                            "frequency": new_frequency
                        }
                    )

                    st.success("Expense updated.")
                    st.rerun()

                except Exception as error:
                    st.error(str(error))

            if st.button("Delete Expense", key=f"delete_{expense['id']}"):
                try:
                    api_request(
                        "DELETE",
                        f"/expenses/{expense['id']}",
                        token=token
                    )

                    st.success("Expense deleted.")
                    st.rerun()

                except Exception as error:
                    st.error(str(error))

except Exception as error:
    st.error(str(error))
