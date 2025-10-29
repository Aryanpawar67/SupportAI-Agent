"""
Knowledge Base Management Component
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

# Add project root to Python path
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

import streamlit as st
from src.config import settings
from src.rag.vector_store import ChromaVectorStore
from src.ingestion.document_loader import discover_files


def render_knowledge_page() -> None:
    """Render the knowledge base management page."""
    # Modern header
    st.title("📚 Knowledge Base Management")
    st.markdown(
        "<div style='font-size: 1.1em; color: #64748b; margin-bottom: 2rem;'>"
        "Upload, manage, and organize your support knowledge base documents"
        "</div>",
        unsafe_allow_html=True
    )
    
    # Tabs for different actions
    tab1, tab2, tab3 = st.tabs(["📊 Overview", "📤 Upload Documents", "🗑️ Manage Documents"])
    
    with tab1:
        render_overview_tab()
    
    with tab2:
        render_upload_tab()
    
    with tab3:
        render_manage_tab()


def render_overview_tab() -> None:
    """Render overview of knowledge base."""
    st.markdown("### 📈 Knowledge Base Overview")
    
    # Get vector store stats
    try:
        store = ChromaVectorStore()
        total_chunks = store.count()
        
        # Enhanced metrics display
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("📊 Total Chunks", f"{total_chunks:,}", help="Number of text chunks in vector database")
        
        # Count files in knowledge base
        kb_root = Path("data/knowledge_base")
        file_paths = discover_files(str(kb_root)) if kb_root.exists() else []
        
        with col2:
            st.metric("📄 Documents", len(file_paths), help="Number of documents in knowledge base")
        
        with col3:
            total_size = sum(
                Path(fp).stat().st_size 
                for fp in file_paths 
                if Path(fp).exists()
            )
            size_mb = total_size / (1024 * 1024)
            st.metric("💾 Total Size", f"{size_mb:.2f} MB", help="Total size of all documents")
        
        with col4:
            st.metric("🗄️ Vector DB", "Chroma", help="Vector database backend")
        
        # Show ingested documents with better formatting
        st.markdown("---")
        st.markdown("### 📚 Document Library")
        
        if file_paths:
            st.success(f"✅ Found {len(file_paths)} document(s) in knowledge base")
            
            for i, file_path in enumerate(file_paths, 1):
                with st.container():
                    file_name = Path(file_path).name
                    file_path_obj = Path(file_path)
                    file_size = file_path_obj.stat().st_size if file_path_obj.exists() else 0
                    file_size_kb = file_size / 1024
                    
                    col1, col2, col3 = st.columns([3, 1, 1])
                    with col1:
                        st.markdown(f"**{i}. {file_name}**")
                        st.caption(f"📍 `{file_path}`")
                    with col2:
                        st.metric("Size", f"{file_size_kb:.1f} KB" if file_size_kb < 1024 else f"{file_size_kb/1024:.2f} MB")
                    with col3:
                        st.markdown("<br>", unsafe_allow_html=True)
                        st.success("✅ Indexed")
                    
                    if i < len(file_paths):
                        st.markdown("---")
        else:
            st.info("ℹ️ **No documents found.** Upload documents using the \"Upload Documents\" tab to get started!")
        
        # Ingestion instructions with better formatting
        st.markdown("---")
        with st.expander("📖 How to Add Documents to Knowledge Base", expanded=False):
            st.markdown("""
            ### Three Ways to Add Documents:
            
            1. **📤 Upload via UI** (Recommended)
               - Use the "Upload Documents" tab above
               - Select files and upload directly
               - Click "Ingest Now" to index them
            
            2. **📁 File System Method**
               - Place files in `data/knowledge_base/` directory
               - Run ingestion script: `python scripts/ingest_data.py`
            
            3. **💻 Command Line**
               ```bash
               python scripts/ingest_data.py
               ```
            
            ### Supported File Formats:
            - 📄 `.txt` - Plain text files
            - 📝 `.md` - Markdown documents  
            - 📑 `.pdf` - PDF documents
            - 📊 `.csv` - CSV data files
            """)
    except Exception as e:
        st.error(f"Error loading knowledge base: {e}")
        st.info("Make sure you have ingested documents using `python scripts/ingest_data.py`")


def render_upload_tab() -> None:
    """Render document upload interface."""
    st.markdown("### 📤 Upload New Documents")
    st.markdown("Upload support documents, FAQs, guides, and other knowledge base files.")
    
    uploaded_files = st.file_uploader(
        "Choose files to upload",
        type=["txt", "md", "pdf", "csv"],
        accept_multiple_files=True,
        help="Select one or more documents to add to your knowledge base. Supported formats: .txt, .md, .pdf, .csv"
    )
    
    if uploaded_files:
        # Show file preview
        st.markdown(f"**📋 {len(uploaded_files)} file(s) selected:**")
        
        with st.container():
            for i, uploaded_file in enumerate(uploaded_files, 1):
                file_size_kb = len(uploaded_file.getbuffer()) / 1024
                st.markdown(f"{i}. **{uploaded_file.name}** ({file_size_kb:.1f} KB)")
        
        st.markdown("---")
        
        col1, col2 = st.columns([1, 1])
        with col1:
            upload_only = st.button("📤 Upload Only", type="primary", use_container_width=True)
        with col2:
            upload_and_ingest = st.button("🔄 Upload & Ingest", type="secondary", use_container_width=True)
        
        if upload_only or upload_and_ingest:
            kb_root = Path("data/knowledge_base")
            kb_root.mkdir(parents=True, exist_ok=True)
            
            uploaded_count = 0
            uploaded_names = []
            
            with st.spinner("📤 Uploading files..."):
                for uploaded_file in uploaded_files:
                    try:
                        # Save file
                        file_path = kb_root / uploaded_file.name
                        with open(file_path, "wb") as f:
                            f.write(uploaded_file.getbuffer())
                        
                        uploaded_count += 1
                        uploaded_names.append(uploaded_file.name)
                        st.success(f"✅ Saved: {uploaded_file.name}")
                    except Exception as e:
                        st.error(f"❌ Failed to upload {uploaded_file.name}: {e}")
            
            if uploaded_count > 0:
                st.balloons()
                st.success(f"🎉 Successfully uploaded {uploaded_count} file(s)!")
                
                if upload_and_ingest:
                    st.info("🔄 Now indexing uploaded files...")
                    ingest_uploaded_files()
                else:
                    st.info("💡 **Next Step**: Click '🔄 Ingest Now' below to index these files and make them searchable.")
                    
                    if st.button("🔄 Ingest Now", type="primary", use_container_width=True, key="ingest_after_upload"):
                        ingest_uploaded_files()


def render_manage_tab() -> None:
    """Render document management interface."""
    st.markdown("### 🗑️ Manage Existing Documents")
    st.markdown("View, delete, or manage documents in your knowledge base.")
    
    kb_root = Path("data/knowledge_base")
    if not kb_root.exists():
        st.warning("⚠️ Knowledge base directory not found.")
        return
    
    file_paths = discover_files(str(kb_root))
    
    if not file_paths:
        st.info("ℹ️ No documents found. Upload documents using the \"Upload Documents\" tab.")
        return
    
    st.success(f"📚 Found {len(file_paths)} document(s) in knowledge base")
    st.markdown("---")
    
    # Show files with delete option in a better layout
    for i, file_path in enumerate(file_paths, 1):
        file_name = Path(file_path).name
        file_path_obj = Path(file_path)
        file_size = file_path_obj.stat().st_size if file_path_obj.exists() else 0
        file_size_kb = file_size / 1024
        
        with st.container():
            col1, col2, col3 = st.columns([3, 1, 1])
            with col1:
                st.markdown(f"**{i}. {file_name}**")
                st.caption(f"📍 `{file_path}`")
            with col2:
                st.metric("Size", f"{file_size_kb:.1f} KB" if file_size_kb < 1024 else f"{file_size_kb/1024:.2f} MB")
            with col3:
                st.markdown("<br>", unsafe_allow_html=True)
                if st.button("🗑️ Delete", key=f"delete_{file_name}", use_container_width=True):
                    try:
                        file_path_obj.unlink()
                        st.success(f"✅ Deleted: {file_name}")
                        st.info("🔄 Please refresh the page to see updated list.")
                        if hasattr(st, "rerun"):
                            st.rerun()
                        else:
                            st.experimental_rerun()
                    except Exception as e:
                        st.error(f"❌ Failed to delete: {e}")
            
            if i < len(file_paths):
                st.markdown("---")


def ingest_uploaded_files() -> None:
    """Ingest recently uploaded files."""
    import subprocess
    
    with st.spinner("🔄 Processing and indexing documents... This may take a moment."):
        try:
            result = subprocess.run(
                ["python", "scripts/ingest_data.py"],
                capture_output=True,
                text=True,
                cwd=Path(__file__).parent.parent.parent,
            )
            
            if result.returncode == 0:
                st.success("✅ Documents ingested successfully! They are now searchable in the knowledge base.")
                if result.stdout:
                    with st.expander("📋 View ingestion log"):
                        st.code(result.stdout)
                st.balloons()
            else:
                st.error("❌ Failed to ingest documents. Please check the error details below.")
                st.code(result.stderr)
        except Exception as e:
            st.error(f"❌ Error running ingestion: {e}")
            st.exception(e)

