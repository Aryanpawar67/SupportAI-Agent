"""
SupportAI Agent - Main Streamlit Application

Phase 3: UI & Features
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

# Disable ChromaDB telemetry
os.environ["ANONYMIZED_TELEMETRY"] = "False"
os.environ["CHROMA_TELEMETRY_IMPLEMENTATION"] = "none"
import warnings
warnings.filterwarnings("ignore", message=".*Failed to send telemetry.*")
warnings.filterwarnings("ignore", message=".*capture\(\) takes.*")

# Add project root to Python path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

import streamlit as st
from src.agent.orchestrator import SupportAgent
from src.rag.retriever import Retriever

# Load custom CSS
def load_css() -> None:
    """Load custom CSS styles."""
    css_path = Path(__file__).parent / "styles.css"
    if css_path.exists():
        with open(css_path) as f:
            st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

# Page config with modern settings
st.set_page_config(
    page_title="SupportAI Agent | AI Support Assistant",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded",
    menu_items={
        'Get Help': None,
        'Report a bug': None,
        'About': "SupportAI Agent - AI-powered customer support assistant with RAG capabilities"
    }
)

# Initialize session state
if "agent" not in st.session_state:
    st.session_state.agent = None
if "feedback_history" not in st.session_state:
    st.session_state.feedback_history = []
if "query_history" not in st.session_state:
    st.session_state.query_history = []


def initialize_agent() -> None:
    """Initialize the support agent if not already done."""
    if st.session_state.agent is None:
        with st.spinner("Initializing SupportAI Agent..."):
            try:
                retriever = Retriever()
                st.session_state.agent = SupportAgent(retriever=retriever)
                backend = os.getenv("LLM_BACKEND", "auto")
                if backend == "ollama":
                    # Check if Ollama is actually running
                    try:
                        import httpx
                        httpx.get("http://localhost:11434/api/tags", timeout=2)
                        st.success("✓ Agent initialized successfully (Ollama backend)")
                    except Exception:
                        st.warning("⚠️ Ollama server not running. Using rule-based fallback. Start Ollama with: `ollama serve`")
                        st.info("💡 Tip: To use Ollama, run `ollama serve` in another terminal, or set `LLM_BACKEND=rule_based` in `.env`")
                else:
                    st.success("✓ Agent initialized successfully")
            except Exception as e:
                error_msg = str(e)
                if "Connection refused" in error_msg or "[Errno 61]" in error_msg:
                    st.error("❌ Ollama connection failed")
                    st.info("**Solution:** Start Ollama server or switch to rule-based mode:")
                    st.code("""
# Option 1: Start Ollama
ollama serve

# Option 2: Use rule-based (no setup needed)
# Add to .env: LLM_BACKEND=rule_based
                    """)
                else:
                    st.error(f"Failed to initialize agent: {e}")
                st.stop()


def main() -> None:
    """Main application entry point."""
    # Load custom CSS
    load_css()
    
    # Enhanced Sidebar with modern design
    with st.sidebar:
        st.markdown(
            """
            <div style='text-align: center; padding: 1rem 0;'>
                <h1 style='color: white; margin: 0;'>🤖 SupportAI</h1>
                <p style='color: #cbd5e1; margin: 0.5rem 0 0 0; font-size: 0.9em;'>AI Support Assistant</p>
            </div>
            """,
            unsafe_allow_html=True
        )
        st.markdown("---")
        
        # Navigation with icons
        st.markdown("### 🧭 Navigation")
        page = st.radio(
            "Choose a page:",
            ["💬 Query Assistant", "📚 Knowledge Base", "📊 Analytics"],
            index=0,
            label_visibility="collapsed"
        )
        
        st.markdown("---")
        
        # Backend info with enhanced styling
        backend = os.getenv("LLM_BACKEND", "auto")
        st.markdown("### ⚙️ System Status")
        
        if backend == "rule_based":
            st.success("✅ **Mode:** Rule-Based\n\n🆓 Free (no API costs)")
        elif backend == "ollama":
            st.info("🤖 **Mode:** Ollama\n\n🆓 Free local LLM")
        elif backend == "openai":
            st.warning("🤖 **Mode:** OpenAI\n\n💰 Paid API")
        else:
            st.info(f"🤖 **Mode:** {backend}\n\n🔄 Auto-detected")
        
        st.markdown("---")
        
        # Quick stats in sidebar
        query_count = len(st.session_state.get("query_history", []))
        feedback_count = len(st.session_state.get("feedback_history", []))
        
        st.markdown("### 📈 Quick Stats")
        col1, col2 = st.columns(2)
        with col1:
            st.metric("Queries", query_count)
        with col2:
            st.metric("Feedback", feedback_count)
        
        st.markdown("---")
        
        # Footer info
        st.markdown(
            """
            <div style='text-align: center; padding: 1rem 0; font-size: 0.85em; color: #94a3b8;'>
                <p>SupportAI Agent v1.0</p>
                <p>Powered by AI & RAG</p>
            </div>
            """,
            unsafe_allow_html=True
        )
    
    # Initialize agent
    initialize_agent()
    
    # Route to appropriate page
    if "Query Assistant" in page:
        from app.components.query_input import render_query_page
        render_query_page(st.session_state.agent)
    elif "Knowledge Base" in page:
        from app.components.knowledge_manager import render_knowledge_page
        render_knowledge_page()
    elif "Analytics" in page:
        from app.components.analytics import render_analytics_page
        render_analytics_page()


if __name__ == "__main__":
    main()

