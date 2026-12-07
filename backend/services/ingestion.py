
from pathlib import Path

from backend.services.document_loader import load_pdf
from backend.services.text_splitter import split_documents
from backend.services.vector_store import vector_store


def ingest_document(file_path: str, organization_id: str):

    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError("PDF file not found")

    if path.suffix.lower() != ".pdf":
        raise ValueError("Only PDF files are supported")

    documents = load_pdf(str(path))

    if not documents:
        raise ValueError("No readable content found in PDF")

    chunks = split_documents(documents)

    if not chunks:
        raise ValueError("No text chunks were generated")

    for chunk in chunks:
        chunk.metadata["organization_id"] = organization_id

    vector_store.add_documents(chunks)

    return len(chunks)
