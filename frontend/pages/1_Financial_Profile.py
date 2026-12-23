
import streamlit as st
from datetime import date
from decimal import Decimal

from services.api_client import api_request

st.set_page_config(page_title="Financial Profile", page_icon="💰")

st.title("💰 Financial Profile")
st.write("Set your current available bank balance.")

token = st.session_state.get("token")

if not token:
    st.warning("Please log in from the home page first.")
    st.stop()

try:
    profile = api_request("GET", "/profile", token=token)

    current_balance = Decimal(str(profile["current_balance"]))
    balance_date = date.fromisoformat(profile["balance_as_of"])

except Exception as error:
    if "Financial profile not found" in str(error):
        current_balance = Decimal("0.00")
        balance_date = date.today()
    else:
        st.error(str(error))
        st.stop()

with st.form("financial_profile_form"):
    balance = st.number_input(
        "Current bank balance (₹)",
        min_value=-10000000.0,
        max_value=100000000.0,
        value=float(current_balance),
        step=500.0,
    )

    as_of_date = st.date_input(
        "Balance accurate as of",
        value=balance_date,
        max_value=date.today(),
    )

    submitted = st.form_submit_button("Save Profile")

    if submitted:
        try:
            api_request(
                "PUT",
                "/profile",
                token=token,
                data={
                    "current_balance": str(Decimal(str(balance))),
                    "balance_as_of": as_of_date.isoformat(),
                },
            )
            st.success("Financial profile saved successfully.")
        except Exception as error:
            st.error(str(error))
