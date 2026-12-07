
import streamlit as st

from components.api import register_organization
from components.sidebar import show_sidebar

show_sidebar()

st.title("📝 Organization Registration")

st.subheader("Organization Details")

organization_name = st.text_input("Organization Name")

organization_email = st.text_input("Organization Email")

st.subheader("Admin Account Details")

admin_name = st.text_input("Admin Name")

admin_email = st.text_input("Admin Email")

password = st.text_input(
    "Password",
    type="password"
)

if st.button("Register Organization"):

    if not all([
        organization_name,
        organization_email,
        admin_name,
        admin_email,
        password
    ]):

        st.warning("Please fill in all fields.")

    elif len(password) < 8:

        st.warning("Password must contain at least 8 characters.")

    else:

        try:

            response = register_organization(
                organization_name,
                organization_email,
                admin_name,
                admin_email,
                password
            )

            if response.status_code == 200:

                data = response.json()

                st.session_state.token = data["access_token"]
                st.session_state.user_id = data["user_id"]
                st.session_state.organization_id = data["organization_id"]
                st.session_state.role = data["role"]

                st.success("Organization and admin created successfully!")

                st.switch_page("app.py")

            else:

                st.error(response.json().get("detail", response.text))

        except Exception as error:

            st.error(f"Registration failed: {error}")
