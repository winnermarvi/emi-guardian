
import streamlit as st

from services.api_client import api_request

st.set_page_config(
    page_title="EMI Guardian",
    page_icon="🛡️",
    layout="wide"
)

if "token" not in st.session_state:
    st.session_state.token = None

if "user" not in st.session_state:
    st.session_state.user = None

st.title("🛡️ EMI Guardian")
st.caption("Your financial safety dashboard.")

if st.session_state.token:
    st.success(f"Welcome, {st.session_state.user['full_name']}!")

    if st.button("Logout"):
        st.session_state.token = None
        st.session_state.user = None
        st.rerun()

else:
    login_tab, register_tab = st.tabs(["Login", "Register"])

    with login_tab:
        st.subheader("Welcome back")

        email = st.text_input("Email", key="login_email")
        password = st.text_input(
            "Password",
            type="password",
            key="login_password"
        )

        if st.button("Login", use_container_width=True):
            try:
                result = api_request(
                    "POST",
                    "/auth/login",
                    data={
                        "email": email,
                        "password": password
                    }
                )

                st.session_state.token = result["access_token"]

                user = api_request(
                    "GET",
                    "/auth/me",
                    token=st.session_state.token
                )

                st.session_state.user = user
                st.rerun()

            except Exception as error:
                st.error(str(error))

    with register_tab:
        st.subheader("Create your account")

        full_name = st.text_input("Full name", key="register_name")
        reg_email = st.text_input("Email", key="register_email")
        reg_password = st.text_input(
            "Password",
            type="password",
            key="register_password"
        )

        if st.button("Register", use_container_width=True):
            try:
                api_request(
                    "POST",
                    "/auth/register",
                    data={
                        "full_name": full_name,
                        "email": reg_email,
                        "password": reg_password
                    }
                )

                st.success("Registration successful. Please log in.")

            except Exception as error:
                st.error(str(error))
