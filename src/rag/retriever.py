from __future__ import annotations

from typing import List, Tuple, Dict, Any

from src.rag.vector_store import ChromaVectorStore


class Retriever:
    def __init__(self, vector_store: ChromaVectorStore | None = None) -> None:
        self.store = vector_store or ChromaVectorStore()

    def retrieve(self, query: str, k: int = 5) -> List[Tuple[str, float, Dict[str, Any]]]:
        return self.store.query(query_text=query, k=k)


