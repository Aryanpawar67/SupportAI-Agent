# Data Directory

This directory contains all data for the SupportAI Agent:

- **`knowledge_base/`**: Place your documents here (PDF, MD, TXT, CSV files) for ingestion
- **`embeddings/`**: Chroma DB will automatically create its storage here when you first run the ingestion script

## Usage

1. Add your documents to `knowledge_base/`
2. Run: `python scripts/ingest_data.py`
3. The embeddings will be stored in `embeddings/` automatically

