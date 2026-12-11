"""
ai/dataset.py - Loads the Kaggle spam dataset.

Works with the common Kaggle spam CSV formats, for example:
  emails.csv  ->  columns: text, spam        (spam = 1 or 0)
  spam.csv    ->  columns: v1, v2            (v1 = "spam" or "ham")
"""

import re
import sys
from collections import Counter

import pandas as pd

TEXT_COLUMNS = ["text", "message", "email", "body", "v2", "content"]
LABEL_COLUMNS = ["spam", "label", "v1", "category", "class", "target"]


def load_dataset(path):
    """Returns (texts, labels) where every label is 1 (spam) or 0 (not spam)."""
    df = pd.read_csv(path, encoding="latin-1")
    columns = {c.lower().strip(): c for c in df.columns}
    text_col = next((columns[c] for c in TEXT_COLUMNS if c in columns), None)
    label_col = next((columns[c] for c in LABEL_COLUMNS if c in columns), None)
    if text_col is None or label_col is None:
        sys.exit(f"Could not find text/label columns in {path}. Columns: {list(df.columns)}")

    df = df[[text_col, label_col]].dropna().drop_duplicates()
    labels = df[label_col]
    if labels.dtype == object:                       # "spam" / "ham" text labels
        labels = labels.astype(str).str.lower().str.strip().map(lambda v: 1 if v == "spam" else 0)
    return df[text_col].astype(str).tolist(), labels.astype(int).tolist()


def frequent_words(texts, min_count=3):
    """Words that appear at least min_count times - added to the BFS/DFS dictionary."""
    counts = Counter(w for t in texts for w in re.findall(r"[a-z]+", t.lower()))
    return sorted(w for w, c in counts.items() if c >= min_count and 2 <= len(w) <= 15)
