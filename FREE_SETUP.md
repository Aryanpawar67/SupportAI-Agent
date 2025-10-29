# Free Setup Guide (No OpenAI Credits Needed)

This guide shows you how to use SupportAI Agent completely free, without any API costs.

## Quick Start (Rule-Based - Zero Setup)

1. Set your `.env` file:
```bash
LLM_BACKEND=rule_based
```

2. Run the demo:
```bash
python scripts/demo_agent.py
```

That's it! The system will use:
- ✅ **Rule-based classification** (keyword matching)
- ✅ **Template-based responses** (using retrieved context)
- ✅ **Free local embeddings** (sentence-transformers)
- ✅ **Free vector DB** (Chroma, local)

**No API calls, no costs, no external services needed!**

## Better Quality with Ollama (Still Free!)

For better classification and response quality, use Ollama (free local LLM):

### 1. Install Ollama

**macOS:**
```bash
brew install ollama
```

**Linux:**
```bash
curl -fsSL https://ollama.ai/install.sh | sh
```

**Windows:**
Download from https://ollama.ai/download

### 2. Start Ollama and Pull a Model

```bash
# Start Ollama (runs as a local server)
ollama serve

# In another terminal, pull a small model (recommended: llama3.2 or phi3)
ollama pull llama3.2
# or
ollama pull phi3  # Smaller, faster
```

### 3. Configure Your .env

```bash
LLM_BACKEND=ollama
OLLAMA_MODEL=llama3.2
OLLAMA_BASE_URL=http://localhost:11434  # Default, can omit
```

### 4. Test It

```bash
python scripts/demo_agent.py
```

## Comparison

| Feature | Rule-Based | Ollama | OpenAI |
|---------|-----------|--------|--------|
| **Cost** | Free | Free | Paid |
| **Setup** | None | Install Ollama | API Key |
| **Quality** | Basic | Good | Excellent |
| **Speed** | Instant | ~1-3s | ~1-2s |
| **Classification** | Keyword matching | LLM-based | LLM-based |
| **Responses** | Template | LLM-generated | LLM-generated |

## Recommended Models for Ollama

- **llama3.2** (2B): Fast, good quality, ~1.3GB
- **phi3** (3.8B): Very fast, good quality, ~2.3GB
- **mistral** (7B): Better quality, slower, ~4.1GB
- **llama3** (8B): Best quality, slowest, ~4.7GB

For support ticket classification, **llama3.2** or **phi3** are perfect - fast and accurate enough.

## Troubleshooting

### Ollama Connection Error

If you see "Connection refused" errors:

1. Make sure Ollama is running: `ollama serve`
2. Check if the model is pulled: `ollama list`
3. Test Ollama directly: `ollama run llama3.2 "Hello"`

### Auto-Detection

If you don't set `LLM_BACKEND`, the system auto-detects:
1. If `OPENAI_API_KEY` is set → uses OpenAI
2. Else if Ollama is running → uses Ollama
3. Else → uses rule-based (free)

This ensures it always works, even without any configuration!

## Example .env for Free Setup

```bash
# Use rule-based (no setup needed)
LLM_BACKEND=rule_based

# Or use Ollama (better quality)
# LLM_BACKEND=ollama
# OLLAMA_MODEL=llama3.2

# Vector DB (local, free)
VECTOR_DB_PATH=./data/embeddings/chroma

# Embeddings (local, free)
EMBEDDINGS_MODEL=all-MiniLM-L6-v2
```

No API keys needed! 🎉

