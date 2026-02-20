import re
import streamlit as st
from nlp.preprocessing import preprocess_clause
from nlp.clause_classifier import classify_clause
from nlp.risk_features import extract_risk_features
from rules.risk_scoring import score_risk
from rules.explainability import explain_risk, generate_risk_summary, generate_watch_out, generate_negotiation_tips
from genai.explanation import generate_explanation
from ui.visuals import risk_gauge, progress_bar
from ui.output_formatter import highlight_keywords, format_explanation_card, format_warning_card, format_tips_card

# Page config
st.set_page_config(
    page_title="Contract Clause Risk Explainer",
    page_icon="⚖️",
    layout="centered",
    initial_sidebar_state="collapsed"
)

# ── Global CSS ──
st.markdown("""
<style>
    /* Hide Streamlit anchor links on all headings */
    .stMarkdown h1 a, .stMarkdown h2 a, .stMarkdown h3 a,
    h1 a, h2 a, h3 a,
    [data-testid="stHeaderActionElements"] {
        display: none !important;
    }

    /* Section headers */
    .section-header {
        background: linear-gradient(135deg, #667eea, #764ba2);
        color: white;
        padding: 12px 20px;
        border-radius: 10px;
        margin: 28px 0 15px 0;
        font-size: 1.1em;
        font-weight: 600;
        display: flex;
        align-items: center;
        gap: 10px;
        box-shadow: 0 4px 12px rgba(102, 126, 234, 0.25);
    }

    /* Info metric cards */
    .info-grid {
        display: grid;
        grid-template-columns: 1fr 1fr 1fr;
        gap: 15px;
        margin: 20px 0;
    }
    .info-card {
        background: rgba(255,255,255,0.04);
        border: 1px solid rgba(255,255,255,0.1);
        border-radius: 12px;
        padding: 20px 15px;
        text-align: center;
    }
    .info-card-label {
        font-size: 0.85em;
        color: #999;
        margin-bottom: 6px;
        font-weight: 500;
    }
    .info-card-value {
        font-size: 1.3em;
        font-weight: 700;
        word-wrap: break-word;
        overflow-wrap: break-word;
    }
    .info-card-delta {
        font-size: 0.8em;
        margin-top: 4px;
    }

    /* Keyword badges */
    .keywords-container {
        padding: 15px;
        background: rgba(255,255,255,0.04);
        border: 1px solid rgba(255,255,255,0.1);
        border-radius: 12px;
        margin: 10px 0;
    }
    .keyword-badge {
        display: inline-block;
        background: linear-gradient(135deg, #667eea, #764ba2);
        color: white;
        padding: 6px 14px;
        border-radius: 20px;
        font-size: 0.9em;
        margin: 4px;
        font-weight: 500;
        box-shadow: 0 2px 8px rgba(102,126,234,0.3);
        transition: transform 0.2s, box-shadow 0.2s;
    }
    .keyword-badge:hover {
        transform: translateY(-2px);
        box-shadow: 0 4px 12px rgba(102,126,234,0.5);
    }

    /* Disclaimer */
    .disclaimer {
        background: linear-gradient(135deg, #ff6b6b, #ff8e8e);
        color: white;
        padding: 15px 20px;
        border-radius: 12px;
        margin: 20px 0;
        box-shadow: 0 4px 15px rgba(255,107,107,0.25);
        font-size: 0.95em;
    }

    /* Welcome */
    .welcome-container {
        text-align: center;
        padding: 40px 20px;
        background: rgba(255,255,255,0.04);
        border: 1px solid rgba(255,255,255,0.1);
        border-radius: 15px;
        margin: 30px 0;
    }
    .welcome-icon {
        font-size: 3em;
        margin-bottom: 15px;
        animation: float 3s ease-in-out infinite;
    }
    @keyframes float {
        0%,100% { transform: translateY(0); }
        50%     { transform: translateY(-10px); }
    }

    /* AI card */
    .ai-card {
        border-radius: 15px;
        overflow: hidden;
        margin: 10px 0;
        border: 1px solid rgba(255,255,255,0.1);
    }
    .ai-card-header {
        background: linear-gradient(135deg, #667eea, #764ba2);
        padding: 14px 20px;
        display: flex;
        align-items: center;
        gap: 10px;
        color: white;
        font-weight: 600;
        font-size: 1.05em;
    }
    .ai-card-body {
        padding: 25px;
        line-height: 1.8;
        font-size: 1em;
    }
    .ai-card-body strong {
        color: #667eea;
    }
</style>
""", unsafe_allow_html=True)

# ── Title ──
st.markdown("""
<div style="text-align:center; margin-bottom:25px;">
    <h1 style="font-size:2.4em; margin:0;">⚖️ Contract Clause Risk Explainer</h1>
    <p style="color:#aaa; font-size:1.1em; margin-top:8px;">Educational AI assistant for understanding legal clauses</p>
</div>
""", unsafe_allow_html=True)

# Disclaimer
st.markdown("""
<div class="disclaimer">
    <strong>⚠️ Educational Disclaimer:</strong> This tool is for educational purposes only and does not provide legal advice.
    Always consult with a qualified attorney for legal matters.
</div>
""", unsafe_allow_html=True)

# ── Input ──
st.markdown('<div class="section-header">📝 Input Your Contract Clause</div>', unsafe_allow_html=True)
clause_text = st.text_area(
    "Paste a contract clause for analysis:",
    height=150,
    placeholder="Example: The Client shall indemnify and hold harmless the Provider against any and all claims...",
    label_visibility="collapsed"
)

analyze = st.button("🔍 Analyze Clause", type="primary", use_container_width=True)

# ── Main logic ──
if analyze and clause_text.strip():
    with st.spinner("🤖 Analyzing clause..."):
        tokens, sentences = preprocess_clause(clause_text)
        clause_type, match_score, matched_keywords = classify_clause(tokens)
        features = extract_risk_features(clause_text, tokens, sentences)
        risk_level, risk_score, breakdown = score_risk(features)
        explanations = explain_risk(features, breakdown)

    with st.spinner("🧠 Generating explanation..."):
        try:
            genai_explanation = generate_explanation(clause_text, clause_type)
        except Exception as e:
            genai_explanation = f"AI explanation unavailable: {e}"

    # Collect ALL keywords for highlighting
    all_keywords = list(matched_keywords)
    if features.get("broad_scope_phrases"):
        all_keywords.extend(features["broad_scope_phrases"])
    if features.get("power_imbalance"):
        all_keywords.extend(features["power_imbalance"])
    if features.get("conditional_traps"):
        all_keywords.extend(features["conditional_traps"])
    if features.get("triggered_keywords"):
        for cat_vals in features["triggered_keywords"].values():
            all_keywords.extend(cat_vals.get("verbs", []))
            all_keywords.extend(cat_vals.get("phrases", []))
    all_keywords = list(dict.fromkeys(all_keywords))  # deduplicate, preserve order

    # ── Results ──
    st.markdown("---")

    # Risk Summary (new feature)
    st.markdown('<div class="section-header">📊 Analysis Results</div>', unsafe_allow_html=True)
    summary_html = generate_risk_summary(clause_type, risk_level, risk_score, features, all_keywords)
    st.markdown(
        f'<div style="padding:16px 20px; background:rgba(255,255,255,0.04);'
        f' border:1px solid rgba(255,255,255,0.1); border-radius:12px;'
        f' line-height:1.7; margin-bottom:10px;">{summary_html}</div>',
        unsafe_allow_html=True,
    )

    risk_gauge(risk_level, risk_score)
    progress_bar(risk_score, 30)

    # Confidence = how sure we are about the classification
    # Based on: keyword match strength + number of features triggered
    keyword_count = len(all_keywords)
    feature_count = len(breakdown)
    raw_confidence = min(match_score * 8 + keyword_count * 3 + feature_count * 5, 100)
    confidence = max(raw_confidence, 15)  # floor at 15%

    # Info cards (full clause type visible)
    risk_color = {"High": "#ff4d4d", "Medium": "#ffa500", "Low": "#4CAF50"}.get(risk_level, "#aaa")
    st.markdown(f"""
    <div class="info-grid">
        <div class="info-card">
            <div class="info-card-label">📋 Clause Type</div>
            <div class="info-card-value" style="font-size:1.1em;">{clause_type}</div>
        </div>
        <div class="info-card">
            <div class="info-card-label">⚠️ Risk Level</div>
            <div class="info-card-value" style="color:{risk_color};">{risk_level}</div>
            <div class="info-card-delta" style="color:{risk_color};">Score: {risk_score}</div>
        </div>
        <div class="info-card">
            <div class="info-card-label">🎯 Classification Confidence</div>
            <div class="info-card-value">{confidence:.0f}%</div>
            <div class="info-card-delta" style="color:#aaa;">{keyword_count} keywords · {feature_count} risk factors</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # Keywords
    if all_keywords:
        st.markdown('<div class="section-header">🔍 Detected Risk Keywords</div>', unsafe_allow_html=True)
        badges = "".join(f'<span class="keyword-badge">{kw}</span>' for kw in all_keywords)
        st.markdown(f'<div class="keywords-container">{badges}</div>', unsafe_allow_html=True)

    # Highlighted clause
    st.markdown('<div class="section-header">📄 Clause with Risk Highlights</div>', unsafe_allow_html=True)
    st.markdown(highlight_keywords(clause_text, all_keywords), unsafe_allow_html=True)

    # Detailed risk analysis — render each card individually
    st.markdown('<div class="section-header">📋 Detailed Risk Analysis</div>', unsafe_allow_html=True)
    for card_html in format_explanation_card(explanations):
        st.markdown(card_html, unsafe_allow_html=True)

    # AI explanation — guard against empty content
    st.markdown('<div class="section-header">🤖 AI-Powered Explanation</div>', unsafe_allow_html=True)
    if genai_explanation and genai_explanation.strip():
        ai_html = genai_explanation.strip().replace("\n", "<br>")
        ai_html = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', ai_html)
        ai_html = re.sub(r'\*(.+?)\*', r'<em>\1</em>', ai_html)
    else:
        ai_html = "<em>No AI explanation available for this clause type.</em>"
    st.markdown(
        f'<div class="ai-card">'
        f'<div class="ai-card-header">🤖 Artificial Intelligence Analysis</div>'
        f'<div class="ai-card-body">{ai_html}</div>'
        f'</div>',
        unsafe_allow_html=True,
    )

    # What to Watch Out For (new feature)
    st.markdown('<div class="section-header">⚠️ What to Watch Out For</div>', unsafe_allow_html=True)
    warnings = generate_watch_out(features, clause_type)
    for card_html in format_warning_card(warnings):
        st.markdown(card_html, unsafe_allow_html=True)

    # Negotiation Tips (new feature)
    st.markdown('<div class="section-header">💡 Negotiation Tips</div>', unsafe_allow_html=True)
    tips = generate_negotiation_tips(clause_type, features)
    for card_html in format_tips_card(tips):
        st.markdown(card_html, unsafe_allow_html=True)

elif analyze and not clause_text.strip():
    st.error("⚠️ Please enter a contract clause to analyze.")

else:
    st.markdown("""
    <div class="welcome-container">
        <div class="welcome-icon">📋</div>
        <h3>Ready to Analyze Contract Clauses</h3>
        <p style="color:#aaa;">Paste your contract clause above and click <b>Analyze Clause</b> to get started.</p>
    </div>
    """, unsafe_allow_html=True)
