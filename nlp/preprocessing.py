import re
try:
    import nltk
    from nltk.tokenize import word_tokenize, sent_tokenize
    from nltk.stem import WordNetLemmatizer
    NLTK_AVAILABLE = True
    lemmatizer = WordNetLemmatizer()
except ImportError:
    NLTK_AVAILABLE = False

def preprocess_clause(text):
    """
    Preprocess the input clause with fallback to basic Python if NLTK unavailable
    """
    if NLTK_AVAILABLE:
        try:
            text_lower = text.lower()
            tokens = word_tokenize(text_lower)
            tokens = [lemmatizer.lemmatize(token) for token in tokens if token.isalnum()]
            sentences = sent_tokenize(text)
            return tokens, sentences
        except:
            pass
    
    # Fallback to basic Python processing
    text_lower = text.lower()
    tokens = re.findall(r'\b\w+\b', text_lower)
    sentences = [s.strip() for s in re.split(r'[.!?]+', text) if s.strip()]
    return tokens, sentences
