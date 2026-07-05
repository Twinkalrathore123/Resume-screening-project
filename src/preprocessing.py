"""
Module 1: Data Handling & Preprocessing
-----------------------------------------
Text cleaning and feature engineering utilities shared across the ML and NLP modules.
"""

import re
from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS


def clean_text(text: str) -> str:
    """Lowercase, strip punctuation/digits noise, and remove stopwords."""
    if not isinstance(text, str):
        return ""
    text = text.lower()
    text = re.sub(r"[^a-z\s]", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    tokens = [t for t in text.split() if t not in ENGLISH_STOP_WORDS and len(t) > 1]
    return " ".join(tokens)


def add_features(df):
    """Add derived columns useful for EDA / modeling."""
    df = df.copy()
    df["clean_text"] = df["resume_text"].apply(clean_text)
    df["word_count"] = df["resume_text"].apply(lambda x: len(str(x).split()))
    return df


def handle_missing(df, text_col="resume_text", label_col="category"):
    """Drop rows with missing text or label -- a simple, explicit missing-value strategy."""
    before = len(df)
    df = df.dropna(subset=[text_col, label_col])
    df = df[df[text_col].str.strip() != ""]
    after = len(df)
    if before != after:
        print(f"Dropped {before - after} rows with missing/empty resume_text or category.")
    return df
