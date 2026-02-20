import json
import os
import re

# Paths
DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data")
KEYWORDS_PATH = os.path.join(DATA_DIR, "keywords.json")

# Load all keywords and phrases
with open(KEYWORDS_PATH, "r") as f:
    KEYWORDS = json.load(f)

# Static risk signal lists (can be moved to config/data if needed)
BROAD_SCOPE_PHRASES = [
    "any and all", "without limitation", "including but not limited to", "whatsoever"
]
POWER_IMBALANCE_PHRASES = [
    "sole discretion", "absolute discretion", "unilateral", "exclusive right"
]
CONDITIONAL_TRAPS = [
    "unless", "except", "subject to", "provided that", "notwithstanding"
]
ONE_SIDED_OBLIGATION_WORDS = ["only", "solely", "exclusively"]
COMPLEXITY_THRESHOLD = 35  # Number of words considered complex

def extract_risk_features(text, tokens, sentences):
    """
    Extract risk features from the clause using both static and dynamic (data-driven) signals.
    Returns: dict of triggered features and their evidence.
    """
    features = {}

    # --- Dynamic: All verbs/phrases from keywords.json ---
    triggered_keywords = {}
    for category, patterns in KEYWORDS.items():
        matched_verbs = [v for v in patterns.get("verbs", []) if v.lower() in tokens]
        matched_phrases = [p for p in patterns.get("phrases", []) if p.lower() in text.lower()]
        if matched_verbs or matched_phrases:
            triggered_keywords[category] = {
                "verbs": matched_verbs,
                "phrases": matched_phrases
            }
    if triggered_keywords:
        features["triggered_keywords"] = triggered_keywords

    # --- Static: Broad scope, power imbalance, conditional traps, complexity, one-sided obligations ---
    triggered_scope = [p for p in BROAD_SCOPE_PHRASES if p in text.lower()]
    if triggered_scope:
        features["broad_scope_phrases"] = triggered_scope

    triggered_power = [p for p in POWER_IMBALANCE_PHRASES if p in text.lower()]
    if triggered_power:
        features["power_imbalance"] = triggered_power

    triggered_conditional = [c for c in CONDITIONAL_TRAPS if c in text.lower()]
    if triggered_conditional:
        features["conditional_traps"] = triggered_conditional

    word_count = len(tokens)
    if word_count > COMPLEXITY_THRESHOLD or any(";" in s or "," in s for s in sentences):
        features["complexity"] = {"word_count": word_count, "sentence_count": len(sentences)}

    triggered_one_sided = [w for w in ONE_SIDED_OBLIGATION_WORDS if w in tokens]
    if triggered_one_sided:
        features["one_sided_obligations"] = triggered_one_sided

    return features