from app.knowledge.vector_store import (
    ensure_knowledge_indexed,
    get_vector_store,
)


class MaintenanceRetriever:
    def search(self, query: str, limit: int = 3) -> list[dict]:
        if not query.strip():
            raise ValueError("Search query cannot be empty")

        if not 1 <= limit <= 8:
            raise ValueError("Limit must be between 1 and 8")

        ensure_knowledge_indexed()

        documents = get_vector_store().similarity_search(
            query=query,
            k=limit,
        )

        return [
            {
                "source": document.metadata["source"],
                "title": document.metadata["title"],
                "category": document.metadata["category"],
                "content": document.page_content,
            }
            for document in documents
        ]
