from __future__ import annotations

import os
from dataclasses import dataclass
from dotenv import load_dotenv


load_dotenv()


@dataclass(frozen=True)
class Settings:
    # LLM Backend Selection
    # Options: "openai", "ollama", "rule_based", "auto" (tries ollama first, then rule_based)
    llm_backend: str = os.getenv("LLM_BACKEND", "auto")
    
    # OpenAI API (optional - for paid API)
    openai_api_key: str | None = os.getenv("OPENAI_API_KEY")
    openai_model: str = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
    
    # Ollama (free, local LLM - default fallback)
    ollama_base_url: str = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
    ollama_model: str = os.getenv("OLLAMA_MODEL", "llama3.2")  # or "mistral", "phi3", etc.
    
    # Pinecone (optional - using Chroma by default)
    pinecone_api_key: str | None = os.getenv("PINECONE_API_KEY")
    pinecone_env: str | None = os.getenv("PINECONE_ENV")

    vector_db_path: str = os.getenv("VECTOR_DB_PATH", "./data/embeddings/chroma")
    embeddings_model: str = os.getenv("EMBEDDINGS_MODEL", "all-MiniLM-L6-v2")

    chunk_size: int = int(os.getenv("CHUNK_SIZE", "1000"))
    chunk_overlap: int = int(os.getenv("CHUNK_OVERLAP", "200"))


settings = Settings()


