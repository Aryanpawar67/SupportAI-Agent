"""
Query Input and Response Display Component
"""
from __future__ import annotations

import streamlit as st
from src.agent.orchestrator import SupportAgent
from src.agent.schemas import AgentResponse


def render_query_page(agent: SupportAgent | None) -> None:
    """Render the main query input and response page."""
    # Modern header with better styling
    col_header1, col_header2 = st.columns([3, 1])
    with col_header1:
        st.title("🤖 AI Support Assistant")
        st.markdown(
            "<div style='font-size: 1.1em; color: #64748b; margin-bottom: 2rem;'>"
            "Transform customer queries into intelligent responses with AI-powered analysis"
            "</div>",
            unsafe_allow_html=True
        )
    with col_header2:
        if st.session_state.query_history:
            st.metric("Total Queries", len(st.session_state.query_history))
    
    if agent is None:
        st.error("⚠️ Agent not initialized. Please check the sidebar for errors.")
        return
    
    # Query input section with modern card design
    st.markdown("### 💬 Customer Query Input")
    with st.container():
        query = st.text_area(
            "Enter support query or ticket text:",
            height=150,
            placeholder="Example: My database keeps disconnecting every few hours. Error code: CONN_TIMEOUT",
            key="query_input",
            help="Paste or type the customer's support query, ticket description, or issue report here",
        )
        
        # Action buttons row
        col1, col2, col3 = st.columns([2, 1, 3])
        with col1:
            analyze_button = st.button("🔍 Analyze & Generate Response", type="primary", use_container_width=True)
        with col2:
            if st.session_state.query_history:
                st.caption(f"📊 {len(st.session_state.query_history)} processed")
        with col3:
            pass  # Spacer
    
    # Handle regenerate flag
    if st.session_state.get("regenerate", False):
        # Get the last query from history or use current input
        last_query = None
        if st.session_state.query_history:
            last_query = st.session_state.query_history[-1]["query"]
        elif query:
            last_query = query
        else:
            # No query available, can't regenerate
            st.warning("No query to regenerate. Please enter a query first.")
            st.session_state.regenerate = False
        
        if last_query:
            with st.spinner("🔄 Regenerating response..."):
                try:
                    # Pass regenerate=True to get a different response
                    result = agent.process_query(last_query, regenerate=True)
                    st.session_state.last_result = result
                    # Update the last entry in history with new result
                    if st.session_state.query_history:
                        st.session_state.query_history[-1]["result"] = result
                    else:
                        st.session_state.query_history.append({
                            "query": last_query,
                            "result": result,
                            "timestamp": st.session_state.get("current_time", "now"),
                        })
                    display_results(result)
                    st.session_state.regenerate = False
                except Exception as e:
                    st.error(f"Error regenerating response: {e}")
                    st.exception(e)
                    st.session_state.regenerate = False
    
    # Process query
    elif analyze_button and query:
        with st.spinner("Analyzing query and generating response..."):
            try:
                result = agent.process_query(query)
                st.session_state.last_result = result
                st.session_state.query_history.append({
                    "query": query,
                    "result": result,
                    "timestamp": st.session_state.get("current_time", "now"),
                })
                
                # Display results
                display_results(result)
                
            except Exception as e:
                st.error(f"Error processing query: {e}")
                st.exception(e)
    
    # Display last result if available
    elif "last_result" in st.session_state:
        display_results(st.session_state.last_result)
    
    # Query history with modern card layout
    if st.session_state.query_history:
        with st.expander("📜 Query History", expanded=False):
            st.markdown(f"**Showing last 10 of {len(st.session_state.query_history)} queries**")
            for i, entry in enumerate(reversed(st.session_state.query_history[-10:]), 1):
                with st.container():
                    col1, col2 = st.columns([4, 1])
                    with col1:
                        query_num = len(st.session_state.query_history) - i + 1
                        st.markdown(
                            f"**Query #{query_num}:** {entry['query'][:120]}"
                            + ("..." if len(entry['query']) > 120 else "")
                        )
                        if entry.get('timestamp'):
                            st.caption(f"📅 {entry['timestamp']}")
                    with col2:
                        if st.button("👁️ View", key=f"view_{i}", use_container_width=True):
                            st.session_state.last_result = entry["result"]
                            # Use experimental_rerun for older Streamlit versions
                            if hasattr(st, "rerun"):
                                st.rerun()
                            else:
                                st.experimental_rerun()
                    st.markdown("---")


def display_results(result: AgentResponse) -> None:
    """Display classification, context, and response results."""
    # Classification Section with enhanced visual design
    st.markdown("<div class='fade-in'>", unsafe_allow_html=True)
    st.markdown("---")
    st.markdown("### 🏷️ Classification & Analysis")
    
    if result.classification:
        # Enhanced metrics with better spacing
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("📂 Category", result.classification.category)
        with col2:
            urgency_color = {
                "Low": "🟢",
                "Medium": "🟡",
                "High": "🟠",
                "Critical": "🔴",
            }.get(result.classification.urgency, "⚪")
            st.metric("⚡ Urgency", f"{urgency_color} {result.classification.urgency}")
        with col3:
            sentiment_emoji = {
                "Positive": "😊",
                "Neutral": "😐",
                "Negative": "😞",
            }.get(result.classification.sentiment, "❓")
            st.metric("💭 Sentiment", f"{sentiment_emoji} {result.classification.sentiment}")
        with col4:
            confidence_pct = result.confidence * 100
            confidence_emoji = "🟢" if result.confidence > 0.7 else "🟡" if result.confidence > 0.4 else "🔴"
            st.metric("🎯 Confidence", f"{confidence_emoji} {confidence_pct:.0f}%")
        
        # Key entities with badges
        if result.classification.key_entities:
            st.markdown("**🔑 Key Entities:**")
            entities_html = " ".join([
                f'<span class="source-badge">{entity}</span>'
                for entity in result.classification.key_entities[:8]
            ])
            st.markdown(entities_html, unsafe_allow_html=True)
        
        # Escalation warning with enhanced styling
        if result.should_escalate:
            st.warning("⚠️ **Escalation Recommended:** This ticket should be escalated to a human agent for review")
    
    # Relevant Context Section
    st.markdown("---")
    st.markdown("### 📚 Knowledge Base Context")
    
    if result.sources:
        st.info(f"✅ Found **{len(result.sources)}** relevant source(s) from knowledge base")
        
        # Show source previews with better formatting
        with st.expander("🔍 View Source Details", expanded=False):
            for i, source in enumerate(result.sources[:10], 1):
                st.markdown(f"**{i}.** `{source}`")
    else:
        st.info("ℹ️ No specific sources found in knowledge base for this query")
    
    # Generated Response Section
    st.markdown("---")
    st.markdown("### ✨ AI-Generated Response")
    
    # Response text area (editable) with better styling
    response_text = st.text_area(
        "📝 Edit Response (if needed):",
        value=result.response,
        height=250,
        key="response_text",
        help="You can edit the generated response before accepting it",
    )
    
    # Action buttons with improved layout
    st.markdown("### Actions")
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        if st.button("👍 Accept Response", use_container_width=True, help="Accept and save this response"):
            save_feedback("positive", result.response, response_text)
            st.success("✅ Response accepted and saved!")
            st.balloons()
    
    with col2:
        if st.button("👎 Reject", use_container_width=True, help="Reject this response and provide feedback"):
            save_feedback("negative", result.response, response_text)
            st.info("📝 Feedback recorded. Thank you for helping improve the system!")
    
    with col3:
        if st.button("♻️ Regenerate", use_container_width=True, help="Generate a new response"):
            st.session_state.regenerate = True
            if hasattr(st, "rerun"):
                st.rerun()
            else:
                st.experimental_rerun()
    
    with col4:
        if st.button("📋 Copy to Clipboard", use_container_width=True, help="Copy response text to clipboard"):
            st.code(response_text, language=None)
            st.success("📋 Response ready to copy! Use Ctrl/Cmd+C on the code block above.")
    
    # Source citations at bottom
    if result.sources:
        st.markdown("---")
        st.markdown("**📑 Sources:**")
        sources_html = " ".join([
            f'<span class="source-badge">📄 {s}</span>'
            for s in result.sources[:5]
        ])
        st.markdown(sources_html, unsafe_allow_html=True)
    
    st.markdown("</div>", unsafe_allow_html=True)


def save_feedback(rating: str, original: str, edited: str | None) -> None:
    """Save user feedback to session state."""
    feedback = {
        "rating": rating,
        "original": original,
        "edited": edited if edited and edited != original else None,
        "timestamp": "now",
    }
    st.session_state.feedback_history.append(feedback)

