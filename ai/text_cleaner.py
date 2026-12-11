"""
ai/text_cleaner.py - Cleans email text before it goes to the models.

Pipeline for every email:
  1. lowercase
  2. replace links and email addresses with a single word
  3. BFS  -> decode disguised words      (fr33 -> free)
  4. remove symbols that are left
  5. DFS  -> split joined-up words       (clickhere -> click here)
"""

import re

from ai.bfs_decoder import bfs_decode, can_decode
from ai.dfs_splitter import dfs_split
from ai.dictionary import is_word

URL_RE = re.compile(r"(https?://\S+|www\.\S+)")
EMAIL_RE = re.compile(r"\S+@\S+\.\S+")
EDGE_PUNCT = ".,?;:\"'()[]{}<>!*-_=~#%^&/\\"

_cache = {}    # the same word appears many times - search for it only once


def clear_cache():
    """Call this after the dictionary changes."""
    _cache.clear()


def _decode(token):
    """BFS step. Returns the decoded word, or None."""
    key = ("bfs", token)
    if key not in _cache:
        found = None
        if can_decode(token) and not is_word(token) and len(token) <= 20:
            found = bfs_decode(token)
        _cache[key] = found
    return _cache[key]


def _split(token):
    """DFS step. Returns a list of 2+ words, or None."""
    key = ("dfs", token)
    if key not in _cache:
        found = None
        if 6 <= len(token) <= 30 and not is_word(token):
            parts = dfs_split(token)
            if parts and len(parts) > 1:
                found = parts
        _cache[key] = found
    return _cache[key]


def clean_text(text, return_steps=False):
    """
    Returns the cleaned text. With return_steps=True also returns a list of
    (algorithm, before, after) showing what BFS and DFS changed.
    """
    steps = []
    text = str(text).lower()
    text = URL_RE.sub(" link ", text)
    text = EMAIL_RE.sub(" emailaddress ", text)

    words = []
    for raw in text.split():
        token = raw.strip(EDGE_PUNCT)
        if not token or token.isdigit():
            continue

        decoded = _decode(token)                       # BFS
        if decoded:
            steps.append(("BFS", token, decoded))
            token = decoded

        for part in re.sub(r"[^a-z]", " ", token).split():
            pieces = _split(part)                      # DFS
            if pieces:
                steps.append(("DFS", part, " ".join(pieces)))
                words.extend(pieces)
            else:
                words.append(part)

    cleaned = " ".join(words)
    return (cleaned, steps) if return_steps else cleaned


if __name__ == "__main__":
    demo = "CONGRATULATIONS!!! You w0n FR33 c@$h. clickhereforfreemoney now: http://bad.site"
    cleaned, steps = clean_text(demo, return_steps=True)
    print("Original:", demo)
    print("Cleaned :", cleaned)
    for algorithm, before, after in steps:
        print(f"  {algorithm}: {before} -> {after}")
