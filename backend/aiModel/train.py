"""Reproducible CoViNAR tweet baseline. Run from any working directory."""
from __future__ import annotations

import hashlib
import json
import re
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent

import joblib
import numpy as np
import pandas as pd
from sklearn.calibration import CalibratedClassifierCV, FrozenEstimator
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report, confusion_matrix, f1_score, log_loss
from sklearn.model_selection import GroupShuffleSplit
from sklearn.pipeline import make_pipeline

SEED = 42
LABELS = ["NEED", "Available", "NR"]
SOURCE = ROOT / "data" / "CoViNAR_Dataset (1).xlsx"
OUT = ROOT / "experiments" / "baseline"


def group_key(text: str) -> str:
    """Conservative duplicate key; original text remains the classifier input."""
    text = re.sub(r"https?://\S+", " URL ", text.casefold())
    text = re.sub(r"@\w+", " USER ", text)
    return re.sub(r"\s+", " ", text).strip()


def metrics(y, pred, prob, classes):
    report = classification_report(y, pred, labels=LABELS, output_dict=True, zero_division=0)
    confidence = np.max(prob, axis=1)
    correct = np.asarray(pred) == np.asarray(y)
    ece = sum(
        abs(float(correct[(confidence >= lo) & (confidence < hi)].mean()) - float(confidence[(confidence >= lo) & (confidence < hi)].mean()))
        * float(((confidence >= lo) & (confidence < hi)).mean())
        for lo, hi in zip(np.linspace(0, 1, 11)[:-1], np.linspace(0, 1, 11)[1:])
        if ((confidence >= lo) & (confidence < hi)).any()
    )
    return {
        "macro_f1": report["macro avg"]["f1-score"],
        "per_class": {k: report[k] for k in LABELS},
        "confusion_matrix_labels": LABELS,
        "confusion_matrix": confusion_matrix(y, pred, labels=LABELS).tolist(),
        "log_loss": log_loss(y, prob, labels=list(classes)),
        "ece_10_bins": ece,
    }


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    frame = pd.read_excel(SOURCE, sheet_name="Sheet1", engine="openpyxl", dtype=str)
    if list(frame.columns) != ["Text", "NAR"]:
        raise ValueError(f"Unexpected columns: {list(frame.columns)}")
    frame = frame.rename(columns={"Text": "text", "NAR": "label"})
    nulls = frame.isna().sum().to_dict()
    labels_raw = frame.label.value_counts(dropna=False).to_dict()
    frame["text"] = frame.text.fillna("").astype(str)
    frame["label"] = frame.label.fillna("").astype(str).str.strip()
    frame["group"] = frame.text.map(group_key)
    conflicts = sum(frame.groupby("group").label.nunique() > 1)
    empty = int((frame.group == "").sum())
    audit = {
        "source_sha256": hashlib.sha256(SOURCE.read_bytes()).hexdigest(),
        "rows": len(frame), "nulls": nulls, "labels_raw": labels_raw,
        "empty_normalized_text": empty,
        "exact_duplicate_rows": int(frame.text.duplicated().sum()),
        "normalized_duplicate_rows": int(frame.group.duplicated().sum()),
        "conflicting_normalized_groups": int(conflicts),
        "character_lengths": frame.text.str.len().describe(percentiles=[.5, .9, .95, .99]).to_dict(),
    }
    (OUT / "audit.json").write_text(json.dumps(audit, indent=2, ensure_ascii=False, default=str), encoding="utf-8")
    if set(frame.label) != set(LABELS):
        raise ValueError(f"Unexpected labels: {set(frame.label) - set(LABELS)}")
    # Conflicting duplicate groups and empty texts cannot safely be supervised.
    bad = set(frame.groupby("group").label.nunique().loc[lambda x: x > 1].index) | {""}
    frame = frame.loc[~frame.group.isin(bad)].copy()
    frame = frame.drop_duplicates("group").reset_index(drop=True)
    groups = frame.group.map(lambda x: hashlib.sha256(x.encode()).hexdigest())
    first = GroupShuffleSplit(n_splits=1, test_size=.15, random_state=SEED)
    trainval_idx, test_idx = next(first.split(frame, frame.label, groups))
    trainval = frame.iloc[trainval_idx]
    second = GroupShuffleSplit(n_splits=1, test_size=.176470588, random_state=SEED)
    tr, va = next(second.split(trainval, trainval.label, groups.iloc[trainval_idx]))
    train, val, test = trainval.iloc[tr], trainval.iloc[va], frame.iloc[test_idx]
    splits = {"train": train.index.tolist(), "validation": val.index.tolist(), "tweet_test": test.index.tolist()}
    (OUT / "split_ids.json").write_text(json.dumps(splits), encoding="utf-8")
    candidates = {
        "word_tfidf_lr": TfidfVectorizer(ngram_range=(1, 2), min_df=2, max_features=100000, sublinear_tf=True),
        "char_tfidf_lr": TfidfVectorizer(analyzer="char", ngram_range=(3, 5), min_df=2, max_features=150000, sublinear_tf=True),
    }
    results = {}
    best = None
    for name, vectorizer in candidates.items():
        pipeline = make_pipeline(vectorizer, LogisticRegression(max_iter=1000, random_state=SEED, class_weight="balanced"))
        pipeline.fit(train.text, train.label)
        pred, prob = pipeline.predict(val.text), pipeline.predict_proba(val.text)
        score = metrics(val.label, pred, prob, pipeline.classes_)
        results[name] = {"validation": score}
        if best is None or score["macro_f1"] > best[0]:
            best = (score["macro_f1"], name, pipeline)
    _, winner, fitted = best
    calibrated = CalibratedClassifierCV(FrozenEstimator(fitted), method="sigmoid")
    calibrated.fit(val.text, val.label)
    pred = calibrated.predict(test.text)
    prob = calibrated.predict_proba(test.text)
    results[winner]["tweet_test_calibrated"] = metrics(test.label, pred, prob, calibrated.classes_)
    results["selected"] = winner
    (OUT / "metrics.json").write_text(json.dumps(results, indent=2, ensure_ascii=False), encoding="utf-8")
    joblib.dump(calibrated, ROOT / "model" / "covinar_baseline.joblib")
    (ROOT / "model" / "metadata.json").write_text(json.dumps({"labels": LABELS, "source_sha256": audit["source_sha256"], "selection": winner, "training_seed": SEED, "intended_use": "Research baseline; not validated for Tunisian community posts"}, indent=2), encoding="utf-8")
    print(json.dumps({"audit": audit, "selected": winner, "tweet_test": results[winner]["tweet_test_calibrated"]}, indent=2, default=str))


if __name__ == "__main__":
    main()
