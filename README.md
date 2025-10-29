# SupportAI Agent 🤖

> **An intelligent customer support assistant using RAG, MCP, and agentic workflows to help support teams respond faster and more accurately.**

[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Status: Active](https://img.shields.io/badge/status-active-success.svg)](https://github.com/Aryanpawar67/SupportAI-Agent)

## 📋 Overview

**SupportAI Agent** is a production-ready AI-powered customer support system that leverages:
- **RAG (Retrieval-Augmented Generation)**: Semantic search over knowledge bases
- **Multi-Backend LLM Support**: OpenAI, Ollama (local), or rule-based fallback
- **Model Context Protocol (MCP)**: Integration with ticket systems (Zendesk, mock backend)
- **Agentic Workflows**: LangChain-powered orchestration for classification, retrieval, and response generation
- **Modern UI**: Streamlit-based web interface with analytics, feedback tracking, and knowledge management

### ✨ Key Features

- **🎯 Intelligent Ticket Classification**: Automatically categorizes tickets by type, urgency, sentiment, and extracts key entities
- **💬 AI-Powered Response Generation**: Generates contextually relevant, professional support responses
- **📚 Knowledge Base Management**: Upload, view, and manage documents with automatic ingestion
- **🔍 Semantic Search**: RAG-based retrieval from historical tickets, FAQs, and documentation
- **📊 Analytics Dashboard**: Track response quality, feedback metrics, and system performance
- **🔄 Feedback Loop**: Accept/reject/regenerate responses with learning from agent feedback
- **🔌 MCP Integration**: Connect with external ticket systems via Model Context Protocol
- **💰 Free Tier Support**: Fully functional with local LLMs (Ollama) or rule-based responses (no API costs)

## 🏗️ Architecture

```
┌─────────────────┐     ┌──────────────┐     ┌─────────────┐
│  Streamlit UI   │────▶│   Support    │────▶│   RAG       │
│  (Frontend)     │     │   Agent      │     │  Retriever  │
└─────────────────┘     └──────────────┘     └─────────────┘
                               │                     │
                               ▼                     ▼
                        ┌──────────────┐     ┌─────────────┐
                        │  Classifier  │     │  Vector DB  │
                        │ (LLM/Rule)   │     │  (ChromaDB) │
                        └──────────────┘     └─────────────┘
                               │
                               ▼
                        ┌──────────────┐
                        │    MCP       │
                        │  Integration │
                        └──────────────┘
```

## 🚀 Quick Start

### Prerequisites

- Python 3.10 or higher
- pip or conda
- (Optional) Ollama for local LLM support

### Installation

1. **Clone the repository**:
```bash
git clone https://github.com/Aryanpawar67/SupportAI-Agent.git
cd SupportAI-Agent
```

2. **Create virtual environment and install dependencies**:
```bash
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

3. **Configure environment** (create `.env` file):

**Option A: Free (Rule-based - No API keys needed)**
```bash
LLM_BACKEND=rule_based
```

**Option B: Free (Ollama - Local LLM)**
```bash
# First install Ollama: https://ollama.ai
# Then pull a model: ollama pull llama3.2

LLM_BACKEND=ollama
OLLAMA_MODEL=llama3.2  # or mistral, phi3, etc.
OLLAMA_BASE_URL=http://localhost:11434
```

**Option C: Paid (OpenAI)**
```bash
OPENAI_API_KEY=sk-...
LLM_BACKEND=openai
OPENAI_MODEL=gpt-4o-mini
```

4. **Ingest sample documents**:
```bash
python scripts/ingest_data.py
```

5. **Launch the Streamlit UI**:
```bash
python run_app.py
# or
streamlit run app/main.py
```

Open http://localhost:8501 in your browser.

## 📖 Usage Examples

### Test the Agent (Command Line)

```bash
python scripts/demo_agent.py
```

### Query via UI

1. Navigate to **"Query Assistant"** page
2. Enter your support query (e.g., "I was charged twice. Can you refund one payment?")
3. View classification results (category, urgency, sentiment, entities)
4. Review AI-generated response with citations
5. Provide feedback or regenerate response

### Sample Queries

- `"I was charged twice. Can you refund one payment?"` → Billing query
- `"How do I export my data?"` → How-to query
- `"The API returns 404 error when I call /users endpoint"` → Technical issue
- `"I'd like to request a dark mode feature"` → Feature request

## 🛠️ Technology Stack

### Core
- **Python 3.10+**: Main language
- **LangChain**: Agent orchestration and LLM integration
- **ChromaDB**: Local vector database for embeddings
- **Sentence-Transformers**: Local embedding model (`all-MiniLM-L6-v2`)
- **Streamlit**: Web UI framework

### LLM Backends
- **OpenAI API**: GPT-4o-mini for classification and generation (paid)
- **Ollama**: Local LLM support (free, recommended)
- **Rule-based**: Keyword-based fallback (free, no setup)

### Integrations
- **Model Context Protocol (MCP)**: Ticket system integration
- **Zendesk API**: Production ticket system (optional)

## 📁 Project Structure

```
SupportAI-Agent/
├── app/                      # Streamlit UI
│   ├── components/           # UI components (query input, knowledge manager, analytics)
│   └── main.py              # Main Streamlit app entry point
├── src/
│   ├── agent/               # Agent orchestration
│   │   ├── classifier.py   # Multi-backend ticket classifier
│   │   ├── orchestrator.py # Main agent coordinator
│   │   ├── tools.py        # LangChain tools (classification, retrieval, generation)
│   │   └── schemas.py      # Pydantic models
│   ├── rag/                 # RAG pipeline
│   │   ├── retriever.py    # Semantic search
│   │   └── vector_store.py # ChromaDB wrapper
│   ├── ingestion/           # Document processing
│   │   ├── document_loader.py
│   │   ├── chunker.py
│   │   └── embedder.py
│   └── config.py           # Configuration management
├── scripts/
│   ├── ingest_data.py       # Knowledge base ingestion script
│   ├── demo_agent.py        # CLI demo
│   └── setup_ollama.py     # Ollama setup helper
├── data/
│   ├── knowledge_base/      # Sample documents (FAQs, guides, tickets)
│   └── embeddings/         # Vector store (auto-generated)
├── requirements.txt
├── support_agent_prd.md    # Product requirements document
└── README.md
```

## 🔄 Implementation Phases

### ✅ Phase 1: Foundation (Complete)
- Document ingestion pipeline
- RAG retrieval system
- Vector database setup

### ✅ Phase 2: Agent & MCP (Complete)
- Multi-backend ticket classification
- AI-powered response generation
- LangChain agent orchestration
- MCP server and client integration

### ✅ Phase 3: UI & Features (Complete)
- Streamlit multi-page dashboard
- Query input interface
- Knowledge base management
- Analytics dashboard
- Feedback collection

### 🚧 Phase 4: Polish & Demo (In Progress)
- Performance optimization
- Enhanced error handling
- Production deployment guide

## 🎯 Features in Detail

### Ticket Classification
- **Categories**: Technical Issue, Billing, How-To, Feature Request, Bug Report, Other
- **Urgency Levels**: Critical, High, Medium, Low
- **Sentiment Analysis**: Positive, Neutral, Negative
- **Entity Extraction**: Error codes, product names, key terms

### Response Generation
- Context-aware responses with citations
- Multiple backends (OpenAI, Ollama, template-based)
- Regeneration support with variation
- Professional tone and formatting

### Knowledge Base Management
- Upload documents (TXT, MD, CSV)
- Automatic chunking and embedding
- Document preview and deletion
- Real-time ingestion status

### Analytics Dashboard
- Query volume over time
- Classification distribution
- Response confidence scores
- Feedback metrics (accept/reject rates)

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📝 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🙏 Acknowledgments

- [LangChain](https://www.langchain.com/) for agent orchestration
- [ChromaDB](https://www.trychroma.com/) for vector storage
- [Ollama](https://ollama.ai/) for local LLM support
- [Streamlit](https://streamlit.io/) for the UI framework

## 📧 Contact

For questions, issues, or contributions, please open an issue on GitHub.

---

**Made with ❤️ for customer support teams**
