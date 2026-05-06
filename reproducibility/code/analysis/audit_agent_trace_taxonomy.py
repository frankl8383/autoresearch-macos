"""
Build an intervention taxonomy for manual, random, and agent PubMedQA runs.

The goal is to make the autoresearch loop auditable: what kinds of changes were
attempted, which were kept, and which metrics improved or degraded.

Usage:
    uv run python analysis/audit_agent_trace_taxonomy.py \
      --results results_biomed.tsv \
      --outdir outputs/innovation_audit/agent_trace_taxonomy
"""

from __future__ import annotations

import argparse
import re
from pathlib import Path

import pandas as pd


METRICS = ("val_bpb", "pubmedqa_acc", "pubmedqa_macro_f1", "pubmedqa_brier")


def infer_group(description: str) -> str:
    desc = description.lower()
    if desc.startswith("agent"):
        return "agent"
    if desc.startswith("random"):
        return "random"
    return "manual"


def infer_family(description: str) -> str:
    desc = description.lower()
    if "auxiliary" in desc or "qa_aux" in desc or "class-balanced answer-label" in desc:
        return "auxiliary_objective"
    if "random" in desc:
        return "random_hyperparameter_search"
    if "baseline" in desc:
        return "baseline"
    if "warmup" in desc or "lr" in desc or "learning rate" in desc:
        return "learning_rate_schedule"
    if "depth" in desc or "aspect_ratio" in desc:
        return "architecture"
    if "batch" in desc:
        return "batching"
    return "other_manual_change"


def extract_tags(description: str) -> str:
    desc = description.lower()
    tags = []
    for tag, patterns in {
        "warmup": ["warmup"],
        "warmdown": ["warmdown"],
        "final_lr": ["final_lr_frac"],
        "embedding_lr": ["embedding_lr", "embedding lr"],
        "unembedding_lr": ["unembedding_lr"],
        "matrix_lr": ["matrix_lr", "matrix lr"],
        "weight_decay": ["weight_decay"],
        "batch_size": ["batch_size", "total_batch_size", "batch"],
        "depth": ["depth"],
        "aspect_ratio": ["aspect_ratio"],
        "aux_weight": ["qa_aux_weight"],
        "aux_start": ["qa_aux_start_progress", "delayed", "later"],
        "class_balanced": ["class-balanced"],
    }.items():
        if any(pattern in desc for pattern in patterns):
            tags.append(tag)
    return ",".join(tags)


def extract_params(description: str) -> dict[str, str]:
    params = {}
    for name, value in re.findall(r"([A-Z_]+)=([^,\s]+)", description):
        params[name] = value
    return params


def add_baseline_deltas(rows: pd.DataFrame) -> pd.DataFrame:
    baseline = rows.iloc[0]
    out = rows.copy()
    for metric in METRICS:
        out[f"delta_{metric}_vs_baseline"] = out[metric].astype(float) - float(baseline[metric])
    out["improved_bpb_vs_baseline"] = out["delta_val_bpb_vs_baseline"] < 0
    out["improved_macro_f1_vs_baseline"] = out["delta_pubmedqa_macro_f1_vs_baseline"] > 0
    out["improved_accuracy_vs_baseline"] = out["delta_pubmedqa_acc_vs_baseline"] > 0
    out["improved_brier_vs_baseline"] = out["delta_pubmedqa_brier_vs_baseline"] < 0
    out["macro_f1_bpb_conflict_vs_baseline"] = (
        out["improved_macro_f1_vs_baseline"] & ~out["improved_bpb_vs_baseline"]
    ) | (
        out["improved_bpb_vs_baseline"] & ~out["improved_macro_f1_vs_baseline"]
    )
    return out


def build_trace(results: pd.DataFrame) -> pd.DataFrame:
    rows = results.copy()
    rows["search_group"] = rows["description"].map(infer_group)
    rows["intervention_family"] = rows["description"].map(infer_family)
    rows["intervention_tags"] = rows["description"].map(extract_tags)
    rows["experiment_index"] = range(len(rows))
    params = rows["description"].map(extract_params)
    for param in sorted({key for item in params for key in item}):
        rows[f"param_{param}"] = [item.get(param, "") for item in params]
    rows = add_baseline_deltas(rows)
    return rows


def summarize_taxonomy(trace: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    group_summary = trace.groupby("search_group").agg(
        n=("commit", "count"),
        keep_rate=("status", lambda x: (x == "keep").mean()),
        crash_or_discard_rate=("status", lambda x: (x != "keep").mean()),
        best_val_bpb=("val_bpb", "min"),
        best_acc=("pubmedqa_acc", "max"),
        best_macro_f1=("pubmedqa_macro_f1", "max"),
        best_brier=("pubmedqa_brier", "min"),
        mean_val_bpb=("val_bpb", "mean"),
        mean_macro_f1=("pubmedqa_macro_f1", "mean"),
        macro_f1_bpb_conflict_rate=("macro_f1_bpb_conflict_vs_baseline", "mean"),
    ).reset_index()

    family_summary = trace.groupby(["search_group", "intervention_family"]).agg(
        n=("commit", "count"),
        keep_rate=("status", lambda x: (x == "keep").mean()),
        best_val_bpb=("val_bpb", "min"),
        best_acc=("pubmedqa_acc", "max"),
        best_macro_f1=("pubmedqa_macro_f1", "max"),
        best_brier=("pubmedqa_brier", "min"),
        macro_f1_bpb_conflict_rate=("macro_f1_bpb_conflict_vs_baseline", "mean"),
    ).reset_index()
    return group_summary, family_summary


def write_manifest(outdir: Path) -> None:
    lines = [
        "# Agent Trace Taxonomy",
        "",
        "Generated by `analysis/audit_agent_trace_taxonomy.py`.",
        "",
        "## Concept",
        "",
        "The taxonomy summarizes what kind of intervention each experiment attempted",
        "and whether that intervention improved BPB, downstream PubMedQA metrics, or",
        "created a conflict between the language-model proxy and downstream macro-F1.",
        "",
        "## Files",
        "",
        "- `experiment_trace_taxonomy.tsv`: one row per search experiment with tags and deltas.",
        "- `trace_group_summary.tsv`: manual/random/agent aggregate behavior.",
        "- `trace_family_summary.tsv`: aggregate behavior by intervention family.",
    ]
    (outdir / "README.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description="Audit autoresearch intervention taxonomy")
    parser.add_argument("--results", default="results_biomed.tsv")
    parser.add_argument("--outdir", default="outputs/innovation_audit/agent_trace_taxonomy")
    args = parser.parse_args()

    outdir = Path(args.outdir)
    outdir.mkdir(parents=True, exist_ok=True)
    results = pd.read_csv(args.results, sep="\t")
    trace = build_trace(results)
    group_summary, family_summary = summarize_taxonomy(trace)

    trace.to_csv(outdir / "experiment_trace_taxonomy.tsv", sep="\t", index=False)
    group_summary.to_csv(outdir / "trace_group_summary.tsv", sep="\t", index=False)
    family_summary.to_csv(outdir / "trace_family_summary.tsv", sep="\t", index=False)
    write_manifest(outdir)

    print(f"wrote agent trace taxonomy to {outdir}")


if __name__ == "__main__":
    main()
