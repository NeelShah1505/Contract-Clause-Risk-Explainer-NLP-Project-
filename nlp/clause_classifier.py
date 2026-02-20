import json
import os

# Load keywords and clause categories
DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data")
KEYWORDS_PATH = os.path.join(DATA_DIR, "keywords.json")
CATEGORIES_PATH = os.path.join(DATA_DIR, "clause_categories.json")

with open(KEYWORDS_PATH, "r") as f:
    KEYWORDS = json.load(f)

with open(CATEGORIES_PATH, "r") as f:
    CATEGORIES = json.load(f)

def classify_clause(tokens):
    """
    Classify clause type based on lemmatized tokens and keywords.json.
    Returns: (clause_type, match_score, matched_keywords)
    """
    max_score = 0
    best_type = None
    matched_keywords = []

    for category, patterns in KEYWORDS.items():
        score = 0
        matched = []
        # Check verbs
        for verb in patterns.get("verbs", []):
            if verb.lower() in tokens:
                score += 2  # Higher weight for verbs
                matched.append(verb)
        # Check phrases
        for phrase in patterns.get("phrases", []):
            phrase_tokens = phrase.lower().split()
            if all(tok in tokens for tok in phrase_tokens):
                score += 3  # Even higher weight for full phrase match
                matched.append(phrase)
        if score > max_score:
            max_score = score
            best_type = category
            matched_keywords = matched

    # Fallback: If no match, return "Uncategorized"
    if not best_type or max_score == 0:
        return "Uncategorized", 0, []
    return best_type, max_score, matched_keywords