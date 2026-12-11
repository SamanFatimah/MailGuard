"""
ai/trainer.py - Trains and evaluates the two models.

  Naive Bayes          -> CLASSIFICATION (probability from word counts)
  Logistic Regression  -> REGRESSION      (fits a curve that outputs P(spam))

Steps: build dictionary -> clean (BFS + DFS) -> TF-IDF -> 80/20 split
       -> train both models -> evaluate on the 20% they never saw -> save
"""

import json
from pathlib import Path

import joblib
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (accuracy_score, confusion_matrix, f1_score,
                             precision_score, recall_score)
from sklearn.model_selection import train_test_split
from sklearn.naive_bayes import MultinomialNB

from ai import dictionary
from ai.dataset import frequent_words
from ai.dfs_splitter import dfs_split
from ai.text_cleaner import clean_text, clear_cache


def build_dictionary(texts):
    """Adds the dataset's frequent words to the BFS/DFS dictionary.

    Joined-up words like "clickhere" are left OUT, otherwise DFS would treat
    them as real words and never split them."""
    vocab = frequent_words(texts)
    dictionary.add_words(vocab)
    joined = set()
    for word in vocab:
        if word in dictionary.BASE_WORDS or len(word) < 6:
            continue
        dictionary.remove_word(word)
        parts = dfs_split(word)
        if parts and len(parts) > 1 and all(len(p) >= 3 for p in parts):
            joined.add(word)                 # splits into real words -> keep it out
        else:
            dictionary.add_words([word])
    clear_cache()
    return [w for w in vocab if w not in joined]


def evaluate(model, X_test, y_test):
    pred = model.predict(X_test)
    return {
        "accuracy": round(accuracy_score(y_test, pred), 4),
        "precision": round(precision_score(y_test, pred, zero_division=0), 4),
        "recall": round(recall_score(y_test, pred, zero_division=0), 4),
        "f1": round(f1_score(y_test, pred, zero_division=0), 4),
        "confusion_matrix": confusion_matrix(y_test, pred).tolist(),   # [[TN, FP], [FN, TP]]
    }


def train(texts, labels, dataset_name, models_dir):
    vocab = build_dictionary(texts)

    print("Cleaning emails with BFS + DFS ...")
    cleaned = [clean_text(t) for t in texts]

    vectorizer = TfidfVectorizer(stop_words="english", max_features=5000)
    X = vectorizer.fit_transform(cleaned)

    X_train, X_test, y_train, y_test = train_test_split(
        X, labels, test_size=0.2, random_state=42, stratify=labels)

    naive_bayes = MultinomialNB().fit(X_train, y_train)
    logistic = LogisticRegression(max_iter=1000).fit(X_train, y_train)

    metrics = {
        "dataset": dataset_name,
        "total_emails": len(texts),
        "spam_emails": int(sum(labels)),
        "test_size": len(y_test),
        "Naive Bayes": evaluate(naive_bayes, X_test, y_test),
        "Logistic Regression": evaluate(logistic, X_test, y_test),
    }

    models_dir = Path(models_dir)
    models_dir.mkdir(exist_ok=True)
    joblib.dump(vectorizer, models_dir / "vectorizer.joblib")
    joblib.dump(naive_bayes, models_dir / "naive_bayes.joblib")
    joblib.dump(logistic, models_dir / "logistic_regression.joblib")
    (models_dir / "vocab.json").write_text(json.dumps(vocab))
    (models_dir / "metrics.json").write_text(json.dumps(metrics, indent=2))
    return metrics
