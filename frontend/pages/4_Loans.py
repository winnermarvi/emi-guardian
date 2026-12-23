
import streamlit as st
from datetime import date
from decimal import Decimal

from services.api_client import api_request

st.set_page_config(page_title="Loans | EMI Guardian", page_icon="🛡️")

st.title("Loan Management")
st.caption("Track your active and closed loans.")

token = st.session_state.get("token")

if not token:
    st.warning("Please log in first.")
    st.stop()

# Add loan
st.subheader("Add a loan")

with st.form("add_loan_form"):
    lender_name = st.text_input("Lender name")
    principal_amount = st.number_input("Principal amount (₹)", min_value=0.01, step=1000.0)
    emi_amount = st.number_input("Monthly EMI (₹)", min_value=0.01, step=100.0)
    interest_rate = st.number_input("Annual interest rate (%)", min_value=0.0, step=0.1)
    due_day = st.number_input("EMI due day", min_value=1, max_value=31, step=1)
    next_due_date = st.date_input("Next EMI date", value=date.today())
    status = st.selectbox("Loan status", ["active", "closed"])

    submitted = st.form_submit_button("Add loan")

    if submitted:
        if not lender_name.strip():
            st.error("Please enter the lender name.")
        else:
            payload = {
                "lender_name": lender_name.strip(),
                "principal_amount": str(Decimal(str(principal_amount))),
                "emi_amount": str(Decimal(str(emi_amount))),
                "interest_rate": str(Decimal(str(interest_rate))),
                "due_day": int(due_day),
                "next_due_date": next_due_date.isoformat(),
                "status": status,
            }

            try:
                api_request("POST", "/loans/", token, payload)
                st.success("Loan added successfully.")
                st.rerun()
            except Exception as e:
                st.error(str(e))

st.divider()

# View loans
st.subheader("Your loans")

try:
    loans = api_request("GET", "/loans/", token) or []

    if not loans:
        st.info("No loans added yet.")

    for loan in loans:
        with st.expander(
            f"{loan['lender_name']} | EMI: ₹{loan['emi_amount']} | {loan['status'].upper()}"
        ):
            st.write(f"Principal: ₹{loan['principal_amount']}")
            st.write(f"Interest rate: {loan['interest_rate']}%")
            st.write(f"Due day: {loan['due_day']}")
            st.write(f"Next due date: {loan['next_due_date']}")

            with st.form(f"update_loan_{loan['id']}"):
                new_lender = st.text_input(
                    "Lender name",
                    value=loan["lender_name"],
                    key=f"lender_{loan['id']}",
                )
                new_principal = st.number_input(
                    "Principal amount (₹)",
                    min_value=0.01,
                    value=float(loan["principal_amount"]),
                    step=1000.0,
                    key=f"principal_{loan['id']}",
                )
                new_emi = st.number_input(
                    "Monthly EMI (₹)",
                    min_value=0.01,
                    value=float(loan["emi_amount"]),
                    step=100.0,
                    key=f"emi_{loan['id']}",
                )
                new_interest = st.number_input(
                    "Interest rate (%)",
                    min_value=0.0,
                    value=float(loan["interest_rate"]),
                    step=0.1,
                    key=f"interest_{loan['id']}",
                )
                new_due_day = st.number_input(
                    "EMI due day",
                    min_value=1,
                    max_value=31,
                    value=int(loan["due_day"]),
                    step=1,
                    key=f"due_day_{loan['id']}",
                )
                new_due_date = st.date_input(
                    "Next EMI date",
                    value=date.fromisoformat(loan["next_due_date"]),
                    key=f"due_date_{loan['id']}",
                )
                new_status = st.selectbox(
                    "Status",
                    ["active", "closed"],
                    index=["active", "closed"].index(loan["status"]),
                    key=f"status_{loan['id']}",
                )

                update_submitted = st.form_submit_button("Update loan")

                if update_submitted:
                    if not new_lender.strip():
                        st.error("Please enter the lender name.")
                    else:
                        payload = {
                            "lender_name": new_lender.strip(),
                            "principal_amount": str(Decimal(str(new_principal))),
                            "emi_amount": str(Decimal(str(new_emi))),
                            "interest_rate": str(Decimal(str(new_interest))),
                            "due_day": int(new_due_day),
                            "next_due_date": new_due_date.isoformat(),
                            "status": new_status,
                        }

                        try:
                            api_request(
                                "PUT",
                                f"/loans/{loan['id']}",
                                token,
                                payload,
                            )
                            st.success("Loan updated successfully.")
                            st.rerun()
                        except Exception as e:
                            st.error(str(e))

            if st.button("Delete loan", key=f"delete_{loan['id']}"):
                try:
                    api_request("DELETE", f"/loans/{loan['id']}", token)
                    st.success("Loan deleted successfully.")
                    st.rerun()
                except Exception as e:
                    st.error(str(e))

except Exception as e:
    st.error(str(e))
