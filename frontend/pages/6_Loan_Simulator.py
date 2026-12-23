
import streamlit as st
from decimal import Decimal

from services.api_client import api_request

st.set_page_config(
    page_title="Loan Simulator | EMI Guardian",
    page_icon="🛡️",
    layout="wide",
)

st.title("Loan Savings Simulator")
st.caption("Explore how a lower interest rate could affect your loan costs.")

token = st.session_state.get("token")

if not token:
    st.warning("Please log in first.")
    st.stop()

st.info(
    "This simulator compares hypothetical interest rates. "
    "It does not represent an actual lender offer or guarantee savings."
)

with st.form("loan_simulator_form"):
    principal = st.number_input(
        "Outstanding loan principal (₹)",
        min_value=1.0,
        value=500000.0,
        step=10000.0,
    )

    current_rate = st.number_input(
        "Current annual interest rate (%)",
        min_value=0.0,
        value=12.0,
        step=0.1,
    )

    proposed_rate = st.number_input(
        "Hypothetical proposed interest rate (%)",
        min_value=0.0,
        value=10.0,
        step=0.1,
    )

    tenure = st.number_input(
        "Remaining tenure (months)",
        min_value=1,
        max_value=600,
        value=120,
        step=1,
    )

    submitted = st.form_submit_button("Compare loan offers")

if submitted:
    if proposed_rate >= current_rate:
        st.warning(
            "The proposed rate is not lower than the current rate. "
            "You may not achieve interest savings."
        )

    payload = {
        "principal": str(Decimal(str(principal))),
        "current_interest_rate": str(Decimal(str(current_rate))),
        "proposed_interest_rate": str(Decimal(str(proposed_rate))),
        "tenure_months": int(tenure),
    }

    try:
        with st.spinner("Calculating loan comparison..."):
            result = api_request(
                "POST",
                "/simulator/calculate",
                token,
                payload,
            )

        st.divider()
        st.subheader("Loan Comparison")

        current = result["current_offer"]
        proposed = result["proposed_offer"]

        col1, col2 = st.columns(2)

        with col1:
            st.markdown("### Current loan")
            st.metric("Monthly EMI", f"₹{float(current['monthly_emi']):,.2f}")
            st.metric("Total interest", f"₹{float(current['total_interest']):,.2f}")
            st.metric("Total repayment", f"₹{float(current['total_repayment']):,.2f}")

        with col2:
            st.markdown("### Hypothetical proposed loan")
            st.metric("Monthly EMI", f"₹{float(proposed['monthly_emi']):,.2f}")
            st.metric("Total interest", f"₹{float(proposed['total_interest']):,.2f}")
            st.metric("Total repayment", f"₹{float(proposed['total_repayment']):,.2f}")

        st.divider()
        st.subheader("Potential Savings")

        savings = float(result["interest_savings"])
        emi_difference = float(result["monthly_emi_difference"])

        col1, col2 = st.columns(2)

        with col1:
            st.metric(
                "Interest savings",
                f"₹{savings:,.2f}",
            )

        with col2:
            st.metric(
                "Monthly EMI reduction",
                f"₹{emi_difference:,.2f}",
            )

        if savings > 0:
            st.success(
                f"The hypothetical lower rate could save "
                f"₹{savings:,.2f} in interest over the remaining tenure."
            )
        elif savings == 0:
            st.info("Both offers have the same total interest.")
        else:
            st.warning(
                f"The proposed rate could cost "
                f"₹{abs(savings):,.2f} more in interest."
            )

    except Exception as e:
        st.error(str(e))
