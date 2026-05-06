"""
TF-IDF baselines for the locked PubMedQA splits.

This is the first traditional baseline recommended for medical-informatics
review. It tunes small hyperparameter grids on validation only and reports test
once for the selected variants.

Usage after installing scikit-learn:
    uv add scikit-learn
    uv run python baselines/tfidf_pubmedqa.py \
      --cache ~/.cache/autoresearch_biomed \
      --out outputs/tfidf_pubmedqa_metrics.tsv \
      --pred-out outputs/tfidf_pubmedqa_predictions.tsv
"""

from __future__ import annotations

import argparse
import csv
import json
import os
from collections import Counter


LABELS = ("yes", "no", "maybe")


def load_split(cache: str, split: str) -> list[dict[str, str]]:
    path = os.path.join(os.path.expanduser(cache), "processed", f"{split}.jsonl")
    with open(path, "r", encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def text_of(row: dict[str, str]) -> str:
    return row["question"] + "\n" + row["context"]


def macro_f1(y_true: list[str], y_pred: list[str]) -> tuple[float, dict[str, float]]:
    f1s = []
    by_label = {}
    for label in LABELS:
        tp = sum(a == label and b == label for a, b in zip(y_true, y_pred))
        fp = sum(a != label and b == label for a, b in zip(y_true, y_pred))
        fn = sum(a == label and b != label for a, b in zip(y_true, y_pred))
        precision = tp / (tp + fp) if tp + fp else 0.0
        recall = tp / (tp + fn) if tp + fn else 0.0
        f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
        f1s.append(f1)
        by_label[label] = f1
    return sum(f1s) / len(f1s), by_label


def brier_score(y_true: list[str], probs: list[list[float]]) -> float:
    label_to_idx = {label: i for i, label in enumerate(LABELS)}
    total = 0.0
    for truth, row_probs in zip(y_true, probs):
        target = [0.0] * len(LABELS)
        target[label_to_idx[truth]] = 1.0
        total += sum((p - t) ** 2 for p, t in zip(row_probs, target))
    return total / len(y_true)


def score_rows(model_name: str, split: str, y_true: list[str], y_pred: list[str],
               probs: list[list[float]]) -> dict[str, object]:
    acc = sum(a == b for a, b in zip(y_true, y_pred)) / len(y_true)
    mf1, class_f1 = macro_f1(y_true, y_pred)
    return {
        "model": model_name,
        "split": split,
        "n": len(y_true),
        "acc": acc,
        "macro_f1": mf1,
        "brier": brier_score(y_true, probs),
        "f1_yes": class_f1["yes"],
        "f1_no": class_f1["no"],
        "f1_maybe": class_f1["maybe"],
    }


def aligned_predict_proba(pipe, texts: list[str]) -> list[list[float]]:
    raw_probs = pipe.predict_proba(texts)
    classes = pipe.named_steps["clf"].classes_.tolist()
    class_to_idx = {label: i for i, label in enumerate(classes)}
    return [
        [float(row[class_to_idx[label]]) for label in LABELS]
        for row in raw_probs
    ]


def main() -> None:
    parser = argparse.ArgumentParser(description="Run TF-IDF PubMedQA baselines")
    parser.add_argument("--cache", default="~/.cache/autoresearch_biomed")
    parser.add_argument("--out", required=True)
    parser.add_argument("--pred-out", required=True)
    args = parser.parse_args()

    try:
        from sklearn.feature_extraction.text import TfidfVectorizer
        from sklearn.linear_model import LogisticRegression
        from sklearn.pipeline import Pipeline
    except ImportError as exc:
        raise SystemExit("Install scikit-learn first: uv add scikit-learn") from exc

    os.makedirs(os.path.dirname(args.out), exist_ok=True)
    os.makedirs(os.path.dirname(args.pred_out), exist_ok=True)

    splits = {name: load_split(args.cache, name) for name in ("train", "val", "test")}
    x = {name: [text_of(row) for row in rows] for name, rows in splits.items()}
    y = {name: [row["label"] for row in rows] for name, rows in splits.items()}

    majority = Counter(y["train"]).most_common(1)[0][0]
    metric_rows = []
    pred_rows = []
    for split in ("val", "test"):
        pred = [majority] * len(y[split])
        probs = [[1.0 if label == majority else 0.0 for label in LABELS] for _ in pred]
        metric_rows.append(score_rows("majority_train", split, y[split], pred, probs))

    candidates = []
    for class_weight in (None, "balanced"):
        for c_value in (0.01, 0.1, 1.0, 10.0):
            for ngram_range in ((1, 1), (1, 2)):
                name = f"tfidf_lr_c{c_value}_ng{ngram_range[0]}{ngram_range[1]}_cw{class_weight or 'none'}"
                pipe = Pipeline([
                    ("tfidf", TfidfVectorizer(
                        lowercase=True,
                        ngram_range=ngram_range,
                        min_df=1,
                        max_features=50000,
                        sublinear_tf=True,
                    )),
                    ("clf", LogisticRegression(
                        C=c_value,
                        class_weight=class_weight,
                        max_iter=5000,
                        solver="lbfgs",
                    )),
                ])
                pipe.fit(x["train"], y["train"])
                val_pred = pipe.predict(x["val"]).tolist()
                val_probs = aligned_predict_proba(pipe, x["val"])
                val_metrics = score_rows(name, "val", y["val"], val_pred, val_probs)
                candidates.append((val_metrics["macro_f1"], val_metrics["brier"], name, pipe, val_metrics))
                metric_rows.append(val_metrics)

    candidates.sort(key=lambda item: (-item[0], item[1]))
    best_name = candidates[0][2]
    best_pipe = candidates[0][3]
    test_pred = best_pipe.predict(x["test"]).tolist()
    test_probs = aligned_predict_proba(best_pipe, x["test"])
    metric_rows.append(score_rows(best_name + "_selected_on_val", "test", y["test"], test_pred, test_probs))

    with open(args.out, "w", encoding="utf-8", newline="") as f:
        fieldnames = ["model", "split", "n", "acc", "macro_f1", "brier", "f1_yes", "f1_no", "f1_maybe"]
        writer = csv.DictWriter(f, fieldnames=fieldnames, delimiter="\t")
        writer.writeheader()
        writer.writerows(metric_rows)

    for split in ("val", "test"):
        pred = best_pipe.predict(x[split]).tolist()
        probs = aligned_predict_proba(best_pipe, x[split])
        for row, truth, prediction, prob in zip(splits[split], y[split], pred, probs):
            pred_rows.append({
                "model": best_name,
                "split": split,
                "pmid": row["pmid"],
                "truth": truth,
                "prediction": prediction,
                "prob_yes": prob[LABELS.index("yes")],
                "prob_no": prob[LABELS.index("no")],
                "prob_maybe": prob[LABELS.index("maybe")],
            })

    with open(args.pred_out, "w", encoding="utf-8", newline="") as f:
        fieldnames = ["model", "split", "pmid", "truth", "prediction", "prob_yes", "prob_no", "prob_maybe"]
        writer = csv.DictWriter(f, fieldnames=fieldnames, delimiter="\t")
        writer.writeheader()
        writer.writerows(pred_rows)

    print(f"selected_on_val={best_name}")
    print(f"wrote {args.out}")
    print(f"wrote {args.pred_out}")


if __name__ == "__main__":
    main()
