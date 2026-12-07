
import streamlit as st

from components.api import get_documents, get_chat_history
from components.sidebar import show_sidebar

show_sidebar()

st.title("📊 Organization Dashboard")

if not st.session_state.get("token"):
    st.warning("Please log in first.")
    st.stop()

st.write(
    f"Organization ID: {st.session_state.organization_id}"
)

col1, col2 = st.columns(2)

try:
    documents_response = get_documents()

    if documents_response.status_code == 200:
        documents = documents_response.json()["documents"]
        col1.metric("Uploaded Documents", len(documents))
    else:
        st.error("Unable to load documents.")

except Exception as error:
    st.error(f"Document error: {error}")


try:
    history_response = get_chat_history()

    if history_response.status_code == 200:
        history = history_response.json()["history"]
        col2.metric("Total Conversations", len(history))
    else:
        st.error("Unable to load chat history.")

except Exception as error:
    st.error(f"History error: {error}")
