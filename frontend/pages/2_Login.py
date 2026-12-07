
import streamlit as st

from components.api import login_user
from components.sidebar import show_sidebar


show_sidebar()

st.title("🔐 Login")

email = st.text_input("Email")

password = st.text_input(
    "Password",
    type="password"
)


if st.button("Login"):

    if not email or not password:

        st.warning("Please enter email and password.")

    else:

        try:

            response = login_user(email, password)

            if response.status_code == 200:

                data = response.json()

                st.session_state.token = data["access_token"]

                st.session_state.user_id = data["user_id"]

                st.session_state.organization_id = data["organization_id"]

                st.session_state.role = data["role"]

                st.success("Login successful!")

                st.switch_page("app.py")

            else:

                st.error(
                    response.json().get(
                        "detail",
                        "Login failed"
                    )
                )

        except Exception as error:

            st.error(f"Login failed: {error}")
