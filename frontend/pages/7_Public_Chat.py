
import requests
import streamlit as st

from components.api import (
    get_public_organizations,
    send_public_question
)


st.set_page_config(
    page_title="Customer Support Chat",
    page_icon="🤖",
    layout="wide"
)

st.title("🤖 Customer Support Assistant")

st.write(
    "Select the company you need help with and ask your question."
)


# Initialize public chat state
if "public_messages" not in st.session_state:
    st.session_state.public_messages = []

if "public_selected_org" not in st.session_state:
    st.session_state.public_selected_org = None


# Load organizations
try:
    response = get_public_organizations()

    if response.status_code != 200:
        st.error("Unable to load organizations.")
        st.stop()

    organizations = response.json().get("organizations", [])

except requests.RequestException:
    st.error("Cannot connect to the backend. Please try again.")
    st.stop()


if not organizations:
    st.warning("No organizations are available yet.")
    st.stop()


# Company selection
selected_organization = st.selectbox(
    "Choose your company",
    organizations,
    format_func=lambda org: org["name"],
    key="public_organization_selector"
)

organization_id = selected_organization["id"]


# Reset conversation when company changes
if st.session_state.public_selected_org != organization_id:
    st.session_state.public_messages = []
    st.session_state.public_selected_org = organization_id


st.caption(
    f"Currently chatting with: {selected_organization['name']}"
)

st.divider()


# Display previous messages in this page session
for message in st.session_state.public_messages:

    with st.chat_message(message["role"]):

        st.write(message["content"])

        if message.get("sources"):
            with st.expander("Document sources"):
                for source in message["sources"]:
                    document = source.get("document", "Unknown")
                    page = source.get("page")

                    if page is not None:
                        st.write(f"{document} — Page {page}")
                    else:
                        st.write(document)


# Customer question
question = st.chat_input("Ask your question...")


if question:

    st.session_state.public_messages.append({
        "role": "user",
        "content": question
    })

    with st.chat_message("user"):
        st.write(question)

    with st.chat_message("assistant"):

        with st.spinner("Searching company documents and generating answer..."):

            try:
                response = send_public_question(
                    organization_id=organization_id,
                    question=question
                )

                if response.status_code == 200:

                    result = response.json()

                    answer = result["answer"]
                    sources = result.get("sources", [])

                    st.write(answer)

                    if sources:
                        with st.expander("Document sources"):
                            for source in sources:
                                document = source.get(
                                    "document",
                                    "Unknown"
                                )
                                page = source.get("page")

                                if page is not None:
                                    st.write(
                                        f"{document} — Page {page}"
                                    )
                                else:
                                    st.write(document)

                    st.session_state.public_messages.append({
                        "role": "assistant",
                        "content": answer,
                        "sources": sources
                    })

                else:
                    st.error(
                        response.json().get(
                            "detail",
                            "Unable to get an answer."
                        )
                    )

            except Exception:
                st.error(
                    "Unable to connect to the chatbot. "
                    "Please check whether the backend and Ollama are running."
                )
