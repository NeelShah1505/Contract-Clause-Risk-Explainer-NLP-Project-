import os

try:
    import openai
    OPENAI_AVAILABLE = True
except ImportError:
    OPENAI_AVAILABLE = False

# Get API key from environment variable (more secure)
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

def generate_explanation(clause_text, clause_type):
    """
    Enhanced AI explanation with better error handling
    """
    # Use fallback if no API key or OpenAI unavailable
    if not OPENAI_AVAILABLE or not OPENAI_API_KEY:
        return generate_fallback_explanation(clause_text, clause_type)
    
    try:
        prompt = f"""
Analyze this {clause_type} contract clause and provide:

1. **Plain English Explanation**: What does this clause mean in simple terms?
2. **Real-World Example**: Give a practical scenario where this clause would apply
3. **Risk Assessment**: What are the main risks for each party?
4. **Beneficiary Analysis**: Who does this clause primarily benefit and why?

Contract Clause: "{clause_text}"

Format your response with clear headings and bullet points for readability.
        """

        response = openai.ChatCompletion.create(
            model="gpt-3.5-turbo",
            api_key=OPENAI_API_KEY,
            messages=[
                {"role": "system", "content": "You are a legal education assistant that explains contract clauses in simple, accessible language. Never provide legal advice."},
                {"role": "user", "content": prompt}
            ],
            max_tokens=500,
            temperature=0.3,
        )
        return response['choices'][0]['message']['content'].strip()
    
    except Exception as e:
        return generate_fallback_explanation(clause_text, clause_type)

def generate_fallback_explanation(clause_text, clause_type):
    """Generate educational explanation without AI"""
    explanations = {
        "Indemnification": {
            "explanation": "This clause requires one party to protect the other from legal claims and pay for any resulting costs or damages.",
            "example": "If a client's actions cause the service provider to get sued, the client must pay for the provider's legal fees and any damages.",
            "risks": "The indemnifying party takes on potentially unlimited financial liability for actions that may be outside their direct control.",
            "beneficiary": "Primarily benefits the protected party (usually the service provider) by shifting legal and financial risk away from them."
        },
        "Obligations / Performance": {
            "explanation": "This clause defines specific duties or actions that one or both parties must perform under the contract.",
            "example": "A contractor must complete work by a certain deadline, or a client must provide necessary materials on time.",
            "risks": "Failure to meet obligations can result in contract breach, penalties, or termination.",
            "beneficiary": "Benefits both parties by creating clear expectations, but may favor the party receiving the performance."
        },
        "Liability / Limitation": {
            "explanation": "This clause limits or excludes one party's responsibility for certain types of damages or losses.",
            "example": "A software company limits liability to the amount paid for the software, excluding lost profits or business interruption.",
            "risks": "The protected party has reduced accountability, while the other party bears more risk.",
            "beneficiary": "Primarily benefits the party whose liability is being limited (often the service provider)."
        }
    }
    
    default_explanation = {
        "explanation": f"This {clause_type} clause establishes specific terms and conditions that govern the relationship between the contracting parties.",
        "example": "The specific application depends on the exact terms, but such clauses typically define rights, obligations, or limitations.",
        "risks": "Parties should carefully review how this clause affects their rights and responsibilities under the contract.",
        "beneficiary": "The beneficiary depends on the specific terms, but contract clauses often favor one party over another."
    }
    
    info = explanations.get(clause_type, default_explanation)
    
    return f"""
**Plain English Explanation:**
{info['explanation']}

**Real-World Example:**
{info['example']}

**Risk Assessment:**
{info['risks']}

**Beneficiary Analysis:**
{info['beneficiary']}

*Note: This is a simplified educational explanation. For detailed legal advice, consult with a qualified attorney.*
    """.strip()
