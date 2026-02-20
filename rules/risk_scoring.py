from .weights import WEIGHTS, RISK_THRESHOLDS

def score_risk(features):
    """
    Assigns a risk score and level based on extracted features and weights.
    Returns: (risk_level, risk_score, breakdown)
    """
    score = 0
    breakdown = {}

    # Score each feature
    for feature, value in features.items():
        if feature in WEIGHTS:
            # Handle different types of values
            if isinstance(value, dict):
                # For nested dicts like triggered_keywords
                count = 0
                for v in value.values():
                    if isinstance(v, (list, tuple)):
                        count += len(v)
                    elif isinstance(v, dict):
                        count += sum(len(subv) if isinstance(subv, (list, tuple)) else 1 
                                   for subv in v.values())
                    else:
                        count += 1
            elif isinstance(value, (list, tuple)):
                # For lists like broad_scope_phrases
                count = len(value)
            elif isinstance(value, (int, float)):
                # For numeric values like complexity word count
                count = 1
            elif isinstance(value, str):
                # For string values
                count = 1
            else:
                # Fallback for any other type
                count = 1
            
            feature_score = WEIGHTS[feature] * count
            score += feature_score
            breakdown[feature] = feature_score

    # Determine risk level
    if score >= RISK_THRESHOLDS["High"]:
        risk_level = "High"
    elif score >= RISK_THRESHOLDS["Medium"]:
        risk_level = "Medium"
    else:
        risk_level = "Low"

    return risk_level, score, breakdown
