
import streamlit as st

from components.api import (
    upload_pdf,
    get_documents,
    delete_document
)

from components.sidebar import show_sidebar

show_sidebar()

st.title("📄 Document Management")

if not st.session_state.get("token"):
    st.warning("Please log in.")
    st.stop()

is_admin = st.session_state.get("role") == "admin"

if is_admin:

    st.subheader("Upload PDF")

    uploaded_file = st.file_uploader(
        "Choose a PDF document",
        type=["pdf"]
    )

    if st.button("Upload Document"):

        if uploaded_file is None:
            st.warning("Please select a PDF.")

        else:
            try:
                response = upload_pdf(uploaded_file)

                if response.status_code == 200:
                    st.success("PDF uploaded successfully!")
                    st.json(response.json())
                else:
                    st.error(response.text)

            except Exception as error:
                st.error(f"Upload failed: {error}")

else:
    st.info("You can view your organization's documents.")

st.divider()

st.subheader("Organization Documents")

try:

    response = get_documents()

    if response.status_code == 200:

        documents = response.json()["documents"]

        if not documents:
            st.info("No documents uploaded yet.")

        for document in documents:

            filename = document["filename"]

            col1, col2 = st.columns([3, 1])

            with col1:
                st.write(filename)
                st.caption(
                    f"Size: {document['size_bytes']} bytes"
                )

            if is_admin:
                with col2:

                    if st.button("Delete", key=filename):

                        delete_response = delete_document(filename)

                        if delete_response.status_code == 200:
                            st.success("Document deleted.")
                            st.rerun()
                        else:
                            st.error(delete_response.text)

    else:
        st.error(response.text)

except Exception as error:
    st.error(f"Unable to load documents: {error}")
