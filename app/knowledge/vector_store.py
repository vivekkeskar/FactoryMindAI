import json
import os
from functools import lru_cache
from pathlib import Path
from threading import Lock

from langchain_chroma import Chroma
from langchain_core.documents import Document

from app.core.config import BASE_DIR
from app.services.nvidia_service import get_embeddings

KNOWLEDGE_FILE = BASE_DIR / "app/knowledge/maintenance.json"


def load_documents() -> list[Document]:
    records = json.loads(
        KNOWLEDGE_FILE.read_text(encoding="utf-8")
    )

    return [
        Document(
            page_content=f"{item['title']}\n{item['content']}",
            metadata={
                "source": item["id"],
                "title": item["title"],
                "category": item["category"],
            },
        )
        for item in records
    ]


@lru_cache(maxsize=1)
def get_vector_store() -> Chroma:
    directory = Path(
        os.getenv("CHROMA_PATH", "data/chroma")
    )

    if not directory.is_absolute():
        directory = BASE_DIR / directory

    directory.mkdir(parents=True, exist_ok=True)

    return Chroma(
        collection_name="factory_maintenance_v1",
        embedding_function=get_embeddings(),
        persist_directory=str(directory),
    )


def index_knowledge() -> int:
    documents = load_documents()

    ids = [
        document.metadata["source"]
        for document in documents
    ]

    get_vector_store().add_documents(
        documents=documents,
        ids=ids,
    )

    return len(documents)


_index_lock = Lock()


def ensure_knowledge_indexed() -> int:
    with _index_lock:
        store = get_vector_store()
        documents = load_documents()

        expected_ids = {
            document.metadata["source"]
            for document in documents
        }

        existing_ids = set(
            store.get(include=[])["ids"]
        )

        if not expected_ids.issubset(existing_ids):
            index_knowledge()

        return len(expected_ids)
