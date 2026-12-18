import os
from functools import lru_cache

from dotenv import load_dotenv
from langchain_nvidia_ai_endpoints import (
    ChatNVIDIA,
    NVIDIAEmbeddings,
)

from app.core.config import BASE_DIR

load_dotenv(BASE_DIR / ".env")


def required_setting(name: str) -> str:
    value = os.getenv(name, "").strip()

    if not value:
        raise RuntimeError(f"Missing configuration: {name}")

    return value


@lru_cache(maxsize=1)
def get_llm() -> ChatNVIDIA:
    return ChatNVIDIA(
        model=required_setting("NVIDIA_MODEL"),
        api_key=required_setting("NVIDIA_API_KEY"),
        temperature=0.2,
        max_tokens=2048,
    )


@lru_cache(maxsize=1)
def get_embeddings() -> NVIDIAEmbeddings:
    return NVIDIAEmbeddings(
        model=required_setting("NVIDIA_EMBEDDING_MODEL"),
        api_key=required_setting("NVIDIA_API_KEY"),
    )
