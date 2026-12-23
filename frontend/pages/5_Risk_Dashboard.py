
import streamlit as st
import pandas as pd

from services.api_client import api_request

st.set_page_config(page_title="Risk Dashboard | EMI Guardian", page_icon="🛡️", layout="wide")

st.title("Cash Flow Risk Dashboard")
st.caption("Identify potential EMI shortfalls before they happen.")

token = st.session_state.get("token")

if not token:
    st.warning("Please log in first.")
    st.stop()

# Generate assessment
if st.button("Analyze My Cash Flow", type="primary"):
    try:
        with st.spinner("Analyzing your cash flow..."):
            result = api_request("POST", "/risk/analyze", token)

        st.session_state["latest_risk"] = result
        st.success("Risk assessment completed.")

    except Exception as e:
        st.error(str(e))

# Display latest assessment
result = st.session_state.get("latest_risk")

if result:
    st.divider()
    st.subheader("Latest Assessment")

    risk_level = result["risk_level"]

    if risk_level == "HIGH":
        st.error(f"Risk Level: {risk_level}")
    elif risk_level == "MEDIUM":
        st.warning(f"Risk Level: {risk_level}")
    else:
        st.success(f"Risk Level: {risk_level}")

    col1, col2 = st.columns(2)

    with col1:
        st.metric(
            "Projected Minimum Balance",
            f"₹{float(result['projected_min_balance']):,.2f}",
        )

    with col2:
        st.metric(
            "Projection End Date",
            result["projection_end_date"],
        )

    st.subheader("Why was this risk level assigned?")

    reasons = result.get("risk_reasons", [])

    if reasons:
        for reason in reasons:
            if isinstance(reason, dict):
                st.write(f"**{reason.get('date', 'Date')}**")
                st.write(reason.get("reason", ""))
                if reason.get("shortfall") is not None:
                    st.write(f"Shortfall: ₹{reason['shortfall']}")
                st.divider()
            else:
                st.write(reason)
    else:
        st.info("No specific risk events identified.")

    st.subheader("Recommended Actions")

    recommendations = result.get("recommendations", [])

    if recommendations:
        for recommendation in recommendations:
            st.write(f"• {recommendation}")
    else:
        st.info("No recommendations available.")

else:
    st.info("Click Analyze My Cash Flow to generate your first assessment.")

# Assessment history
st.divider()
st.subheader("Assessment History")

try:
    history = api_request("GET", "/risk/history", token) or []

    if history:
        history_df = pd.DataFrame(history)

        display_columns = [
            column for column in [
                "assessment_date",
                "projection_end_date",
                "risk_level",
                "projected_min_balance",
            ]
            if column in history_df.columns
        ]

        if display_columns:
            st.dataframe(
                history_df[display_columns],
                use_container_width=True,
                hide_index=True,
            )
    else:
        st.info("No previous assessments found.")

except Exception as e:
    st.error(f"Could not load assessment history: {e}")
