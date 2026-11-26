"""Separate small English community-style diagnostic; not a final test set."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
import joblib
from sklearn.metrics import classification_report, confusion_matrix
from evaluate_target import EXAMPLES


def main():
    # NOTE: despite the name, these indices select FRENCH sentences. The real English
    # evaluation is data/english_handwritten_test.csv, scored by train_v2.py.
    selected = [EXAMPLES[i] for i in (0, 1, 2, 7, 8, 9, 10, 15, 16, 17, 18, 23)]
    model = joblib.load(ROOT / "model" / "covinar_baseline.joblib")
    labels = ["NEED", "Available", "NR"]
    truth = [label for label, _ in selected]
    predicted = model.predict([text for _, text in selected])
    result = {"dataset": "synthetic English community-style diagnostic", "n": len(selected),
              "metrics": classification_report(truth, predicted, labels=labels, output_dict=True, zero_division=0),
              "confusion_matrix_labels": labels,
              "confusion_matrix": confusion_matrix(truth, predicted, labels=labels).tolist()}
    (ROOT / "experiments" / "baseline" / "synthetic_english.json").write_text(
        json.dumps(result, indent=2), encoding="utf-8")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
