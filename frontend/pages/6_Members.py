
import streamlit as st

from components.api import register_member
from components.sidebar import show_sidebar

show_sidebar()

st.title("👥 Organization Member Management")

if not st.session_state.get("token"):
    st.warning("Please log in.")
    st.stop()

if st.session_state.get("role") != "admin":
    st.error("Only organization admins can register members.")
    st.stop()

name = st.text_input("Member Name")
email = st.text_input("Member Email")
password = st.text_input("Temporary Password", type="password")

if st.button("Create Member"):

    if not name or not email or not password:
        st.warning("Please complete all fields.")

    elif len(password) < 8:
        st.warning("Password must contain at least 8 characters.")

    else:
        try:
            response = register_member(name, email, password)

            if response.status_code == 200:
                st.success("Member created successfully!")
                st.json(response.json())
            else:
                st.error(response.json().get("detail", response.text))

        except Exception as error:
            st.error(f"Member registration failed: {error}")
