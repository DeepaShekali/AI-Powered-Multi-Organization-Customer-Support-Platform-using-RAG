
import streamlit as st

from components.api import send_question, get_chat_history
from components.sidebar import show_sidebar

show_sidebar()

st.title("🤖 AI Customer Support Chatbot")

if not st.session_state.get("token"):
    st.warning("Please log in first.")
    st.stop()


if "messages" not in st.session_state:
    st.session_state.messages = []


# Load previous conversations
if st.button("Load Previous Chats"):

    try:
        response = get_chat_history()

        if response.status_code == 200:

            history = response.json()["history"]

            st.session_state.messages = []

            for chat in reversed(history):

                st.session_state.messages.append({
                    "role": "user",
                    "content": chat["question"]
                })

                st.session_state.messages.append({
                    "role": "assistant",
                    "content": chat["answer"]
                })

            st.rerun()

        else:
            st.error(response.text)

    except Exception as error:
        st.error(f"Unable to load history: {error}")


# Display conversation
for message in st.session_state.messages:

    with st.chat_message(message["role"]):
        st.write(message["content"])


# Ask a question
question = st.chat_input("Ask your question...")

if question:

    st.session_state.messages.append({
        "role": "user",
        "content": question
    })

    with st.chat_message("user"):
        st.write(question)

    with st.chat_message("assistant"):

        with st.spinner("Thinking..."):

            try:
                response = send_question(question)

                if response.status_code == 200:

                    data = response.json()

                    answer = data["answer"]

                    st.write(answer)

                    sources = data.get("sources", [])

                    if sources:

                        st.subheader("Sources")

                        for source in sources:

                            st.write(
                                f"📄 {source['document']} "
                                f"| Page: {source['page']}"
                            )

                    st.session_state.messages.append({
                        "role": "assistant",
                        "content": answer
                    })

                else:
                    st.error(response.text)

            except Exception as error:
                st.error(f"Chat error: {error}")
