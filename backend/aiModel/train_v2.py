"""MediRadar English classifier v2: CoViNAR tweets + in-domain English community posts.

Pipeline
1. Load CoViNAR (real, 14k tweets) with the exact v1 cleaning and group split.
2. Load the synthetic English community corpus (generate_community_data.py);
   its train/validation/test split is by template, and test uses unseen entities.
3. Compare three candidate models on validation (mean of tweet and community
   macro F1 so the community task carries equal weight).
4. Calibrate the winner (sigmoid) on validation, then evaluate ONCE on:
   - held-out CoViNAR tweets (real data)
   - held-out community templates (unseen phrasing + unseen medicines/cities)
   - the handwritten English test set (independent, never used for anything else)
   The v1 baseline is evaluated on the same sets for a before/after comparison.

Run: py -3.14 backend/aiModel/train_v2.py
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

import joblib
import numpy as np
import pandas as pd
from sklearn.calibration import CalibratedClassifierCV, FrozenEstimator
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix, f1_score, log_loss
from sklearn.model_selection import GroupShuffleSplit
from sklearn.pipeline import make_pipeline, make_union
from sklearn.svm import LinearSVC

from train import LABELS, SEED, SOURCE, group_key
from evaluate_target import EXAMPLES

OUT = ROOT / "experiments" / "v2"
MODEL_PATH = ROOT / "model" / "mediradar_english_v2.joblib"
V1_PATH = ROOT / "model" / "covinar_baseline.joblib"
COMMUNITY = ROOT / "data" / "mediradar_english_synthetic.csv"
HANDWRITTEN = ROOT / "data" / "english_handwritten_test.csv"
# evaluate_english.py selects these 12 probes as "English", but all 12 are French.
# Kept only as an out-of-scope probe; v2 is an English-only model.
FRENCH_PROBE_IDX = (0, 1, 2, 7, 8, 9, 10, 15, 16, 17, 18, 23)
BOOTSTRAP = 2000


def covinar_splits():
    """Identical to train.py so the tweet test set is the same one v1 reported on."""
    frame = pd.read_excel(SOURCE, sheet_name="Sheet1", engine="openpyxl", dtype=str)
    frame = frame.rename(columns={"Text": "text", "NAR": "label"})
    frame["text"] = frame.text.fillna("").astype(str)
    frame["label"] = frame.label.fillna("").astype(str).str.strip()
    frame["group"] = frame.text.map(group_key)
    bad = set(frame.groupby("group").label.nunique().loc[lambda x: x > 1].index) | {""}
    frame = frame.loc[~frame.group.isin(bad)].drop_duplicates("group").reset_index(drop=True)
    groups = frame.group.map(lambda x: hashlib.sha256(x.encode()).hexdigest())
    trainval_idx, test_idx = next(GroupShuffleSplit(n_splits=1, test_size=.15, random_state=SEED)
                                  .split(frame, frame.label, groups))
    trainval = frame.iloc[trainval_idx]
    tr, va = next(GroupShuffleSplit(n_splits=1, test_size=.176470588, random_state=SEED)
                  .split(trainval, trainval.label, groups.iloc[trainval_idx]))
    saved = json.loads((ROOT / "experiments" / "baseline" / "split_ids.json").read_text())
    assert saved["tweet_test"] == frame.iloc[test_idx].index.tolist(), "tweet test split drifted from v1"
    return trainval.iloc[tr], trainval.iloc[va], frame.iloc[test_idx]


def bootstrap_ci(y, pred, rng):
    y, pred = np.asarray(y), np.asarray(pred)
    acc, mf1 = [], []
    for _ in range(BOOTSTRAP):
        i = rng.integers(0, len(y), len(y))
        acc.append(accuracy_score(y[i], pred[i]))
        mf1.append(f1_score(y[i], pred[i], labels=LABELS, average="macro", zero_division=0))
    q = lambda v: [round(float(np.percentile(v, 2.5)), 4), round(float(np.percentile(v, 97.5)), 4)]
    return {"accuracy_95ci": q(acc), "macro_f1_95ci": q(mf1)}


def ece(y, pred, prob):
    conf, correct = prob.max(axis=1), np.asarray(pred) == np.asarray(y)
    edges = np.linspace(0, 1, 11)
    total = 0.0
    for lo, hi in zip(edges[:-1], edges[1:]):
        m = (conf >= lo) & (conf < hi) if hi < 1 else (conf >= lo) & (conf <= hi)
        if m.any():
            total += abs(correct[m].mean() - conf[m].mean()) * m.mean()
    return float(total)


def evaluate(model, texts, y, rng, with_ci=False):
    pred = model.predict(list(texts))
    prob = model.predict_proba(list(texts))
    rep = classification_report(y, pred, labels=LABELS, output_dict=True, zero_division=0)
    result = {
        "n": len(y),
        "accuracy": accuracy_score(y, pred),
        "macro_f1": rep["macro avg"]["f1-score"],
        "per_class": {k: {m: rep[k][m] for m in ("precision", "recall", "f1-score", "support")} for k in LABELS},
        "confusion_matrix_labels": LABELS,
        "confusion_matrix": confusion_matrix(y, pred, labels=LABELS).tolist(),
        "log_loss": log_loss(y, prob, labels=list(model.classes_)),
        "ece_10_bins": ece(y, pred, prob),
    }
    if with_ci:
        result.update(bootstrap_ci(y, pred, rng))
    return result, pred, prob


def candidates():
    word = lambda: TfidfVectorizer(ngram_range=(1, 2), min_df=2, sublinear_tf=True, max_features=100000)
    char = lambda: TfidfVectorizer(analyzer="char_wb", ngram_range=(2, 5), min_df=2, sublinear_tf=True,
                                   max_features=200000)
    lr = lambda: LogisticRegression(max_iter=2000, C=4.0, class_weight="balanced", random_state=SEED)
    return {
        "char_tfidf_lr": make_pipeline(
            TfidfVectorizer(analyzer="char", ngram_range=(3, 5), min_df=2, sublinear_tf=True,
                            max_features=150000), lr()),
        "word_char_tfidf_lr": make_pipeline(make_union(word(), char()), lr()),
        "word_char_tfidf_svm": make_pipeline(make_union(word(), char()),
                                             LinearSVC(C=0.5, class_weight="balanced", random_state=SEED)),
    }


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(SEED)
    t_train, t_val, t_test = covinar_splits()
    comm = pd.read_csv(COMMUNITY)
    c_train, c_val, c_test = (comm[comm.split == s] for s in ("train", "validation", "test"))
    hand = pd.read_csv(HANDWRITTEN)
    assert not set(hand.text) & set(comm.text), "handwritten test overlaps generated corpus"

    train_x = pd.concat([t_train.text, c_train.text]).tolist()
    train_y = pd.concat([t_train.label, c_train.label]).tolist()
    val_x = pd.concat([t_val.text, c_val.text]).tolist()
    val_y = pd.concat([t_val.label, c_val.label]).tolist()

    selection = {}
    best = None
    for name, pipe in candidates().items():
        pipe.fit(train_x, train_y)
        tf1 = f1_score(t_val.label, pipe.predict(t_val.text.tolist()), labels=LABELS, average="macro")
        cf1 = f1_score(c_val.label, pipe.predict(c_val.text.tolist()), labels=LABELS, average="macro")
        score = (tf1 + cf1) / 2
        selection[name] = {"tweet_val_macro_f1": tf1, "community_val_macro_f1": cf1, "selection_score": score}
        print(f"{name:<22} tweet-val {tf1:.4f}  community-val {cf1:.4f}  score {score:.4f}")
        if best is None or score > best[0]:
            best = (score, name, pipe)
    _, winner, fitted = best
    model = CalibratedClassifierCV(FrozenEstimator(fitted), method="sigmoid").fit(val_x, val_y)
    joblib.dump(model, MODEL_PATH)

    v1 = joblib.load(V1_PATH)
    diag = [EXAMPLES[i] for i in FRENCH_PROBE_IDX]
    sets = {
        "covinar_tweet_test": (t_test.text, t_test.label.tolist(), False),
        "community_unseen_templates_test": (c_test.text, c_test.label.tolist(), True),
        "handwritten_english_test": (hand.text, hand.label.tolist(), True),
        "french_probe_12_out_of_scope": ([t for _, t in diag], [l for l, _ in diag], False),
    }
    results = {"selected": winner, "selection": selection, "v2": {}, "v1_baseline": {}}
    for set_name, (texts, y, ci) in sets.items():
        results["v2"][set_name], pred, prob = evaluate(model, texts, y, rng, ci)
        results["v1_baseline"][set_name], _, _ = evaluate(v1, texts, y, rng, ci)
        if set_name == "handwritten_english_test":
            classes = list(model.classes_)
            errors = [{"text": t, "true": a, "predicted": p, "confidence": round(float(r.max()), 3),
                       "probabilities": {c: round(float(r[classes.index(c)]), 3) for c in LABELS}}
                      for t, a, p, r in zip(texts, y, pred, prob) if a != p]
            (OUT / "handwritten_errors.json").write_text(json.dumps(errors, indent=2, ensure_ascii=False),
                                                         encoding="utf-8")

    majority = max(set(hand.label), key=list(hand.label).count)
    results["handwritten_majority_baseline_accuracy"] = float((hand.label == majority).mean())
    results["data"] = {
        "covinar": {"train": len(t_train), "validation": len(t_val), "test": len(t_test)},
        "community_synthetic": {"train": len(c_train), "validation": len(c_val), "test": len(c_test),
                                "templates": int(comm.template_id.nunique())},
        "handwritten_test": len(hand),
    }
    (OUT / "metrics.json").write_text(json.dumps(results, indent=2), encoding="utf-8")
    (ROOT / "model" / "metadata_v2.json").write_text(json.dumps({
        "labels": LABELS, "selection": winner, "training_seed": SEED,
        "source_sha256": hashlib.sha256(SOURCE.read_bytes()).hexdigest(),
        "community_corpus_sha256": hashlib.sha256(COMMUNITY.read_bytes()).hexdigest(),
        "model_version": "mediradar-en-v2-" + winner,
        "language": "en",
        "intended_use": "English medicine-availability post classification (NEED / Available / NR) "
                        "in shadow mode; must not trigger alerts on its own",
    }, indent=2), encoding="utf-8")

    print(f"\nselected: {winner}")
    print(f"{'set':<34}{'v1 acc':>8}{'v2 acc':>8}{'v1 F1':>8}{'v2 F1':>8}")
    for s in sets:
        a, b = results["v1_baseline"][s], results["v2"][s]
        print(f"{s:<34}{a['accuracy']:>8.3f}{b['accuracy']:>8.3f}{a['macro_f1']:>8.3f}{b['macro_f1']:>8.3f}")
    hw = results["v2"]["handwritten_english_test"]
    print(f"handwritten v2 accuracy 95% CI: {hw['accuracy_95ci']}, NEED recall {hw['per_class']['NEED']['recall']:.3f}")


if __name__ == "__main__":
    main()
