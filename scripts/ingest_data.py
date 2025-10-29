from __future__ import annotations

import os
import sys
from pathlib import Path

# Disable ChromaDB telemetry to suppress warnings
os.environ["ANONYMIZED_TELEMETRY"] = "False"
os.environ["CHROMA_TELEMETRY_IMPLEMENTATION"] = "none"

# Suppress ChromaDB telemetry error messages
import warnings
warnings.filterwarnings("ignore", message=".*Failed to send telemetry.*")
warnings.filterwarnings("ignore", message=".*capture\(\) takes.*")

# Add project root to Python path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from src.config import settings
from src.ingestion.document_loader import discover_files, load_file
from src.ingestion.chunker import chunk_text
from src.rag.vector_store import ChromaVectorStore


def main() -> None:
    kb_root = Path("data/knowledge_base")
    kb_root.mkdir(parents=True, exist_ok=True)
    Path(settings.vector_db_path).mkdir(parents=True, exist_ok=True)

    file_paths = discover_files(str(kb_root))
    if not file_paths:
        print("No documents found in data/knowledge_base. Add files and re-run.")
        return

    print(f"Discovered {len(file_paths)} files. Ingesting...")
    store = ChromaVectorStore()

    for file_path in file_paths:
        try:
            text = load_file(file_path)
            chunks = chunk_text(text, settings.chunk_size, settings.chunk_overlap)
            metadatas = [
                {
                    "source": str(file_path),
                    "chunk_index": i,
                    "source_type": Path(file_path).suffix.lower().lstrip("."),
                    "title": Path(file_path).name,
                }
                for i in range(len(chunks))
            ]
            store.add_texts(chunks, metadatas=metadatas)
            print(f"Indexed {len(chunks)} chunks from {file_path}")
        except Exception as e:
            print(f"Failed to ingest {file_path}: {e}")

    print(f"Done. Collection size: {store.count()} chunks")


if __name__ == "__main__":
    main()


