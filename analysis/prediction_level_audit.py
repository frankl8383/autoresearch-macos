"""
Prediction-level audit for repeated PubMedQA validation runs.

The audit focuses on paired, example-level behavior rather than only aggregate
run metrics. It computes per-class F1, confusion matrices, predicted-label
distributions, example-level bootstrap confidence intervals, and paired
bootstrap differences for selected configurations.

Usage:
    uv run python analysis/prediction_level_audit.py \
      --results results_repeated_controls.tsv \
      --configs agent_aux_a20f5b7 random_primary_best_7147e14 \
      --comparisons agent_aux_a20f5b7:random_primary_best_7147e14 \
                    agent_aux_a20f5b7:majority_val \
                    random_primary_best_7147e14:majority_val \
      --outdir outputs/prediction_level_audit \
      --bootstrap-iters 10000
"""

from __future__ import annotations

import argparse
import csv
import math
import os
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np


LABELS = ("yes", "no", "maybe")
METRICS = ("accuracy", "macro_f1", "brier", "f1_yes", "f1_no", "f1_maybe")


def read_tsv(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def write_tsv(path: Path, rows: list[dict[str, object]], fieldnames: list[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames, delimiter="\t")
        writer.writeheader()
        writer.writerows(rows)


def mean(values: list[float]) -> float:
    return sum(values) / len(values) if values else math.nan


def sd(values: list[float]) -> float:
    if len(values) < 2:
        return math.nan
    m = mean(values)
    return (sum((value - m) ** 2 for value in values) / (len(values) - 1)) ** 0.5


def parse_repeated_results(path: Path, config_names: set[str]) -> list[dict[str, str]]:
    rows = []
    for row in read_tsv(path):
        if row.get("status") != "ok":
            continue
        if row["config_name"] in config_names:
            rows.append(row)
    return rows


def load_prediction_rows(root: Path, result_row: dict[str, str]) -> list[dict[str, object]]:
    pred_path = root / result_row["predictions"]
    rows = []
    for pred in read_tsv(pred_path):
        rows.append({
            "config_name": result_row["config_name"],
            "group": result_row["group"],
            "seed": int(result_row["seed"]),
            "pmid": pred["pmid"],
            "truth": pred["truth"],
            "prediction": pred["prediction"],
            "prob_yes": float(pred["prob_yes"]),
            "prob_no": float(pred["prob_no"]),
            "prob_maybe": float(pred["prob_maybe"]),
        })
    return rows


def add_majority_rows(rows: list[dict[str, object]], majority_name: str = "majority_val") -> list[dict[str, object]]:
    by_seed_pmid: dict[tuple[int, str], dict[str, object]] = {}
    for row in rows:
        key = (int(row["seed"]), str(row["pmid"]))
        if key not in by_seed_pmid:
            by_seed_pmid[key] = row

    by_seed: dict[int, list[dict[str, object]]] = defaultdict(list)
    for (seed, _pmid), row in by_seed_pmid.items():
        by_seed[seed].append(row)

    majority_rows = []
    for seed, seed_rows in sorted(by_seed.items()):
        counts = Counter(str(row["truth"]) for row in seed_rows)
        majority_label = counts.most_common(1)[0][0]
        for row in seed_rows:
            majority_rows.append({
                "config_name": majority_name,
                "group": "baseline",
                "seed": seed,
                "pmid": row["pmid"],
                "truth": row["truth"],
                "prediction": majority_label,
                "prob_yes": 1.0 if majority_label == "yes" else 0.0,
                "prob_no": 1.0 if majority_label == "no" else 0.0,
                "prob_maybe": 1.0 if majority_label == "maybe" else 0.0,
            })
    return majority_rows


def check_truth_alignment(rows: list[dict[str, object]]) -> tuple[list[int], list[str]]:
    truth_by_pmid: dict[str, str] = {}
    seeds = sorted({int(row["seed"]) for row in rows})
    for row in rows:
        pmid = str(row["pmid"])
        truth = str(row["truth"])
        if pmid in truth_by_pmid and truth_by_pmid[pmid] != truth:
            raise ValueError(f"Truth mismatch for PMID {pmid}: {truth_by_pmid[pmid]} vs {truth}")
        truth_by_pmid[pmid] = truth
    pmids = sorted(truth_by_pmid)
    return seeds, pmids


def metric_values(rows: list[dict[str, object]]) -> dict[str, float]:
    y_true = [str(row["truth"]) for row in rows]
    y_pred = [str(row["prediction"]) for row in rows]
    n = len(rows)
    accuracy = sum(t == p for t, p in zip(y_true, y_pred)) / n if n else math.nan

    per_class = {}
    f1s = []
    for label in LABELS:
        tp = sum(t == label and p == label for t, p in zip(y_true, y_pred))
        fp = sum(t != label and p == label for t, p in zip(y_true, y_pred))
        fn = sum(t == label and p != label for t, p in zip(y_true, y_pred))
        precision = tp / (tp + fp) if tp + fp else 0.0
        recall = tp / (tp + fn) if tp + fn else 0.0
        f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
        per_class[f"precision_{label}"] = precision
        per_class[f"recall_{label}"] = recall
        per_class[f"f1_{label}"] = f1
        per_class[f"support_{label}"] = sum(t == label for t in y_true)
        per_class[f"predicted_{label}"] = sum(p == label for p in y_pred)
        f1s.append(f1)

    brier = 0.0
    for row in rows:
        for label in LABELS:
            target = 1.0 if row["truth"] == label else 0.0
            brier += (float(row[f"prob_{label}"]) - target) ** 2
    brier = brier / n if n else math.nan

    out = {
        "accuracy": accuracy,
        "macro_f1": sum(f1s) / len(f1s),
        "brier": brier,
    }
    out.update(per_class)
    return out


def rows_by_config_seed(rows: list[dict[str, object]]) -> dict[tuple[str, int], list[dict[str, object]]]:
    grouped: dict[tuple[str, int], list[dict[str, object]]] = defaultdict(list)
    for row in rows:
        grouped[(str(row["config_name"]), int(row["seed"]))].append(row)
    for key in grouped:
        grouped[key] = sorted(grouped[key], key=lambda row: str(row["pmid"]))
    return grouped


def confusion_counts(rows: list[dict[str, object]]) -> dict[tuple[str, str], int]:
    counts = {}
    for truth in LABELS:
        for pred in LABELS:
            counts[(truth, pred)] = sum(row["truth"] == truth and row["prediction"] == pred for row in rows)
    return counts


def summarize_per_seed(grouped: dict[tuple[str, int], list[dict[str, object]]]) -> tuple[list[dict[str, object]], list[dict[str, object]], list[dict[str, object]]]:
    metrics_rows = []
    per_class_rows = []
    confusion_rows = []
    for (config_name, seed), rows in sorted(grouped.items()):
        metrics = metric_values(rows)
        metrics_rows.append({
            "config_name": config_name,
            "seed": seed,
            "n": len(rows),
            "accuracy": metrics["accuracy"],
            "macro_f1": metrics["macro_f1"],
            "brier": metrics["brier"],
        })
        for label in LABELS:
            per_class_rows.append({
                "config_name": config_name,
                "seed": seed,
                "label": label,
                "support": metrics[f"support_{label}"],
                "predicted": metrics[f"predicted_{label}"],
                "precision": metrics[f"precision_{label}"],
                "recall": metrics[f"recall_{label}"],
                "f1": metrics[f"f1_{label}"],
            })
        support_by_truth = Counter(str(row["truth"]) for row in rows)
        for (truth, pred), count in confusion_counts(rows).items():
            support = support_by_truth[truth]
            confusion_rows.append({
                "config_name": config_name,
                "seed": seed,
                "truth": truth,
                "prediction": pred,
                "support": support,
                "count": count,
                "row_rate": count / support if support else math.nan,
            })
    return metrics_rows, per_class_rows, confusion_rows


def summarize_per_class(per_class_rows: list[dict[str, object]]) -> list[dict[str, object]]:
    grouped: dict[tuple[str, str], list[dict[str, object]]] = defaultdict(list)
    for row in per_class_rows:
        grouped[(str(row["config_name"]), str(row["label"]))].append(row)
    out = []
    for (config_name, label), rows in sorted(grouped.items()):
        out.append({
            "config_name": config_name,
            "label": label,
            "n_seeds": len(rows),
            "support_mean": mean([float(row["support"]) for row in rows]),
            "predicted_mean": mean([float(row["predicted"]) for row in rows]),
            "predicted_sd": sd([float(row["predicted"]) for row in rows]),
            "precision_mean": mean([float(row["precision"]) for row in rows]),
            "precision_sd": sd([float(row["precision"]) for row in rows]),
            "recall_mean": mean([float(row["recall"]) for row in rows]),
            "recall_sd": sd([float(row["recall"]) for row in rows]),
            "f1_mean": mean([float(row["f1"]) for row in rows]),
            "f1_sd": sd([float(row["f1"]) for row in rows]),
        })
    return out


def summarize_confusion(confusion_rows: list[dict[str, object]]) -> list[dict[str, object]]:
    grouped: dict[tuple[str, str, str], list[dict[str, object]]] = defaultdict(list)
    for row in confusion_rows:
        grouped[(str(row["config_name"]), str(row["truth"]), str(row["prediction"]))].append(row)
    out = []
    for (config_name, truth, pred), rows in sorted(grouped.items()):
        counts = [float(row["count"]) for row in rows]
        rates = [float(row["row_rate"]) for row in rows]
        supports = [float(row["support"]) for row in rows]
        out.append({
            "config_name": config_name,
            "truth": truth,
            "prediction": pred,
            "support_mean": mean(supports),
            "mean_count": mean(counts),
            "sd_count": sd(counts),
            "mean_row_rate": mean(rates),
            "sd_row_rate": sd(rates),
        })
    return out


def summarize_distribution(per_class_rows: list[dict[str, object]]) -> list[dict[str, object]]:
    grouped: dict[tuple[str, str], list[dict[str, object]]] = defaultdict(list)
    for row in per_class_rows:
        grouped[(str(row["config_name"]), str(row["label"]))].append(row)
    out = []
    for (config_name, label), rows in sorted(grouped.items()):
        totals = [
            sum(float(candidate["predicted"]) for candidate in per_class_rows
                if candidate["config_name"] == config_name and candidate["seed"] == row["seed"])
            for row in rows
        ]
        supports = [float(row["support"]) for row in rows]
        predicted = [float(row["predicted"]) for row in rows]
        predicted_frac = [p / t if t else math.nan for p, t in zip(predicted, totals)]
        support_frac = [s / t if t else math.nan for s, t in zip(supports, totals)]
        out.append({
            "config_name": config_name,
            "label": label,
            "support_mean": mean(supports),
            "support_fraction_mean": mean(support_frac),
            "predicted_mean": mean(predicted),
            "predicted_sd": sd(predicted),
            "predicted_fraction_mean": mean(predicted_frac),
            "predicted_fraction_sd": sd(predicted_frac),
        })
    return out


def seed_mean_metric(grouped: dict[tuple[str, int], list[dict[str, object]]], config_name: str,
                     seeds: list[int], metric_name: str, pmids: list[str] | None = None) -> float:
    values = []
    for seed in seeds:
        rows = grouped[(config_name, seed)]
        if pmids is not None:
            by_pmid = {str(row["pmid"]): row for row in rows}
            rows = [by_pmid[pmid] for pmid in pmids]
        values.append(metric_values(rows)[metric_name])
    return mean(values)


def bootstrap_metric_cis(
    grouped: dict[tuple[str, int], list[dict[str, object]]],
    config_names: list[str],
    seeds: list[int],
    pmids: list[str],
    metrics: tuple[str, ...],
    n_iters: int,
    rng: np.random.Generator,
) -> list[dict[str, object]]:
    out = []
    pmids_arr = np.array(pmids)
    for config_name in config_names:
        point = {metric: seed_mean_metric(grouped, config_name, seeds, metric) for metric in metrics}
        samples = {metric: [] for metric in metrics}
        for _ in range(n_iters):
            sampled_pmids = pmids_arr[rng.integers(0, len(pmids_arr), size=len(pmids_arr))].tolist()
            for metric in metrics:
                samples[metric].append(seed_mean_metric(grouped, config_name, seeds, metric, sampled_pmids))
        for metric in metrics:
            arr = np.array(samples[metric], dtype=float)
            out.append({
                "config_name": config_name,
                "metric": metric,
                "point": point[metric],
                "ci_low": float(np.quantile(arr, 0.025)),
                "ci_high": float(np.quantile(arr, 0.975)),
                "bootstrap_sd": float(np.std(arr, ddof=1)),
                "n_bootstrap": n_iters,
            })
    return out


def paired_bootstrap_diffs(
    grouped: dict[tuple[str, int], list[dict[str, object]]],
    comparisons: list[tuple[str, str]],
    seeds: list[int],
    pmids: list[str],
    metrics: tuple[str, ...],
    n_iters: int,
    rng: np.random.Generator,
) -> list[dict[str, object]]:
    out = []
    pmids_arr = np.array(pmids)
    for left, right in comparisons:
        point = {
            metric: seed_mean_metric(grouped, left, seeds, metric) - seed_mean_metric(grouped, right, seeds, metric)
            for metric in metrics
        }
        samples = {metric: [] for metric in metrics}
        for _ in range(n_iters):
            sampled_pmids = pmids_arr[rng.integers(0, len(pmids_arr), size=len(pmids_arr))].tolist()
            for metric in metrics:
                left_value = seed_mean_metric(grouped, left, seeds, metric, sampled_pmids)
                right_value = seed_mean_metric(grouped, right, seeds, metric, sampled_pmids)
                samples[metric].append(left_value - right_value)
        for metric in metrics:
            arr = np.array(samples[metric], dtype=float)
            p_two_sided = 2 * min(float(np.mean(arr <= 0)), float(np.mean(arr >= 0)))
            out.append({
                "left": left,
                "right": right,
                "metric": metric,
                "diff_left_minus_right": point[metric],
                "ci_low": float(np.quantile(arr, 0.025)),
                "ci_high": float(np.quantile(arr, 0.975)),
                "bootstrap_sd": float(np.std(arr, ddof=1)),
                "p_two_sided_sign": min(1.0, p_two_sided),
                "n_bootstrap": n_iters,
            })
    return out


def main() -> None:
    parser = argparse.ArgumentParser(description="Audit repeated PubMedQA predictions")
    parser.add_argument("--results", required=True)
    parser.add_argument("--configs", nargs="+", required=True)
    parser.add_argument("--comparisons", nargs="*", default=[])
    parser.add_argument("--outdir", required=True)
    parser.add_argument("--bootstrap-iters", type=int, default=10000)
    parser.add_argument("--bootstrap-seed", type=int, default=20260504)
    parser.add_argument("--include-majority", action="store_true", default=True)
    args = parser.parse_args()

    root = Path(__file__).resolve().parents[1]
    outdir = Path(args.outdir)
    outdir.mkdir(parents=True, exist_ok=True)

    config_names = set(args.configs)
    result_rows = parse_repeated_results(root / args.results, config_names)
    if not result_rows:
        raise SystemExit("No matching repeated-control rows found")

    pred_rows = []
    for result_row in result_rows:
        pred_rows.extend(load_prediction_rows(root, result_row))
    if args.include_majority:
        pred_rows.extend(add_majority_rows(pred_rows))

    seeds, pmids = check_truth_alignment(pred_rows)
    grouped = rows_by_config_seed(pred_rows)
    all_config_names = sorted({str(row["config_name"]) for row in pred_rows})
    for config_name in all_config_names:
        missing = [seed for seed in seeds if (config_name, seed) not in grouped]
        if missing:
            raise ValueError(f"{config_name} missing seeds: {missing}")

    metrics_by_seed, per_class_by_seed, confusion_by_seed = summarize_per_seed(grouped)
    per_class_summary = summarize_per_class(per_class_by_seed)
    confusion_mean = summarize_confusion(confusion_by_seed)
    distribution_summary = summarize_distribution(per_class_by_seed)

    rng = np.random.default_rng(args.bootstrap_seed)
    bootstrap_rows = bootstrap_metric_cis(
        grouped, all_config_names, seeds, pmids, METRICS, args.bootstrap_iters, rng
    )

    comparisons = []
    for item in args.comparisons:
        left, right = item.split(":", 1)
        comparisons.append((left, right))
    diff_rows = paired_bootstrap_diffs(
        grouped, comparisons, seeds, pmids, METRICS, args.bootstrap_iters, rng
    ) if comparisons else []

    write_tsv(outdir / "metrics_by_seed.tsv", metrics_by_seed,
              ["config_name", "seed", "n", "accuracy", "macro_f1", "brier"])
    write_tsv(outdir / "per_class_by_seed.tsv", per_class_by_seed,
              ["config_name", "seed", "label", "support", "predicted", "precision", "recall", "f1"])
    write_tsv(outdir / "per_class_summary.tsv", per_class_summary,
              ["config_name", "label", "n_seeds", "support_mean", "predicted_mean", "predicted_sd",
               "precision_mean", "precision_sd", "recall_mean", "recall_sd", "f1_mean", "f1_sd"])
    write_tsv(outdir / "confusion_by_seed.tsv", confusion_by_seed,
              ["config_name", "seed", "truth", "prediction", "support", "count", "row_rate"])
    write_tsv(outdir / "confusion_mean.tsv", confusion_mean,
              ["config_name", "truth", "prediction", "support_mean", "mean_count", "sd_count",
               "mean_row_rate", "sd_row_rate"])
    write_tsv(outdir / "prediction_distribution_summary.tsv", distribution_summary,
              ["config_name", "label", "support_mean", "support_fraction_mean", "predicted_mean",
               "predicted_sd", "predicted_fraction_mean", "predicted_fraction_sd"])
    write_tsv(outdir / "bootstrap_metric_ci.tsv", bootstrap_rows,
              ["config_name", "metric", "point", "ci_low", "ci_high", "bootstrap_sd", "n_bootstrap"])
    write_tsv(outdir / "paired_bootstrap_diffs.tsv", diff_rows,
              ["left", "right", "metric", "diff_left_minus_right", "ci_low", "ci_high",
               "bootstrap_sd", "p_two_sided_sign", "n_bootstrap"])

    metadata_rows = [{
        "n_examples": len(pmids),
        "seeds": ",".join(map(str, seeds)),
        "configs": ",".join(all_config_names),
        "bootstrap_iters": args.bootstrap_iters,
        "bootstrap_seed": args.bootstrap_seed,
    }]
    write_tsv(outdir / "audit_metadata.tsv", metadata_rows,
              ["n_examples", "seeds", "configs", "bootstrap_iters", "bootstrap_seed"])

    print(f"wrote audit outputs to {outdir}")


if __name__ == "__main__":
    main()
