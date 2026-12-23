
import streamlit as st
from datetime import date
from decimal import Decimal

from services.api_client import api_request

st.set_page_config(page_title="Income Management", page_icon="💵")

st.title("💵 Income Management")

token = st.session_state.get("token")

if not token:
    st.warning("Please log in from the home page first.")
    st.stop()


# Add income
st.subheader("Add Income")

with st.form("income_form"):
    source = st.text_input("Income source")
    amount = st.number_input(
        "Amount (₹)",
        min_value=0.01,
        step=500.0
    )
    expected_date = st.date_input(
        "Expected payment date",
        value=date.today()
    )

    submitted = st.form_submit_button("Add Income")

    if submitted:
        if not source.strip():
            st.error("Please enter an income source.")
        else:
            try:
                api_request(
                    "POST",
                    "/income/",
                    token=token,
                    data={
                        "source": source,
                        "amount": str(Decimal(str(amount))),
                        "expected_date": expected_date.isoformat(),
                        "status": "expected"
                    }
                )
                st.success("Income added successfully.")
                st.rerun()
            except Exception as error:
                st.error(str(error))


# View income
st.divider()
st.subheader("Your Income Entries")

try:
    incomes = api_request("GET", "/income/", token=token)

    if not incomes:
        st.info("No income entries found.")

    for income in incomes:
        with st.expander(
            f"{income['source']} | ₹{income['amount']}"
        ):
            st.write(f"Expected date: {income['expected_date']}")

            status = st.selectbox(
                "Status",
                ["expected", "received", "cancelled"],
                index=["expected", "received", "cancelled"].index(
                    income["status"]
                ),
                key=f"status_{income['id']}"
            )

            if st.button("Update Status", key=f"update_{income['id']}"):
                try:
                    api_request(
                        "PUT",
                        f"/income/{income['id']}",
                        token=token,
                        data={
                            "source": income["source"],
                            "amount": str(income["amount"]),
                            "expected_date": income["expected_date"],
                            "status": status
                        }
                    )
                    st.success("Income updated.")
                    st.rerun()
                except Exception as error:
                    st.error(str(error))

            if st.button("Delete", key=f"delete_{income['id']}"):
                try:
                    api_request(
                        "DELETE",
                        f"/income/{income['id']}",
                        token=token
                    )
                    st.success("Income deleted.")
                    st.rerun()
                except Exception as error:
                    st.error(str(error))

except Exception as error:
    st.error(str(error))
