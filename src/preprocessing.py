"""
preprocessing.py
-----------------
Text cleaning & preprocessing utilities for resumes and job descriptions.

Pipeline:
    raw text -> lowercase -> remove special chars/extra whitespace
             -> tokenize -> remove stopwords -> (optional) lemmatize-lite
"""

import re
import string

try:
    import nltk
    from nltk.corpus import stopwords
    from nltk.tokenize import word_tokenize

    nltk.data.find("tokenizers/punkt_tab")
    STOPWORDS = set(stopwords.words("english"))
    NLTK_READY = True
except Exception:
    # Fallback stopword list if NLTK data isn't available in this environment
    STOPWORDS = {
        "a", "an", "the", "and", "or", "but", "if", "then", "is", "are", "was",
        "were", "be", "been", "being", "to", "of", "in", "on", "at", "for",
        "with", "as", "by", "this", "that", "it", "from", "i", "you", "he",
        "she", "we", "they", "will", "would", "can", "could", "should", "has",
        "have", "had", "do", "does", "did", "not", "no", "so", "than", "too",
        "very", "just", "also", "about", "into", "over", "after", "before"
    }
    NLTK_READY = False


def clean_text(text: str) -> str:
    """
    Lowercase, strip URLs/emails/phone numbers/special characters,
    and collapse whitespace. Keeps alphanumerics, '+', '#', '.', '-'
    since these appear in skill tokens like 'c++', 'c#', 'node.js'.
    """
    if not isinstance(text, str):
        return ""

    text = text.lower()
    text = re.sub(r"http\S+|www\.\S+", " ", text)              # URLs
    text = re.sub(r"\S+@\S+", " ", text)                        # emails
    text = re.sub(r"\+?\d[\d\-\(\) ]{7,}\d", " ", text)         # phone numbers
    text = re.sub(r"[^a-z0-9\+\#\.\-\s]", " ", text)            # keep useful symbols
    text = re.sub(r"\s+", " ", text).strip()
    return text


def tokenize(text: str):
    """Tokenize cleaned text into words, removing stopwords and punctuation-only tokens."""
    if NLTK_READY:
        tokens = word_tokenize(text)
    else:
        tokens = text.split()

    tokens = [
        t for t in tokens
        if t not in STOPWORDS
        and t not in string.punctuation
        and len(t) > 1
    ]
    return tokens


def preprocess(text: str) -> dict:
    """
    Full preprocessing pipeline. Returns both the cleaned full text
    (used for skill phrase matching) and the token list (used for
    word-level frequency / vectorization).
    """
    cleaned = clean_text(text)
    tokens = tokenize(cleaned)
    return {
        "cleaned_text": cleaned,
        "tokens": tokens,
        "token_count": len(tokens),
    }
