
from langchain_ollama import ChatOllama
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser

from backend.services.retriever import get_retriever


# Connect to local Ollama model
llm = ChatOllama(
    model="llama3.2:3b",
    temperature=0
)


# Prompt template
prompt = ChatPromptTemplate.from_template("""
You are an AI customer support assistant.

Answer using only the provided context.

If the answer is not available, say:
"I could not find this information in the organization's documents."

Do not invent information.

Context:
{context}

Question:
{question}

Answer:
""")


def get_answer(question: str, organization_id: str):

    retriever = get_retriever(organization_id)

    # Retrieve relevant document chunks
    documents = retriever.invoke(question)

    if not documents:
        return {
            "answer": "I could not find relevant information in the organization's documents.",
            "sources": []
        }

    # Combine retrieved chunks
    context = "\n\n".join(
        doc.page_content for doc in documents
    )

    # RAG chain
    rag_chain = prompt | llm | StrOutputParser()

    response = rag_chain.invoke({
        "context": context,
        "question": question
    })

    # Collect document sources
    sources = []

    for doc in documents:

        source = doc.metadata.get("source", "Unknown")
        page = doc.metadata.get("page")

        source_info = {
            "document": source.replace("\\", "/").split("/")[-1],
            "page": page + 1 if isinstance(page, int) else None
        }

        if source_info not in sources:
            sources.append(source_info)

    return {
        "answer": response,
        "sources": sources
    }
