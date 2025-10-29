# Ollama Setup Guide

Quick guide to set up Ollama for better-quality AI responses (still 100% free!).

## Quick Setup (5 minutes)

### Step 1: Install Ollama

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

### Step 2: Pull a Model

```bash
# Start Ollama (runs as background service)
ollama serve

# In another terminal, download a recommended model:
ollama pull llama3.2
```

**Recommended models:**
- `llama3.2` (2B, ~1.3GB) - Best balance of speed and quality ⭐ **RECOMMENDED**
- `phi3` (3.8B, ~2.3GB) - Faster, good quality
- `mistral` (7B, ~4.1GB) - Better quality, slower
- `llama3` (8B, ~4.7GB) - Best quality, slowest

### Step 3: Run Setup Script

```bash
python scripts/setup_ollama.py
```

This script will:
- ✅ Check if Ollama is installed
- ✅ Verify Ollama server is running
- ✅ List available models
- ✅ Test the connection
- ✅ Update your `.env` file automatically

### Step 4: Update .env (if not auto-updated)

```bash
LLM_BACKEND=ollama
OLLAMA_MODEL=llama3.2
OLLAMA_BASE_URL=http://localhost:11434
```

### Step 5: Test It!

```bash
# Test with demo
python scripts/demo_agent.py

# Or run the UI
python run_app.py
```

## Verify It's Working

1. **Check Ollama is running:**
   ```bash
   curl http://localhost:11434/api/tags
   ```

2. **Test a model directly:**
   ```bash
   ollama run llama3.2 "Hello, how are you?"
   ```

3. **Check in the UI:**
   - In Streamlit sidebar, you should see "🆓 Free local LLM" or "Backend: ollama"
   - Responses should be more natural and context-aware than rule-based

## Troubleshooting

### "Connection refused" error
- Make sure Ollama is running: `ollama serve`
- Check it's accessible: `curl http://localhost:11434/api/tags`

### "Model not found" error
- Pull the model: `ollama pull llama3.2`
- Check available models: `ollama list`
- Update `.env` with the correct model name

### Slow responses
- Try a smaller model: `ollama pull phi3` (faster)
- Or use rule-based for instant responses: `LLM_BACKEND=rule_based`

### langchain-ollama not installed
```bash
pip install langchain-ollama
```

## Comparison

| Feature | Rule-Based | Ollama | OpenAI |
|---------|-----------|--------|--------|
| **Cost** | Free | Free | Paid |
| **Speed** | Instant | ~1-3s | ~1-2s |
| **Quality** | Basic templates | Good LLM | Excellent |
| **Setup** | None | Install Ollama | API Key |
| **Offline** | Yes | Yes | No |

## Next Steps

Once Ollama is working:
- ✅ You'll get better classification accuracy
- ✅ More natural, context-aware responses
- ✅ Better handling of complex queries
- ✅ Still 100% free and private!

Enjoy your improved AI support agent! 🚀

