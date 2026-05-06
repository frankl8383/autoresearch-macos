"""
Summarize repeated-seed PubMedQA control runs.

Usage:
    uv run python analysis/summarize_repeated_controls.py \
      --results results_repeated_controls.tsv \
      --out outputs/repeated_controls_summary.tsv
"""

from __future__ import annotations

import argparse
import csv
import math
from collections import defaultdict


METRICS = ("lm_val_bpb", "pubmedqa_acc", "pubmedqa_macro_f1", "pubmedqa_brier", "tokens_M")


def read_rows(path: str) -> list[dict[str, str]]:
    with open(path, "r", encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def mean(values: list[float]) -> float:
    return sum(values) / len(values) if values else math.nan


def sd(values: list[float]) -> float:
    if len(values) < 2:
        return math.nan
    m = mean(values)
    return (sum((value - m) ** 2 for value in values) / (len(values) - 1)) ** 0.5


def main() -> None:
    parser = argparse.ArgumentParser(description="Summarize repeated-control runs")
    parser.add_argument("--results", required=True)
    parser.add_argument("--out", required=True)
    args = parser.parse_args()

    rows = [row for row in read_rows(args.results) if row.get("status") == "ok"]
    groups: dict[tuple[str, str, str, str], list[dict[str, str]]] = defaultdict(list)
    for row in rows:
        key = (row["phase"], row["split"], row["config_name"], row["group"])
        groups[key].append(row)

    out_rows = []
    for (phase, split, config_name, group), group_rows in sorted(groups.items()):
        summary = {
            "phase": phase,
            "split": split,
            "config_name": config_name,
            "group": group,
            "n": len(group_rows),
            "seeds": ",".join(row["seed"] for row in group_rows),
        }
        for metric in METRICS:
            values = [float(row[metric]) for row in group_rows]
            summary[f"{metric}_mean"] = f"{mean(values):.6f}"
            summary[f"{metric}_sd"] = f"{sd(values):.6f}"
        out_rows.append(summary)

    fieldnames = [
        "phase",
        "split",
        "config_name",
        "group",
        "n",
        "seeds",
    ]
    for metric in METRICS:
        fieldnames.extend([f"{metric}_mean", f"{metric}_sd"])

    with open(args.out, "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames, delimiter="\t")
        writer.writeheader()
        writer.writerows(out_rows)


if __name__ == "__main__":
    main()
