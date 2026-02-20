import re


def highlight_keywords(text, keywords):
    """
    Highlight every keyword found in the clause text with coloured pills.
    Returns an HTML string safe for st.markdown(…, unsafe_allow_html=True).
    """
    if not keywords:
        return _wrap_clause(text)

    highlighted = text
    # Longest-first prevents partial replacement
    sorted_kw = sorted(
        {str(kw).strip() for kw in keywords if kw and len(str(kw).strip()) > 1},
        key=len, reverse=True
    )

    palette = [
        {"bg": "#ff6b6b", "border": "#e05555"},
        {"bg": "#4ecdc4", "border": "#3db8b0"},
        {"bg": "#45b7d1", "border": "#349fc0"},
        {"bg": "#f9ca24", "border": "#d4ac1e"},
        {"bg": "#6c5ce7", "border": "#5a4bd6"},
        {"bg": "#fd79a8", "border": "#e56b96"},
        {"bg": "#00b894", "border": "#009d7e"},
    ]

    for i, kw in enumerate(sorted_kw):
        color = palette[i % len(palette)]
        pattern = re.compile(re.escape(kw), re.IGNORECASE)
        # Replace with the *original-case* match so the clause text looks natural
        highlighted = pattern.sub(
            lambda m, c=color: (
                f'<span style="background:{c["bg"]}; color:#fff; padding:2px 7px;'
                f' border-radius:6px; font-weight:600; border:2px solid {c["border"]};'
                f' display:inline; margin:0 1px;">'
                f'{m.group(0)}</span>'
            ),
            highlighted,
        )

    return _wrap_clause(highlighted)


def _wrap_clause(body):
    """Wrap the clause text in a styled container."""
    return (
        '<div style="border-radius:14px; overflow:hidden; margin:10px 0;'
        ' border:1px solid rgba(255,255,255,0.1);'
        ' box-shadow:0 6px 20px rgba(0,0,0,0.12);">'
        '<div style="background:linear-gradient(135deg,#667eea,#764ba2);'
        ' color:#fff; padding:12px 18px; font-weight:600; font-size:1.05em;'
        ' display:flex; align-items:center; gap:8px;">'
        '📄 Contract Clause Analysis</div>'
        f'<div style="padding:22px; line-height:1.8; font-size:1.05em;">{body}</div>'
        '</div>'
    )


def format_explanation_card(explanations):
    """
    Turn a list of structured explanation dicts into individual HTML card strings.
    Each explanation has 'title', 'score', and 'details' (list of category dicts).
    """
    icons = ["🎯", "📊", "⚡", "🔍", "⚠️"]
    cards = []

    for i, exp in enumerate(explanations):
        icon = icons[i % len(icons)]
        title = exp["title"]
        score = exp["score"]
        details = exp["details"]

        # Accent colour
        title_lower = title.lower()
        if "triggered" in title_lower:
            accent = "#667eea"
        elif "broad" in title_lower:
            accent = "#ff6b6b"
        elif "power" in title_lower:
            accent = "#fd7e14"
        elif "complex" in title_lower:
            accent = "#f9ca24"
        elif "conditional" in title_lower:
            accent = "#4ecdc4"
        else:
            accent = "#667eea"

        # Build details HTML
        details_html = ""
        for d in details:
            cat = d.get("category")
            items = d.get("items", [])
            if cat:
                details_html += (
                    f'<div style="margin:6px 0 2px 0; font-weight:600; color:{accent};">'
                    f'{cat}</div>'
                )
            for item in items:
                details_html += (
                    f'<div style="margin:2px 0 2px 12px; color:#ccc; font-size:0.93em;">'
                    f'↳ {item}</div>'
                )

        card = (
            f'<div style="background:rgba(255,255,255,0.04);'
            f' border-left:4px solid {accent};'
            f' border-radius:10px; padding:18px 20px; margin-bottom:14px;'
            f' border:1px solid rgba(255,255,255,0.08);">'
            # Header row
            f'<div style="display:flex; align-items:center; gap:12px; margin-bottom:10px;">'
            f'<div style="font-size:1.4em; min-width:36px; height:36px;'
            f' display:flex; align-items:center; justify-content:center;'
            f' border-radius:50%; background:{accent}22;">{icon}</div>'
            f'<div style="flex:1;">'
            f'<strong style="font-size:1.05em;">{title}</strong>'
            f'<span style="color:{accent}; margin-left:10px; font-size:0.9em;">'
            f'+{score} points</span>'
            f'</div></div>'
            # Details
            f'<div style="margin-left:48px;">{details_html}</div>'
            f'</div>'
        )
        cards.append(card)

    return cards


def format_warning_card(warnings):
    """Format watch-out warnings as individual HTML card strings."""
    cards = []
    for i, warning in enumerate(warnings):
        card = (
            f'<div style="background:rgba(255,107,107,0.06);'
            f' border-left:4px solid #ff6b6b;'
            f' border-radius:10px; padding:16px 20px; margin-bottom:10px;'
            f' border:1px solid rgba(255,107,107,0.15);'
            f' display:flex; align-items:flex-start; gap:12px;">'
            f'<div style="font-size:1.2em; min-width:28px;">⚠️</div>'
            f'<div style="flex:1; line-height:1.6; font-size:0.95em;">{warning}</div>'
            f'</div>'
        )
        cards.append(card)
    return cards


def format_tips_card(tips):
    """Format negotiation tips as individual HTML card strings."""
    cards = []
    for i, tip in enumerate(tips):
        card = (
            f'<div style="background:rgba(40,167,69,0.06);'
            f' border-left:4px solid #28a745;'
            f' border-radius:10px; padding:14px 20px; margin-bottom:8px;'
            f' border:1px solid rgba(40,167,69,0.15);'
            f' display:flex; align-items:flex-start; gap:12px;">'
            f'<div style="font-size:1.1em; min-width:28px;">💡</div>'
            f'<div style="flex:1; line-height:1.6; font-size:0.95em;">{tip}</div>'
            f'</div>'
        )
        cards.append(card)
    return cards
