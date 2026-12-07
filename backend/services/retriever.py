from backend.services.vector_store import vector_store


def get_retriever(organization_id: str):

    return vector_store.as_retriever(
        search_type="similarity",
        search_kwargs={
            "k": 5,
            "filter": {
                "organization_id": organization_id
            }
        }
    )