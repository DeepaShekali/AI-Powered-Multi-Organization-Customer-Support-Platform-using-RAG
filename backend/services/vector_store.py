
from langchain_chroma import Chroma

from backend.services.embeddings import embeddings

vector_store = Chroma(
    collection_name="customer_support",
    embedding_function=embeddings,
    persist_directory="./vector_db"
)
