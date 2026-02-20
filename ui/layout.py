import streamlit as st

def display_results(clause_type, risk_level, risk_score, matched_keywords, explanations, genai_explanation, clause_text):
    """Display analysis results in a clean layout"""
    st.subheader("📊 Analysis Results")
    
    col1, col2 = st.columns(2)
    with col1:
        st.markdown(f"**Clause Type:** {clause_type}")
    with col2:
        color = {"High": "🔴", "Medium": "🟡", "Low": "🟢"}.get(risk_level, "⚪")
        st.markdown(f"**Risk Level:** {color} {risk_level}")
    
    st.markdown(f"**Risk Score:** {risk_score}")
    
    if matched_keywords:
        st.markdown("**🔍 Matched Keywords:**")
        st.markdown(", ".join(matched_keywords))
    
    with st.expander("📋 Detailed Explanation"):
        for exp in explanations:
            st.markdown(f"• {exp}")
    
    with st.expander("🤖 AI Analysis"):
        st.markdown(genai_explanation)
