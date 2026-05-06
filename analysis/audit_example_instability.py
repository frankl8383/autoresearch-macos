"""
Audit per-example prediction instability across repeated PubMedQA validation seeds.

This script turns saved prediction TSVs into example-level audit tables:
  - within-configuration seed instability;
  - agent auxiliary vs random primary per-example deltas;
  - high-priority examples for manual biomedical error analysis.

Usage:
    uv run python analysis/audit_example_instability.py \
      --results results_repeated_controls.tsv \
      --processed ~/.cache/autoresearch_biomed/processed/val.jsonl \
      --outdir outputs/innovation_audit/example_instability
"""

from __future__ import annotations

import argparse
import json
import math
from collections import Counter, defaultdict
from pathlib import Path

import pandas as pd


LABELS = ("yes", "no", "maybe")
FOCUS_CONFIGS = ("agent_aux_a20f5b7", "random_primary_best_7147e14")
DISPLAY_NAMES = {
    "agent_aux_a20f5b7": "Agent auxiliary",
    "random_primary_best_7147e14": "Random primary",
    "manual_baseline_f1664dd": "Manual baseline",
    "manual_warmup10_da0044c": "Manual warmup",
    "random_accuracy_best_7e73835": "Random accuracy",
    "random_brier_best_8dc23be": "Random Brier",
    "random_macro_f1_best_8a1209b": "Random macro-F1",
}


def read_jsonl(path: Path) -> list[dict[str, object]]:
    with path.open("r", encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def load_metadata(path: Path) -> dict[str, dict[str, object]]:
    rows = read_jsonl(path)
    out = {}
    for row in rows:
        context = str(row.get("context", "")).replace("\n", " ")
        long_answer = str(row.get("long_answer", "")).replace("\n", " ")
        out[str(row["pmid"])] = {
            "question": row.get("question", ""),
            "context_snippet": context[:280],
            "long_answer_snippet": long_answer[:220],
            "year": row.get("year", ""),
        }
    return out


def load_prediction_rows(results_path: Path, root: Path) -> pd.DataFrame:
    results = pd.read_csv(results_path, sep="\t")
    results = results[(results["split"] == "val") & (results["status"] == "ok")].copy()
    frames = []
    for _, row in results.iterrows():
        pred_path = root / str(row["predictions"])
        preds = pd.read_csv(pred_path, sep="\t")
        preds["config_name"] = row["config_name"]
        preds["display_name"] = DISPLAY_NAMES.get(row["config_name"], row["config_name"])
        preds["group"] = row["group"]
        preds["seed"] = int(row["seed"])
        frames.append(preds)
    return pd.concat(frames, ignore_index=True)


def entropy_from_counts(counts: Counter[str], n: int) -> float:
    if n == 0:
        return math.nan
    entropy = 0.0
    for label in LABELS:
        p = counts[label] / n
        if p > 0:
            entropy -= p * math.log(p)
    return entropy / math.log(len(LABELS))


def majority_label(counts: Counter[str]) -> str:
    # Deterministic tie-break follows LABELS order.
    return max(LABELS, key=lambda label: (counts[label], -LABELS.index(label)))


def summarize_config_examples(preds: pd.DataFrame, metadata: dict[str, dict[str, object]]) -> pd.DataFrame:
    rows = []
    for (config_name, pmid), subset in preds.groupby(["config_name", "pmid"], sort=True):
        truth_values = sorted(set(subset["truth"]))
        if len(truth_values) != 1:
            raise ValueError(f"Truth mismatch for {config_name} PMID {pmid}: {truth_values}")
        truth = truth_values[0]
        counts = Counter(subset["prediction"])
        n = len(subset)
        mode = majority_label(counts)
        row = {
            "config_name": config_name,
            "display_name": DISPLAY_NAMES.get(config_name, config_name),
            "pmid": str(pmid),
            "truth": truth,
            "n_seeds": n,
            "mode_prediction": mode,
            "mode_count": counts[mode],
            "agreement_rate": counts[mode] / n,
            "flip_rate": 1.0 - counts[mode] / n,
            "prediction_entropy": entropy_from_counts(counts, n),
            "correct_rate": (subset["prediction"] == truth).mean(),
            "mean_truth_prob": subset[f"prob_{truth}"].mean(),
            "mean_top_prob": subset[[f"prob_{label}" for label in LABELS]].max(axis=1).mean(),
            "prediction_sequence": ",".join(subset.sort_values("seed")["prediction"].tolist()),
        }
        for label in LABELS:
            row[f"pred_{label}_count"] = counts[label]
            row[f"mean_prob_{label}"] = subset[f"prob_{label}"].mean()
        row.update(metadata.get(str(pmid), {}))
        rows.append(row)
    return pd.DataFrame(rows)


def compare_focus_configs(example_summary: pd.DataFrame) -> pd.DataFrame:
    focus = example_summary[example_summary["config_name"].isin(FOCUS_CONFIGS)].copy()
    wide = focus.pivot(index=["pmid", "truth"], columns="config_name")
    rows = []
    for pmid, truth in wide.index:
        row = {
            "pmid": pmid,
            "truth": truth,
        }
        for config in FOCUS_CONFIGS:
            for col in [
                "mode_prediction",
                "agreement_rate",
                "flip_rate",
                "prediction_entropy",
                "correct_rate",
                "mean_truth_prob",
                "mean_top_prob",
                "prediction_sequence",
            ]:
                row[f"{config}_{col}"] = wide.loc[(pmid, truth), (col, config)]
        row["delta_correct_rate_agent_minus_random"] = (
            row["agent_aux_a20f5b7_correct_rate"]
            - row["random_primary_best_7147e14_correct_rate"]
        )
        row["delta_truth_prob_agent_minus_random"] = (
            row["agent_aux_a20f5b7_mean_truth_prob"]
            - row["random_primary_best_7147e14_mean_truth_prob"]
        )
        row["delta_flip_rate_agent_minus_random"] = (
            row["agent_aux_a20f5b7_flip_rate"]
            - row["random_primary_best_7147e14_flip_rate"]
        )
        row["mode_prediction_changed"] = (
            row["agent_aux_a20f5b7_mode_prediction"]
            != row["random_primary_best_7147e14_mode_prediction"]
        )
        rows.append(row)
    return pd.DataFrame(rows)


def add_metadata(df: pd.DataFrame, metadata: dict[str, dict[str, object]]) -> pd.DataFrame:
    rows = []
    for _, row in df.iterrows():
        out = row.to_dict()
        out.update(metadata.get(str(row["pmid"]), {}))
        rows.append(out)
    return pd.DataFrame(rows)


def priority_examples(example_summary: pd.DataFrame, deltas: pd.DataFrame, metadata: dict[str, dict[str, object]]) -> tuple[pd.DataFrame, pd.DataFrame]:
    unstable = example_summary.sort_values(
        ["flip_rate", "prediction_entropy", "mean_top_prob"],
        ascending=[False, False, True],
    ).head(40)
    shifted = deltas.assign(
        abs_delta_correct=lambda df: df["delta_correct_rate_agent_minus_random"].abs(),
        abs_delta_truth_prob=lambda df: df["delta_truth_prob_agent_minus_random"].abs(),
    ).sort_values(
        ["mode_prediction_changed", "abs_delta_correct", "abs_delta_truth_prob"],
        ascending=[False, False, False],
    ).head(40)
    return unstable.reset_index(drop=True), add_metadata(shifted.reset_index(drop=True), metadata)


def write_manifest(outdir: Path) -> None:
    lines = [
        "# Per-Example Instability Audit",
        "",
        "Generated by `analysis/audit_example_instability.py`.",
        "",
        "## Concept",
        "",
        "The audit treats each PubMedQA PMID as a unit and measures prediction",
        "agreement across repeated seeds. It highlights examples where predictions",
        "flip across seeds or where the agent auxiliary objective changes behavior",
        "relative to the BPB-selected random primary configuration.",
        "",
        "## Files",
        "",
        "- `example_instability_by_config.tsv`: per-configuration, per-example instability.",
        "- `agent_vs_random_example_deltas.tsv`: agent auxiliary minus random primary deltas.",
        "- `high_instability_examples.tsv`: examples prioritized for manual error analysis.",
        "- `agent_random_shift_examples.tsv`: examples whose behavior changed most between agent and random.",
    ]
    (outdir / "README.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description="Audit per-example prediction instability")
    parser.add_argument("--results", default="results_repeated_controls.tsv")
    parser.add_argument(
        "--processed",
        default=str(Path.home() / ".cache" / "autoresearch_biomed" / "processed" / "val.jsonl"),
    )
    parser.add_argument("--outdir", default="outputs/innovation_audit/example_instability")
    args = parser.parse_args()

    root = Path.cwd()
    outdir = Path(args.outdir)
    outdir.mkdir(parents=True, exist_ok=True)
    metadata = load_metadata(Path(args.processed))
    preds = load_prediction_rows(Path(args.results), root)
    example_summary = summarize_config_examples(preds, metadata)
    deltas = compare_focus_configs(example_summary)
    unstable, shifted = priority_examples(example_summary, deltas, metadata)

    example_summary.to_csv(outdir / "example_instability_by_config.tsv", sep="\t", index=False)
    deltas.to_csv(outdir / "agent_vs_random_example_deltas.tsv", sep="\t", index=False)
    unstable.to_csv(outdir / "high_instability_examples.tsv", sep="\t", index=False)
    shifted.to_csv(outdir / "agent_random_shift_examples.tsv", sep="\t", index=False)
    write_manifest(outdir)

    print(f"wrote example instability audit to {outdir}")


if __name__ == "__main__":
    main()
