
import streamlit as st


def show_sidebar():

    with st.sidebar:

        st.title("🤖 Customer Support")

        if st.session_state.get("token"):

            st.success(
                f"Logged in as: {st.session_state.get('role', 'user')}"
            )

            st.page_link("app.py", label="Home", icon="🏠")

            st.page_link(
                "pages/3_Dashboard.py",
                label="Dashboard",
                icon="📊"
            )

            st.page_link(
                "pages/4_Upload_Documents.py",
                label="Documents",
                icon="📄"
            )

            st.page_link(
                "pages/5_Chat.py",
                label="AI Chatbot",
                icon="💬"
            )

            if st.session_state.get("role") == "admin":
                st.page_link(
                    "pages/6_Members.py",
                    label="Manage Members",
                    icon="👥"
                )

            st.divider()

            if st.button("Logout", use_container_width=True):

                for key in [
                    "token",
                    "user_id",
                    "organization_id",
                    "role",
                    "messages"
                ]:
                    st.session_state.pop(key, None)

                st.rerun()

        else:

            st.page_link("app.py", label="Home", icon="🏠")

            st.page_link(
                "pages/1_Register.py",
                label="Register",
                icon="📝"
            )

            st.page_link(
                "pages/2_Login.py",
                label="Login",
                icon="🔐"
            )
