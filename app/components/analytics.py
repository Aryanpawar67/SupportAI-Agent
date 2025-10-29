"""
Analytics Dashboard Component
"""
from __future__ import annotations

import streamlit as st
import pandas as pd
from datetime import datetime
from collections import Counter
import plotly.express as px
import numpy as np


def render_analytics_page() -> None:
    """Render the analytics dashboard."""
    st.title("📊 Analytics Dashboard")
    st.markdown(
        "<div style='font-size: 1.1em; color: #64748b; margin-bottom: 2rem;'>"
        "Track performance metrics and insights from your AI support operations"
        "</div>",
        unsafe_allow_html=True
    )
    
    # Get data from session state
    feedback_history = st.session_state.get("feedback_history", [])
    query_history = st.session_state.get("query_history", [])
    
    if not feedback_history and not query_history:
        st.info("ℹ️ **No analytics data available yet.** Start processing queries to see metrics and insights here!")
        st.markdown("""
        <div style='padding: 2rem; background: #f8fafc; border-radius: 8px; text-align: center;'>
            <h3>📊 What you'll see:</h3>
            <ul style='text-align: left; display: inline-block;'>
                <li>Query processing statistics</li>
                <li>Response acceptance rates</li>
                <li>Category and urgency distributions</li>
                <li>Confidence level analysis</li>
                <li>Feedback trends</li>
            </ul>
        </div>
        """, unsafe_allow_html=True)
        return
    
    # Overview metrics with enhanced design
    st.markdown("### 📈 Key Performance Indicators")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        total_queries = len(query_history)
        st.metric("🔢 Total Queries", f"{total_queries:,}", help="Total number of queries processed")
    
    with col2:
        total_feedback = len(feedback_history)
        st.metric("💬 Total Feedback", f"{total_feedback:,}", help="Total feedback responses received")
    
    with col3:
        positive_feedback = sum(1 for f in feedback_history if f.get("rating") == "positive")
        acceptance_rate = (positive_feedback / total_feedback * 100) if total_feedback > 0 else 0
        st.metric("✅ Acceptance Rate", f"{acceptance_rate:.1f}%", help="Percentage of accepted responses")
    
    with col4:
        avg_confidence = (
            sum(q["result"].confidence for q in query_history) / len(query_history)
            if query_history else 0
        )
        confidence_pct = avg_confidence * 100
        st.metric("🎯 Avg Confidence", f"{confidence_pct:.1f}%", help="Average confidence score of AI responses")
    
    # Feedback breakdown with enhanced visualization
    if feedback_history:
        st.markdown("---")
        st.markdown("### 👍👎 Feedback Analysis")
        
        feedback_df = pd.DataFrame(feedback_history)
        
        col1, col2 = st.columns([2, 1])
        
        with col1:
            if "rating" in feedback_df.columns:
                rating_counts = feedback_df["rating"].value_counts()
                st.markdown("**📊 Feedback Distribution**")
                st.bar_chart(rating_counts)
        
        with col2:
            st.markdown("**📝 Recent Feedback**")
            for i, feedback in enumerate(reversed(feedback_history[-5:]), 1):
                rating_emoji = "👍" if feedback.get("rating") == "positive" else "👎"
                rating_text = feedback.get('rating', 'unknown').title()
                with st.container():
                    st.markdown(f"{rating_emoji} **{rating_text}**")
                    if feedback.get("edited"):
                        st.caption("✏️ Response was edited")
                    if i < min(5, len(feedback_history)):
                        st.markdown("---")
    
    # Query categories with enhanced visuals
    if query_history:
        st.markdown("---")
        st.markdown("### 🏷️ Query Categories Analysis")
        
        categories = [
            q["result"].classification.category
            for q in query_history
            if q["result"].classification
        ]
        
        if categories:
            category_counts = Counter(categories)
            
            col1, col2 = st.columns([2, 1])
            
            with col1:
                category_df = pd.DataFrame(
                    list(category_counts.items()),
                    columns=["Category", "Count"]
                )
                st.markdown("**📊 Category Distribution**")
                st.bar_chart(category_df.set_index("Category"))
            
            with col2:
                st.markdown("**🏆 Top Categories**")
                for i, (category, count) in enumerate(category_counts.most_common(5), 1):
                    percentage = (count / len(categories)) * 100
                    st.markdown(f"{i}. **{category}**")
                    st.markdown(f"   {count} queries ({percentage:.1f}%)")
                    if i < min(5, len(category_counts)):
                        st.markdown("---")
        
        # Urgency distribution
        st.markdown("---")
        st.markdown("### ⚠️ Urgency Level Distribution")
        
        urgencies = [
            q["result"].classification.urgency
            for q in query_history
            if q["result"].classification
        ]
        
        if urgencies:
            urgency_counts = Counter(urgencies)
            urgency_order = ["Critical", "High", "Medium", "Low"]
            
            urgency_data = {
                urgency: urgency_counts.get(urgency, 0)
                for urgency in urgency_order
            }
            
            col1, col2 = st.columns([2, 1])
            
            with col1:
                st.bar_chart(urgency_data)
            
            with col2:
                st.markdown("**📈 Urgency Breakdown**")
                total_urgencies = sum(urgency_counts.values())
                for urgency in urgency_order:
                    count = urgency_counts.get(urgency, 0)
                    if count > 0:
                        percentage = (count / total_urgencies) * 100
                        emoji = {"Critical": "🔴", "High": "🟠", "Medium": "🟡", "Low": "🟢"}.get(urgency, "⚪")
                        st.markdown(f"{emoji} **{urgency}**: {count} ({percentage:.1f}%)")
    
    # Confidence distribution with enhanced metrics
    if query_history:
        st.markdown("---")
        st.markdown("### 📊 Confidence Score Analysis")
        
        confidences = [q["result"].confidence for q in query_history]
        
        if confidences:
            col1, col2 = st.columns([2, 1])
            
            with col1:
                # Create histogram using plotly for better visualization
                conf_df = pd.DataFrame({"Confidence": confidences})
                fig = px.histogram(
                    conf_df,
                    x="Confidence",
                    nbins=20,
                    title="Confidence Score Distribution",
                    labels={"Confidence": "Confidence Score", "count": "Frequency"},
                    color_discrete_sequence=["#1f77b4"]
                )
                fig.update_layout(
                    showlegend=False,
                    height=400,
                    xaxis_title="Confidence Score (0-1)",
                    yaxis_title="Number of Queries"
                )
                st.plotly_chart(fig, use_container_width=True)
                
                # Alternative: Simple bar chart with bins if plotly fails
                # bins = [0.0, 0.2, 0.4, 0.6, 0.8, 1.0]
                # bin_labels = ["0-20%", "21-40%", "41-60%", "61-80%", "81-100%"]
                # conf_df["bin"] = pd.cut(confidences, bins=bins, labels=bin_labels, include_lowest=True)
                # bin_counts = conf_df["bin"].value_counts().sort_index()
                # st.bar_chart(bin_counts)
            
            with col2:
                # Confidence ranges
                high_conf = sum(1 for c in confidences if c > 0.7)
                medium_conf = sum(1 for c in confidences if 0.4 <= c <= 0.7)
                low_conf = sum(1 for c in confidences if c < 0.4)
                total = len(confidences)
                
                st.markdown("**🎯 Confidence Ranges**")
                st.markdown(f"🟢 **High (>70%)**: {high_conf} ({high_conf/total*100:.1f}%)")
                st.markdown(f"🟡 **Medium (40-70%)**: {medium_conf} ({medium_conf/total*100:.1f}%)")
                st.markdown(f"🔴 **Low (<40%)**: {low_conf} ({low_conf/total*100:.1f}%)")
                
                st.markdown("---")
                avg_conf = sum(confidences) / len(confidences)
                st.metric("📈 Average Confidence", f"{avg_conf*100:.1f}%")
    
    # Export data with better styling
    st.markdown("---")
    st.markdown("### 💾 Data Export")
    
    col1, col2 = st.columns([2, 1])
    with col1:
        st.markdown("Export analytics data for further analysis or reporting.")
    with col2:
        if st.button("📥 Download CSV", type="primary", use_container_width=True):
            export_analytics_data(query_history, feedback_history)


def export_analytics_data(query_history: list, feedback_history: list) -> None:
    """Export analytics data as CSV."""
    try:
        # Prepare query data
        query_data = []
        for q in query_history:
            result = q["result"]
            query_data.append({
                "query": q["query"],
                "category": result.classification.category if result.classification else "N/A",
                "urgency": result.classification.urgency if result.classification else "N/A",
                "confidence": result.confidence,
                "sources_count": len(result.sources),
            })
        
        query_df = pd.DataFrame(query_data)
        
        # Download button
        csv = query_df.to_csv(index=False)
        st.download_button(
            label="Download Query Analytics",
            data=csv,
            file_name=f"analytics_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
            mime="text/csv",
        )
    except Exception as e:
        st.error(f"Failed to export data: {e}")

