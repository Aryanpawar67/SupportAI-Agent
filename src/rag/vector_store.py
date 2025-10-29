from __future__ import annotations

import os
import warnings
from typing import Any, Dict, List, Optional, Tuple

# Disable ChromaDB telemetry to suppress warnings
os.environ["ANONYMIZED_TELEMETRY"] = "False"
os.environ["CHROMA_TELEMETRY_IMPLEMENTATION"] = "none"

# Suppress ChromaDB telemetry errors
warnings.filterwarnings("ignore", message=".*Failed to send telemetry.*")
warnings.filterwarnings("ignore", message=".*capture\(\) takes.*")

import chromadb

from src.config import settings
from src.ingestion.embedder import LocalEmbedder


class ChromaVectorStore:
    def __init__(self, collection_name: str = "documents", persist_directory: Optional[str] = None) -> None:
        self.persist_directory = persist_directory or settings.vector_db_path
        self.client = chromadb.PersistentClient(path=self.persist_directory)
        self.collection = self.client.get_or_create_collection(name=collection_name)
        self.embedder = LocalEmbedder()

    def add_texts(self, texts: List[str], metadatas: Optional[List[Dict[str, Any]]] = None, ids: Optional[List[str]] = None) -> None:
        embeddings = self.embedder.embed_texts(texts)
        ids = ids or [f"doc-{i}" for i in range(self.count(), self.count() + len(texts))]
        self.collection.add(documents=texts, embeddings=embeddings, metadatas=metadatas, ids=ids)

    def query(self, query_text: str, k: int = 5) -> List[Tuple[str, float, Dict[str, Any]]]:
        query_embedding = self.embedder.embed_query(query_text)
        results = self.collection.query(query_embeddings=[query_embedding], n_results=k)
        # results: {ids, distances, documents, metadatas}
        docs = results.get("documents", [[]])[0]
        distances = results.get("distances", [[]])[0]
        metadatas = results.get("metadatas", [[]])[0]
        return [(docs[i], distances[i], metadatas[i] if metadatas else {}) for i in range(len(docs))]

    def count(self) -> int:
        return self.collection.count()


