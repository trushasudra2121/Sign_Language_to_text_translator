# src/sentence_builder.py

def build_sentence(words):
    """
    Build sentence from word history.
    For continuous sign detection, concatenate all signs in order.
    No hardcoded patterns - let the user build natural sentences.
    """
    if not words:
        return ""
    
    # Convert to lowercase for consistency
    words = [str(w).lower() for w in words if w]
    
    if not words:
        return ""
    
    # Simple concatenation: join all words with spaces
    sentence = " ".join(words)
    
    return sentence