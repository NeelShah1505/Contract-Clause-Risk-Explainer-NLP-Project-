def explain_risk(features, breakdown):
    """
    Returns a human-readable explanation of how the risk score was determined.
    Each explanation is a dict with 'title', 'score', and 'details' (list of lines).
    """
    explanations = []
    for feature, score in breakdown.items():
        evidence = features.get(feature)
        title = feature.replace('_', ' ').title()
        details = []

        if isinstance(evidence, dict):
            # Nested dicts like triggered_keywords
            for k, v in evidence.items():
                if v:
                    if isinstance(v, dict):
                        # {'verbs': [...], 'phrases': [...]}
                        verbs = v.get("verbs", [])
                        phrases = v.get("phrases", [])
                        parts = []
                        if verbs:
                            parts.append(f"Verbs: {', '.join(map(str, verbs))}")
                        if phrases:
                            parts.append(f"Phrases: {', '.join(map(str, phrases))}")
                        if parts:
                            details.append({"category": k, "items": parts})
                    elif isinstance(v, (list, tuple)):
                        details.append({"category": k, "items": [', '.join(map(str, v))]})
                    else:
                        details.append({"category": k, "items": [str(v)]})

        elif isinstance(evidence, (list, tuple)):
            details.append({"category": None, "items": [', '.join(map(str, evidence))]})

        elif isinstance(evidence, (int, float, str)):
            details.append({"category": None, "items": [str(evidence)]})

        else:
            details.append({"category": None, "items": [str(evidence) if evidence else "N/A"]})

        explanations.append({
            "title": title,
            "score": score,
            "details": details,
        })

    return explanations


def generate_risk_summary(clause_type, risk_level, risk_score, features, all_keywords):
    """
    Generate a short risk summary paragraph for the user.
    """
    keyword_count = len(all_keywords)
    feature_names = []
    if features.get("broad_scope_phrases"):
        feature_names.append("broad scope language")
    if features.get("power_imbalance"):
        feature_names.append("power imbalance indicators")
    if features.get("conditional_traps"):
        feature_names.append("conditional exceptions")
    if features.get("complexity"):
        feature_names.append("high complexity")
    if features.get("one_sided_obligations"):
        feature_names.append("one-sided obligations")

    if risk_level == "High":
        tone = "This clause carries significant risk and warrants careful review."
    elif risk_level == "Medium":
        tone = "This clause has moderate risk factors that deserve attention."
    else:
        tone = "This clause has relatively low risk, but should still be reviewed."

    signals = ", ".join(feature_names) if feature_names else "general contractual language"

    return (
        f"{tone} Classified as <strong>{clause_type}</strong> with a risk score of "
        f"<strong>{risk_score}</strong>, the analysis detected <strong>{keyword_count} "
        f"risk-related keywords</strong> and flagged {signals}."
    )


def generate_watch_out(features, clause_type):
    """
    Generate specific 'watch out' warnings based on detected features,
    clause type, and triggered keywords. Fully dynamic — every clause
    produces unique, context-aware warnings.
    """
    warnings = []

    # ── Clause-type-specific risks ──
    clause_risks = {
        "Indemnification": (
            "Indemnification clauses can expose you to <strong>unlimited financial liability</strong> "
            "for third-party claims. Watch for one-directional indemnity that only protects the other party."
        ),
        "Liability / Limitation": (
            "Liability caps may <strong>severely limit your recourse</strong> if the other party "
            "causes significant harm. Check whether gross negligence and willful misconduct are excluded."
        ),
        "Confidentiality & NDA": (
            "Overly broad confidentiality terms can <strong>restrict your future business</strong>. "
            "Ensure the scope and duration are reasonable and that standard exceptions apply."
        ),
        "Termination": (
            "Termination clauses can allow one party to <strong>exit without adequate notice</strong> "
            "or compensation. Verify you have symmetrical termination rights."
        ),
        "Obligations / Performance": (
            "Performance obligations with <strong>vague acceptance criteria</strong> can lead to disputes. "
            "Ensure deliverables and timelines are clearly defined."
        ),
        "Intellectual Property (IP)": (
            "IP clauses may <strong>transfer ownership of your work product</strong> to the other party. "
            "Verify you retain rights to pre-existing IP and background technology."
        ),
        "Non-Compete & Restrictive Covenants": (
            "Non-compete clauses can <strong>restrict your ability to work</strong> in your field. "
            "Check the geographic scope, duration, and breadth of restricted activities."
        ),
        "Data Privacy & Security": (
            "Data handling clauses may impose <strong>compliance obligations under GDPR/CCPA</strong>. "
            "Ensure data breach notification timelines and liability allocation are clearly defined."
        ),
        "Force Majeure": (
            "Force majeure clauses may <strong>excuse non-performance</strong> under broad circumstances. "
            "Ensure the triggering events are specific and not too expansive."
        ),
        "Warranties & Representations": (
            "Warranties may be <strong>disclaimed or heavily qualified</strong>. "
            "Check for 'as-is' language and ensure critical warranties survive closing."
        ),
        "Dispute Resolution & Arbitration": (
            "Mandatory arbitration can <strong>limit your access to courts</strong> and discovery. "
            "Check whether the arbitration venue and rules favor one party."
        ),
        "Governing Law & Jurisdiction": (
            "The chosen jurisdiction may <strong>disadvantage you in litigation</strong>. "
            "Ensure the governing law and venue are familiar and accessible to you."
        ),
        "Financial Terms & Payment": (
            "Payment terms may include <strong>penalties, interest, or acceleration clauses</strong> "
            "that increase costs. Verify payment schedules and late-payment consequences."
        ),
        "Assignment & Delegation": (
            "Assignment clauses may allow the other party to <strong>transfer their obligations</strong> "
            "to a less capable third party. Ensure you have consent rights over assignments."
        ),
        "Insurance Requirements": (
            "Insurance requirements may impose <strong>costly coverage mandates</strong>. "
            "Verify the required coverage types, limits, and whether they are commercially reasonable."
        ),
        "Service Level (SLA)": (
            "SLA clauses may set <strong>inadequate remedies for service failures</strong>. "
            "Ensure service credits or penalties are meaningful and measurable."
        ),
        "Term & Duration": (
            "Auto-renewal and long lock-in terms can <strong>trap you in unfavorable agreements</strong>. "
            "Check notice periods for renewal opt-out and early termination rights."
        ),
        "Employment & Labor": (
            "Employment clauses may contain <strong>restrictive covenants or IP assignment provisions</strong> "
            "that extend beyond the employment period. Review post-employment obligations carefully."
        ),
        "Licensing & Usage": (
            "License grants may be <strong>narrower than expected</strong>, limiting how you use the "
            "licensed material. Verify the scope, territory, and sublicensing rights."
        ),
        "Authority & Discretion": (
            "Discretion clauses may give one party <strong>unchecked decision-making power</strong>. "
            "Look for 'reasonable' qualifiers and dispute escalation mechanisms."
        ),
        "Audit & Inspection": (
            "Audit rights can be <strong>invasive and costly</strong>. Ensure reasonable notice periods, "
            "frequency limits, and that costs fall on the auditing party."
        ),
        "Notices": (
            "Notice provisions may set <strong>strict delivery requirements</strong>. Failure to follow "
            "the exact method (e.g. registered mail) could invalidate important communications."
        ),
        "Severability & Boilerplate": (
            "Boilerplate clauses are often overlooked but may contain <strong>entire agreement or waiver "
            "provisions</strong> that limit your rights. Read them carefully."
        ),
    }

    if clause_type in clause_risks:
        warnings.append(clause_risks[clause_type])

    # ── Feature-based warnings (dynamic, uses actual detected phrases) ──
    if features.get("broad_scope_phrases"):
        phrases = ", ".join(f'"{p}"' for p in features["broad_scope_phrases"])
        warnings.append(
            f"<strong>Broad Scope Language:</strong> Phrases like {phrases} "
            f"expand the clause's reach significantly. Consider negotiating narrower, "
            f"more specific terms."
        )

    if features.get("power_imbalance"):
        phrases = ", ".join(f'"{p}"' for p in features["power_imbalance"])
        warnings.append(
            f"<strong>Power Imbalance:</strong> Terms like {phrases} give one party "
            f"disproportionate control. Seek mutual decision-making language."
        )

    if features.get("conditional_traps"):
        phrases = ", ".join(f'"{p}"' for p in features["conditional_traps"])
        warnings.append(
            f"<strong>Conditional Exceptions:</strong> Words like {phrases} introduce "
            f"exceptions that may weaken your protections. Read the conditions carefully."
        )

    if features.get("complexity"):
        wc = features["complexity"].get("word_count", 0)
        sc = features["complexity"].get("sentence_count", 0)
        warnings.append(
            f"<strong>High Complexity:</strong> At {wc} words across {sc} sentence(s), "
            f"this clause is unusually dense. Complex language can obscure unfavorable terms."
        )

    if features.get("one_sided_obligations"):
        words = ", ".join(f'"{w}"' for w in features["one_sided_obligations"])
        warnings.append(
            f"<strong>One-Sided Obligations:</strong> Words like {words} suggest obligations "
            f"fall disproportionately on one party. Look for reciprocal commitments."
        )

    # ── Cross-category keyword warnings ──
    triggered = features.get("triggered_keywords", {})
    cross_categories = [cat for cat in triggered if cat != clause_type]
    if cross_categories:
        cat_list = ", ".join(f"<strong>{c}</strong>" for c in cross_categories[:4])
        extra = f" and {len(cross_categories) - 4} more" if len(cross_categories) > 4 else ""
        warnings.append(
            f"<strong>Cross-Category Signals:</strong> This clause also triggers keywords in "
            f"{cat_list}{extra}. Multi-category clauses are harder to interpret and may have "
            f"overlapping or conflicting obligations."
        )

    if not warnings:
        warnings.append(
            "No major red flags detected beyond the identified keywords. "
            "Standard legal review is still recommended before signing."
        )

    return warnings


def generate_negotiation_tips(clause_type, features):
    """
    Generate negotiation suggestions dynamically based on clause type,
    detected features, and triggered keywords. Covers all 23 clause categories.
    """
    # ── Clause-type-specific tips (all 23 categories) ──
    tips_db = {
        "Indemnification": [
            "Cap the indemnification amount to a reasonable multiple of the contract value.",
            "Ensure mutual indemnification — both parties should protect each other.",
            "Exclude indirect and consequential damages from the indemnification scope.",
            "Add a requirement for prompt notice of any claims before indemnification applies.",
        ],
        "Liability / Limitation": [
            "Negotiate a liability cap tied to fees paid in the last 12 months.",
            "Ensure the limitation does not exclude gross negligence or willful misconduct.",
            "Clarify which types of damages are excluded vs. included.",
            "Carve out data breach and IP infringement from any liability caps.",
        ],
        "Confidentiality & NDA": [
            "Define a clear and reasonable confidentiality period (e.g. 2–5 years).",
            "Specify what constitutes 'Confidential Information' precisely.",
            "Include standard carve-outs (court orders, publicly available info).",
            "Ensure both parties have equal confidentiality obligations.",
        ],
        "Obligations / Performance": [
            "Define performance metrics and acceptance criteria clearly.",
            "Include cure periods for minor breaches before triggering penalties.",
            "Specify timelines and milestones with reasonable flexibility.",
            "Add force majeure exceptions for unavoidable performance delays.",
        ],
        "Termination": [
            "Ensure both parties have symmetrical termination rights.",
            "Negotiate a cure period (e.g. 30 days) before termination for breach.",
            "Clarify post-termination obligations: data return, transition assistance, wind-down.",
            "Address what happens to accrued rights and payments upon termination.",
        ],
        "Intellectual Property (IP)": [
            "Retain ownership of all pre-existing IP and background technology.",
            "Negotiate a license-back for any IP you contribute to joint work.",
            "Clarify who owns work product created during the engagement.",
            "Include provisions for IP developed independently outside the contract.",
        ],
        "Non-Compete & Restrictive Covenants": [
            "Narrow the geographic scope to only relevant markets.",
            "Limit the duration to the minimum enforceable period (typically 6–24 months).",
            "Ensure the restricted activities are specifically defined, not overly broad.",
            "Negotiate compensation for the non-compete period if you're the restricted party.",
        ],
        "Data Privacy & Security": [
            "Specify data handling standards (encryption, access controls, breach notification).",
            "Define data breach notification timelines (e.g. 72 hours per GDPR).",
            "Clarify data ownership and portability rights upon contract end.",
            "Ensure compliance with applicable regulations (GDPR, CCPA, HIPAA).",
        ],
        "Force Majeure": [
            "Define force majeure events specifically — avoid catch-all language.",
            "Set a maximum suspension period before either party can terminate.",
            "Require prompt notification and mitigation efforts during a force majeure event.",
            "Clarify whether pandemic, cyberattack, or supply chain issues are covered.",
        ],
        "Warranties & Representations": [
            "Ensure critical warranties survive the closing or delivery date.",
            "Push back on 'as-is' or 'no warranty' disclaimers for important deliverables.",
            "Negotiate specific remedies for warranty breaches (repair, replace, refund).",
            "Set a reasonable warranty period aligned with the product lifecycle.",
        ],
        "Dispute Resolution & Arbitration": [
            "Choose a neutral arbitration venue acceptable to both parties.",
            "Specify the arbitration rules (e.g. ICC, JAMS, AAA) and language.",
            "Preserve the right to seek injunctive relief in courts despite arbitration.",
            "Consider a mediation step before formal arbitration proceedings.",
        ],
        "Governing Law & Jurisdiction": [
            "Choose a jurisdiction you are familiar with and have legal counsel in.",
            "Avoid exclusive jurisdiction clauses that force litigation in a distant location.",
            "Align governing law with the jurisdiction for consistency.",
            "Consider specifying that service of process can be via email for convenience.",
        ],
        "Financial Terms & Payment": [
            "Negotiate net-30 or net-45 payment terms to protect cash flow.",
            "Cap late-payment interest at a commercially reasonable rate.",
            "Include a right to suspend services if payments are overdue beyond a grace period.",
            "Clarify how price adjustments or escalations are calculated and capped.",
        ],
        "Assignment & Delegation": [
            "Require written consent before any assignment of rights or obligations.",
            "Allow assignment to affiliates or successors without consent (carve-out).",
            "Ensure the assignee assumes all obligations of the original party.",
            "Include a right to terminate if the other party assigns to an unacceptable entity.",
        ],
        "Insurance Requirements": [
            "Verify required coverage types and limits are commercially standard for your industry.",
            "Negotiate that insurance costs are shared or factored into pricing.",
            "Ensure you can choose your own insurer rather than one dictated by the other party.",
            "Request a waiver of subrogation to prevent insurer claims against you.",
        ],
        "Service Level (SLA)": [
            "Define clear, measurable SLA metrics (uptime %, response time, resolution time).",
            "Negotiate meaningful service credits for SLA failures (e.g. 10–25% of monthly fee).",
            "Include escalation procedures for chronic underperformance.",
            "Set the right to terminate if SLAs are consistently missed over a defined period.",
        ],
        "Term & Duration": [
            "Avoid automatic renewal without adequate notice periods (e.g. 60–90 days).",
            "Negotiate the right to terminate for convenience with reasonable notice.",
            "Align the contract term with your business planning cycles.",
            "Include a review or renegotiation mechanism at renewal time.",
        ],
        "Employment & Labor": [
            "Ensure post-employment restrictions (non-compete, non-solicit) are reasonable.",
            "Clarify IP assignment — negotiate to retain rights to personal projects.",
            "Include clear termination procedures and severance provisions.",
            "Verify benefits, equity vesting, and leave policies are documented.",
        ],
        "Licensing & Usage": [
            "Ensure the license scope covers all your intended use cases.",
            "Negotiate sublicensing rights if you need to extend access to partners.",
            "Clarify license termination terms and post-termination usage rights.",
            "Verify territory restrictions align with your geographic operations.",
        ],
        "Authority & Discretion": [
            "Replace 'sole discretion' with 'reasonable discretion' to limit arbitrary decisions.",
            "Add a dispute escalation mechanism if discretionary decisions are contested.",
            "Require written justification for discretionary decisions that affect you.",
            "Ensure both parties have balanced authority over key decisions.",
        ],
        "Audit & Inspection": [
            "Limit audit frequency (e.g. once per year) and require reasonable advance notice.",
            "Ensure audit costs are borne by the requesting party unless discrepancies are found.",
            "Define the scope of auditable records to avoid overreach.",
            "Include confidentiality obligations for auditors reviewing your records.",
        ],
        "Notices": [
            "Ensure email is an accepted notice method — not just registered mail.",
            "Verify the notice addresses are current and include a backup contact.",
            "Clarify when notice is deemed received (e.g. upon delivery vs. upon sending).",
            "Include a provision for updating notice details without a formal amendment.",
        ],
        "Severability & Boilerplate": [
            "Review the entire agreement clause — it may void prior verbal promises.",
            "Ensure the waiver provision requires written consent to waive rights.",
            "Check that the severability clause preserves the contract if one provision is struck.",
            "Verify whether amendments require mutual written agreement.",
        ],
    }

    clause_tips = list(tips_db.get(clause_type, []))

    # ── If clause type had no specific tips, build from scratch ──
    if not clause_tips:
        clause_tips = [
            f"Review this {clause_type} clause carefully for any one-sided obligations.",
            "Ensure the language is clear, specific, and mutually fair.",
            "Consider adding a dispute resolution mechanism for disagreements.",
            "Consult with a legal professional before signing.",
        ]

    # ── Feature-specific dynamic tips ──
    if features.get("broad_scope_phrases"):
        detected = ", ".join(f'"{p}"' for p in features["broad_scope_phrases"])
        clause_tips.append(
            f'Narrow broad language — replace {detected} with specific, bounded terms.'
        )

    if features.get("power_imbalance"):
        detected = ", ".join(f'"{p}"' for p in features["power_imbalance"])
        clause_tips.append(
            f'Rebalance power — replace {detected} with "mutual agreement" or "reasonable discretion".'
        )

    if features.get("conditional_traps"):
        detected = ", ".join(f'"{p}"' for p in features["conditional_traps"])
        clause_tips.append(
            f'Scrutinize conditional language ({detected}) — ensure exceptions don\'t undermine your protections.'
        )

    if features.get("one_sided_obligations"):
        clause_tips.append(
            'Add reciprocal obligations — if you bear a duty, the other party should too.'
        )

    if features.get("complexity"):
        wc = features["complexity"].get("word_count", 0)
        if wc > 100:
            clause_tips.append(
                'Request a simplified version or summary schedule — this clause is unusually long and dense.'
            )
        else:
            clause_tips.append(
                'Ask for clearer formatting (numbered sub-clauses, defined terms) to improve readability.'
            )

    # ── Cross-category tips based on triggered keywords ──
    triggered = features.get("triggered_keywords", {})
    cross_cats = [cat for cat in triggered if cat != clause_type]
    if cross_cats:
        clause_tips.append(
            f'This clause touches on multiple areas ({", ".join(cross_cats[:3])}). '
            f'Consider splitting it into separate, focused clauses for clarity.'
        )

    return clause_tips
