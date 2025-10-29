from __future__ import annotations

from typing import List

from sentence_transformers import SentenceTransformer

from src.config import settings


class LocalEmbedder:
    """Local embedding model using sentence-transformers - completely free, no API calls."""
    
    def __init__(self, model_name: str | None = None) -> None:
        self.model_name = model_name or settings.embeddings_model
        print(f"Loading embedding model: {self.model_name} (this may take a moment on first run)...")
        self.model = SentenceTransformer(self.model_name)
        print("✓ Model loaded successfully")

    def embed_texts(self, texts: List[str]) -> List[List[float]]:
        if not texts:
            return []
        # sentence-transformers can handle batch processing efficiently
        # Use convert_to_numpy=True to get numpy arrays, then convert to lists
        embeddings = self.model.encode(texts, convert_to_numpy=True, show_progress_bar=False)
        # Convert numpy arrays to list of lists of floats
        return embeddings.tolist()

    def embed_query(self, text: str) -> List[float]:
        embedding = self.model.encode(text, convert_to_numpy=True, show_progress_bar=False)
        # Ensure we get a 1D array and convert to list
        if embedding.ndim > 1:
            embedding = embedding[0]
        return embedding.tolist()


