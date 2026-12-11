"""
ai/detector.py - Uses the trained models to classify ONE email.

  email text -> clean (BFS + DFS) -> TF-IDF -> Naive Bayes + Logistic Regression
             -> average of both spam probabilities -> verdict
"""

import json
from pathlib import Path

import joblib

from ai import dictionary
from ai.text_cleaner import clean_text, clear_cache


class SpamDetector:
    def __init__(self, models_dir):
        models_dir = Path(models_dir)
        self.vectorizer = joblib.load(models_dir / "vectorizer.joblib")
        self.naive_bayes = joblib.load(models_dir / "naive_bayes.joblib")
        self.logistic = joblib.load(models_dir / "logistic_regression.joblib")
        dictionary.add_words(json.loads((models_dir / "vocab.json").read_text()))
        clear_cache()
        self.features = self.vectorizer.get_feature_names_out()

    def predict(self, text):
        cleaned, steps = clean_text(text, return_steps=True)
        x = self.vectorizer.transform([cleaned])

        nb_prob = float(self.naive_bayes.predict_proba(x)[0][1])     # P(spam)
        lr_prob = float(self.logistic.predict_proba(x)[0][1])        # P(spam)
        spam_prob = (nb_prob + lr_prob) / 2

        return {
            "is_spam": spam_prob >= 0.5,
            "spam_probability": spam_prob,
            "confidence": spam_prob if spam_prob >= 0.5 else 1 - spam_prob,
            "naive_bayes": nb_prob,
            "logistic_regression": lr_prob,
            "cleaned_text": cleaned,
            "steps": steps,                       # [(algorithm, before, after), ...]
            "spam_words": self._spam_words(x),
        }

    def _spam_words(self, x, top=8):
        """Words in this email that pushed Logistic Regression towards 'spam'."""
        row = x.tocoo()
        weights = self.logistic.coef_[0]
        scored = [(self.features[j], value * weights[j]) for j, value in zip(row.col, row.data)]
        return [w for w, score in sorted(scored, key=lambda p: -p[1]) if score > 0][:top]
