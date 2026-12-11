"""
train.py - Train the AI models. Run this ONCE (and again if you change the dataset).

    python train.py                        # uses data/emails.csv
    python train.py data/other_file.csv    # any other Kaggle spam CSV
"""

import sys
from pathlib import Path

from ai.dataset import load_dataset
from ai.trainer import train

ROOT = Path(__file__).resolve().parent
DEFAULT_DATASET = ROOT / "data" / "emails.csv"
MODELS_DIR = ROOT / "models"


def main():
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_DATASET
    if not path.exists():
        sys.exit(f"Dataset not found: {path}\nDownload it from Kaggle and save it as data/emails.csv "
                 "(see data/README.md).")

    texts, labels = load_dataset(path)
    print(f"Loaded {len(texts)} emails from {path.name}: "
          f"{sum(labels)} spam, {len(labels) - sum(labels)} not spam")

    metrics = train(texts, labels, path.name, MODELS_DIR)

    for name, role in [("Naive Bayes", "classification"), ("Logistic Regression", "regression")]:
        m = metrics[name]
        print(f"\n{name} ({role})")
        for key in ["accuracy", "precision", "recall", "f1"]:
            print(f"  {key:9}: {m[key]:.2%}")
        print(f"  confusion matrix [[TN FP] [FN TP]]: {m['confusion_matrix']}")
    print(f"\nModels saved to {MODELS_DIR}.  Now run:  python run.py")


if __name__ == "__main__":
    main()
