"""
Build compact IJMI-facing main tables from the full audit outputs.

The full audit tables remain in outputs/manuscript_tables/. This script
creates short, manuscript-ready TSV and Markdown tables under
outputs/ijmi_submission_tables/.
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs" / "ijmi_submission_tables"


def fmt(x: object, digits: int = 3) -> str:
    if pd.isna(x):
        return ""
    return f"{float(x):.{digits}f}"


def fmt_ci(point: object, lo: object, hi: object, digits: int = 3) -> str:
    if pd.isna(point):
        return ""
    return f"{fmt(point, digits)} [{fmt(lo, digits)}, {fmt(hi, digits)}]"


def fmt_pm(mean: object, sd: object, digits: int = 3) -> str:
    if pd.isna(mean):
        return ""
    return f"{fmt(mean, digits)} +/- {fmt(sd, digits)}"


def write_table(name: str, df: pd.DataFrame) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    tsv = OUT / f"{name}.tsv"
    md = OUT / f"{name}.md"
    df.to_csv(tsv, sep="\t", index=False)
    md.write_text(to_markdown(df) + "\n", encoding="utf-8")
    print(f"wrote {tsv} and {md}")


def to_markdown(df: pd.DataFrame) -> str:
    cols = list(df.columns)
    lines = [
        "| " + " | ".join(cols) + " |",
        "| " + " | ".join(["---"] * len(cols)) + " |",
    ]
    for _, row in df.iterrows():
        values = []
        for col in cols:
            val = "" if pd.isna(row[col]) else str(row[col])
            values.append(val.replace("|", "\\|"))
        lines.append("| " + " | ".join(values) + " |")
    return "\n".join(lines)


def build_table1() -> None:
    src = pd.read_csv(ROOT / "outputs/manuscript_tables/table1_dataset_splits.tsv", sep="\t")
    rows = []
    for _, r in src.iterrows():
        dataset = r["dataset"]
        if dataset.startswith("PubMedQA"):
            labels = (
                f"yes {int(float(r['count_yes']))} ({fmt(r['frac_yes'])}); "
                f"no {int(float(r['count_no']))} ({fmt(r['frac_no'])}); "
                f"maybe {int(float(r['count_maybe']))} ({fmt(r['frac_maybe'])})"
            )
            role = "Primary task" if r["split"] in {"train", "val"} else "Post-freeze audit-only"
        else:
            labels = (
                f"SUPPORT {int(float(r['count_support']))} ({fmt(r['frac_support'])}); "
                f"CONTRADICT {int(float(r['count_contradict']))} ({fmt(r['frac_contradict'])}); "
                f"NEI {int(float(r['count_not_enough_info']))} ({fmt(r['frac_not_enough_info'])})"
            )
            role = "External reference stress test"
        rows.append({
            "Dataset": dataset,
            "Split": r["split"],
            "n": int(float(r["n"])),
            "Label distribution": labels,
            "Majority label": r["majority_label"],
            "Majority accuracy": fmt(r["majority_accuracy"]),
            "Majority macro-F1": fmt(r["majority_macro_f1"]),
            "Role in manuscript": role,
        })
    write_table("table1_dataset_splits_compact", pd.DataFrame(rows))


def build_table2() -> None:
    src = pd.read_csv(ROOT / "outputs/manuscript_tables/table2_repeated_seed_comparison.tsv", sep="\t")
    order = [
        "manual_baseline_f1664dd",
        "random_primary_best_7147e14",
        "random_macro_f1_best_8a1209b",
        "random_brier_best_8dc23be",
        "random_accuracy_best_7e73835",
        "agent_aux_a20f5b7",
    ]
    display = {
        "manual_baseline_f1664dd": "Manual baseline",
        "random_primary_best_7147e14": "Random primary (BPB-selected)",
        "random_macro_f1_best_8a1209b": "Random macro-F1 best",
        "random_brier_best_8dc23be": "Random Brier best",
        "random_accuracy_best_7e73835": "Random accuracy best",
        "agent_aux_a20f5b7": "Agent auxiliary",
    }
    notes = {
        "manual_baseline_f1664dd": "Manual reference",
        "random_primary_best_7147e14": "Lowest BPB among search controls",
        "random_macro_f1_best_8a1209b": "Strongest random macro-F1 control",
        "random_brier_best_8dc23be": "Calibration-oriented random control",
        "random_accuracy_best_7e73835": "Accuracy-oriented random control",
        "agent_aux_a20f5b7": "Class-balanced auxiliary objective",
    }
    src = src.set_index("config_name").loc[order].reset_index()
    rows = []
    for _, r in src.iterrows():
        rows.append({
            "Configuration": display[r["config_name"]],
            "Group": r["group"],
            "Seeds": r["seeds"],
            "lm_val_bpb": fmt_pm(r["lm_val_bpb_mean"], r["lm_val_bpb_sd"]),
            "Accuracy": fmt_pm(r["pubmedqa_acc_mean"], r["pubmedqa_acc_sd"]),
            "Macro-F1": fmt_pm(r["pubmedqa_macro_f1_mean"], r["pubmedqa_macro_f1_sd"]),
            "Brier": fmt_pm(r["pubmedqa_brier_mean"], r["pubmedqa_brier_sd"]),
            "Interpretation": notes[r["config_name"]],
        })
    write_table("table2_repeated_seed_validation_compact", pd.DataFrame(rows))


def build_table3() -> None:
    src = pd.read_csv(ROOT / "outputs/manuscript_tables/table7_full_pairwise_validation_audit.tsv", sep="\t")
    comparators = [
        ("random_primary_best_7147e14", "Random primary"),
        ("random_macro_f1_best_8a1209b", "Random macro-F1 best"),
        ("manual_baseline_f1664dd", "Manual baseline"),
        ("tfidf_lr_selected", "TF-IDF LR"),
        ("frozen_biomedbert", "Frozen BiomedBERT"),
    ]
    metrics = ["macro_f1", "f1_no", "accuracy", "brier"]
    metric_names = {
        "macro_f1": "Delta macro-F1",
        "f1_no": "Delta F1-no",
        "accuracy": "Delta accuracy",
        "brier": "Delta Brier",
    }
    notes = {
        "random_primary_best_7147e14": "Agent improves macro-F1/F1-no but worsens Brier.",
        "random_macro_f1_best_8a1209b": "Macro-F1 advantage is small and uncertain.",
        "manual_baseline_f1664dd": "Macro-F1 advantage is small and uncertain.",
        "tfidf_lr_selected": "Reference baseline is not exceeded in macro-F1.",
        "frozen_biomedbert": "Biomedical encoder remains stronger in macro-F1/F1-no.",
    }
    rows = []
    for right, name in comparators:
        row = {"Comparison": f"Agent auxiliary vs {name}"}
        sub = src[src["right"].eq(right)]
        for metric in metrics:
            r = sub[sub["metric"].eq(metric)].iloc[0]
            row[metric_names[metric]] = fmt_ci(
                r["diff_left_minus_right"], r["ci_low"], r["ci_high"]
            )
        row["Safe interpretation"] = notes[right]
        rows.append(row)
    write_table("table3_key_pairwise_validation_audit", pd.DataFrame(rows))


def build_table4() -> None:
    refs = pd.read_csv(ROOT / "outputs/manuscript_tables/table3_pubmedqa_reference_baselines.tsv", sep="\t")
    cal = pd.read_csv(ROOT / "outputs/manuscript_tables/table14_calibration_sanity.tsv", sep="\t")
    ctx = pd.read_csv(ROOT / "outputs/manuscript_tables/table13_context_use_sanity.tsv", sep="\t")
    main_models = [
        "majority_train",
        "random_primary_best_7147e14",
        "agent_aux_a20f5b7",
        "tfidf_lr_selected",
        "frozen_biomedbert",
    ]
    rows = []
    val_refs = refs[(refs["split"].eq("val")) & (refs["model"].isin(main_models))]
    val_cal = cal.set_index("model")
    for _, r in val_refs.iterrows():
        c = val_cal.loc[r["model"]]
        note = {
            "majority_train": "Accuracy reference; no minority-class behavior.",
            "random_primary_best_7147e14": "BPB-selected autoresearch control.",
            "agent_aux_a20f5b7": "No-class recovery with worse calibration diagnostics.",
            "tfidf_lr_selected": "Cheap traditional reference baseline.",
            "frozen_biomedbert": "Domain encoder reference; not compute-matched.",
        }[r["model"]]
        rows.append({
            "Model": r["display_name"],
            "Family": r["group"],
            "Input": "question + context",
            "Accuracy": fmt_ci(r["accuracy"], r["accuracy_ci_low"], r["accuracy_ci_high"]),
            "Macro-F1": fmt_ci(r["macro_f1"], r["macro_f1_ci_low"], r["macro_f1_ci_high"]),
            "Brier": fmt(r["brier"]),
            "ECE": fmt(c["ece"]),
            "Note": note,
        })
    for model, display in [("tfidf_lr", "TF-IDF LR"), ("frozen_biomedbert", "Frozen BiomedBERT")]:
        q = ctx[(ctx["model"].eq(model)) & (ctx["comparison"].str.startswith("question_only"))].iloc[0]
        s = ctx[(ctx["model"].eq(model)) & (ctx["comparison"].str.startswith("question_shuffled"))].iloc[0]
        rows.append({
            "Model": display,
            "Family": "context-use check",
            "Input": "question only",
            "Accuracy": fmt(q["comparison_accuracy"]),
            "Macro-F1": fmt(q["comparison_macro_f1"]),
            "Brier": fmt(q["comparison_brier"]),
            "ECE": "",
            "Note": "Question-only performance limits abstract-grounding claims.",
        })
        rows.append({
            "Model": display,
            "Family": "context-use check",
            "Input": "question + shuffled context",
            "Accuracy": fmt(s["comparison_accuracy"]),
            "Macro-F1": fmt(s["comparison_macro_f1"]),
            "Brier": fmt(s["comparison_brier"]),
            "ECE": "",
            "Note": "Shuffled context stress test.",
        })
    write_table("table4_reference_context_calibration_compact", pd.DataFrame(rows))


def build_table5() -> None:
    src = pd.read_csv(ROOT / "outputs/manuscript_tables/table15_claim_safety_matrix.tsv", sep="\t")
    keep = [
        "C01_agent_class_behavior_shift",
        "C02_agent_beats_random_or_manual",
        "C03_agent_calibration_improved",
        "C04_lm_val_bpb_sufficient_proxy",
        "C07_macro_f1_means_grounded_reasoning",
        "C08_manual_error_analysis",
        "C09_scifact_agent_generalization",
        "C10_clinical_utility",
        "C15_test_split_blind_confirmation",
        "C17_agent_blind_search",
    ]
    src = src.set_index("claim_id").loc[keep].reset_index()
    rows = []
    for _, r in src.iterrows():
        rows.append({
            "Claim boundary": r["claim_text"],
            "Verdict": r["verdict"],
            "Manuscript-safe wording": r["required_wording"],
            "Avoid": r["forbidden_wording"],
        })
    write_table("table5_compressed_claim_safety_matrix", pd.DataFrame(rows))


def main() -> None:
    build_table1()
    build_table2()
    build_table3()
    build_table4()
    build_table5()


if __name__ == "__main__":
    main()
