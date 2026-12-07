
import streamlit as st

st.set_page_config(
    page_title="AI Customer Support Platform",
    page_icon="🤖",
    layout="wide"
)

from components.sidebar import show_sidebar


# Initialize session state
if "token" not in st.session_state:
    st.session_state.token = None

if "user_id" not in st.session_state:
    st.session_state.user_id = None

if "organization_id" not in st.session_state:
    st.session_state.organization_id = None

if "role" not in st.session_state:
    st.session_state.role = None

if "messages" not in st.session_state:
    st.session_state.messages = []


# Sidebar
show_sidebar()


# Home page
st.title("🤖 AI Customer Support Platform")

st.header(
    "AI-Powered Multi-Organization Customer Support using RAG"
)

st.write("""
Welcome to our AI-powered customer support platform.

Organizations can upload their PDF documents.
Our RAG-based chatbot retrieves relevant information
from those documents and answers customer questions.
""")

st.divider()

st.subheader("What can you do?")

col1, col2 = st.columns(2)

with col1:
    st.info("🏢 Register your organization and manage members.")
    st.info("📄 Upload and manage PDF documents.")

with col2:
    st.info("💬 Ask questions using the AI chatbot.")
    st.info("📊 View your organization dashboard.")

st.divider()

if st.session_state.token:

    st.success("You are logged in!")

    st.write(f"User ID: {st.session_state.user_id}")
    st.write(f"Organization ID: {st.session_state.organization_id}")
    st.write(f"Role: {st.session_state.role}")

else:

    st.warning("Please register or log in to continue.")

    st.write("Use the Register or Login page from the sidebar.")
