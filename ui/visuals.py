import streamlit as st


def risk_gauge(risk_level, risk_score):
    """Animated risk gauge badge."""
    cfg = {
        "High":   {"bg": "#dc3545", "glow": "#ff6b6b", "shadow": "220,53,69"},
        "Medium": {"bg": "#fd7e14", "glow": "#ffa726", "shadow": "253,126,20"},
        "Low":    {"bg": "#28a745", "glow": "#66bb6a", "shadow": "40,167,69"},
    }.get(risk_level, {"bg": "#6c757d", "glow": "#adb5bd", "shadow": "108,117,125"})

    st.markdown(f"""
    <div style="display:flex; justify-content:center; margin:30px 0;">
        <div style="
            position:relative;
            padding:28px 50px;
            border-radius:22px;
            text-align:center;
            color:#fff;
            font-weight:bold;
            background:linear-gradient(135deg, {cfg['bg']}, {cfg['glow']});
            box-shadow:0 12px 30px rgba({cfg['shadow']},0.35);
            animation:gaugeEntry .7s ease-out, gaugePulse 2.5s infinite;
        ">
            <div style="font-size:2em; text-shadow:2px 2px 4px rgba(0,0,0,.3);">
                {risk_level} Risk
            </div>
            <div style="font-size:1.15em; opacity:.92; margin-top:4px;">
                Score: {risk_score}
            </div>
        </div>
    </div>

    <style>
        @keyframes gaugeEntry {{
            0%   {{ opacity:0; transform:translateY(-25px) scale(.85); }}
            100% {{ opacity:1; transform:translateY(0) scale(1); }}
        }}
        @keyframes gaugePulse {{
            0%,100% {{ transform:scale(1); }}
            50%     {{ transform:scale(1.03); }}
        }}
    </style>
    """, unsafe_allow_html=True)


def progress_bar(score, max_score=30):
    """Animated horizontal progress bar."""
    pct = min(100, (score / max_score) * 100)

    if pct >= 70:
        bar_color, glow = "#dc3545", "220,53,69"
    elif pct >= 40:
        bar_color, glow = "#fd7e14", "253,126,20"
    else:
        bar_color, glow = "#28a745", "40,167,69"

    st.markdown(f"""
    <div style="
        margin:18px 0;
        padding:14px;
        background:rgba(255,255,255,.04);
        border-radius:12px;
        border:1px solid rgba(255,255,255,.08);
    ">
        <div style="display:flex; justify-content:space-between; margin-bottom:6px; font-size:.88em; color:#999;">
            <span>Risk Intensity</span>
            <span>{score}/{max_score}  ({pct:.0f}%)</span>
        </div>
        <div style="
            width:100%; height:10px;
            background:rgba(255,255,255,.08);
            border-radius:5px;
            overflow:hidden;
        ">
            <div style="
                height:100%;
                width:{pct}%;
                border-radius:5px;
                background:linear-gradient(90deg,{bar_color},{bar_color}cc);
                box-shadow:0 2px 8px rgba({glow},.4);
                animation:barFill 1.2s ease-out;
            "></div>
        </div>
    </div>

    <style>
        @keyframes barFill {{
            0%   {{ width:0%; }}
            100% {{ width:{pct}%; }}
        }}
    </style>
    """, unsafe_allow_html=True)
