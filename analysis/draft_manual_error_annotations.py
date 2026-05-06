"""
Draft manual-style PubMedQA error annotations from the review template.

These annotations are AI-assisted triage drafts, not final human annotations.
They are intended to speed up author review and should be confirmed manually
before manuscript submission.

Usage:
    uv run python analysis/draft_manual_error_annotations.py \
      --template outputs/innovation_audit/manual_error_analysis/manual_error_analysis_template.tsv \
      --out outputs/innovation_audit/manual_error_analysis/manual_error_analysis_final_draft.tsv \
      --summary-out outputs/manuscript_tables/table8_manual_error_taxonomy_draft.tsv
"""

from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd


def pred_distribution(row: pd.Series, prefix: str) -> str:
    seq = str(row[f"{prefix}_prediction_sequence"])
    counts = {label: seq.split(",").count(label) for label in ["yes", "no", "maybe"]}
    return ",".join(f"{label}:{counts[label]}/5" for label in ["yes", "no", "maybe"])


def primary_error_type(row: pd.Series) -> str:
    effect = row["agent_effect_type"]
    category = row["primary_heuristic_category"]
    if effect == "agent_corrected_random_yes_collapse":
        return "random_yes_collapse_corrected_by_agent"
    if effect == "agent_overcorrected_random_correct":
        return "agent_overcorrection_from_yes"
    if effect == "agent_increased_instability":
        return "seed_instability"
    if row["truth"] == "maybe":
        return "maybe_label_ambiguity"
    if "negative_or_no_effect" in category:
        return "negation_or_no_effect"
    if "statistical" in category:
        return "statistical_reasoning"
    if "diagnostic" in category:
        return "diagnostic_or_biomarker"
    if "procedure" in category:
        return "procedure_or_surgery"
    if "intervention" in category:
        return "intervention_or_comparative_effect"
    return "general_evidence_interpretation"


def audit_bucket(row: pd.Series) -> str:
    effect = row["agent_effect_type"]
    if effect == "agent_corrected_random_yes_collapse":
        return "agent_corrected_no_example"
    if effect == "agent_overcorrected_random_correct":
        return "agent_overcorrected_yes_example"
    if effect == "agent_increased_instability":
        return f"seed_instability_{row['truth']}"
    return effect


def bool_flag(condition: bool) -> str:
    return "yes" if condition else "no"


def biomedical_reason(row: pd.Series) -> str:
    category = row["primary_heuristic_category"]
    truth = row["truth"]
    long_answer = str(row.get("long_answer_snippet", "")).strip()
    if category == "negative_or_no_effect":
        return "Conclusion language suggests a negative, no-effect, or not-necessary answer."
    if category == "positive_effect_or_association":
        return "Conclusion language suggests a positive association, effect, or utility."
    if category == "uncertain_or_qualified_conclusion":
        return "Conclusion contains qualified language that may blur yes/no/maybe boundaries."
    if category == "statistical_reasoning":
        return "Answer likely depends on interpreting statistical association or significance."
    if category == "diagnostic_or_biomarker":
        return "Question concerns diagnostic marker or biomarker utility."
    if category == "procedure_or_surgery":
        return "Question concerns surgical/procedural outcome interpretation."
    if category == "intervention_or_comparative_effect":
        return "Question concerns treatment or comparator effects."
    if truth == "maybe":
        return "Maybe label likely reflects incomplete or qualified evidence."
    if long_answer:
        return "Review conclusion text for evidence direction and qualification."
    return "General biomedical evidence interpretation."


def reviewer_decision(row: pd.Series) -> str:
    effect = row["agent_effect_type"]
    if effect == "agent_corrected_random_yes_collapse":
        return "candidate_agent_benefit"
    if effect == "agent_overcorrected_random_correct":
        return "candidate_agent_harm"
    if effect == "agent_increased_instability":
        return "candidate_seed_instability"
    return "candidate_contextual_review"


def build_annotations(template: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for _, row in template.iterrows():
        error_type = primary_error_type(row)
        out = {
            "pmid": row["pmid"],
            "pubmed_url": row["pubmed_url"],
            "question": row["question"],
            "gold_label": row["truth"],
            "random_pred_distribution": pred_distribution(row, "random_primary_best_7147e14"),
            "agent_pred_distribution": pred_distribution(row, "agent_aux_a20f5b7"),
            "audit_bucket": audit_bucket(row),
            "primary_error_type": error_type,
            "biomedical_reason": biomedical_reason(row),
            "requires_quantitative_reasoning": bool_flag(
                row["primary_heuristic_category"] in {"statistical_reasoning", "observational_risk_or_association"}
            ),
            "negation_or_no_effect": bool_flag(row["primary_heuristic_category"] == "negative_or_no_effect"),
            "label_ambiguity": bool_flag(row["truth"] == "maybe" or row["primary_heuristic_category"] == "uncertain_or_qualified_conclusion"),
            "agent_correct_rate": row["agent_aux_a20f5b7_correct_rate"],
            "random_correct_rate": row["random_primary_best_7147e14_correct_rate"],
            "agent_flip_rate": row["agent_aux_a20f5b7_flip_rate"],
            "random_flip_rate": row["random_primary_best_7147e14_flip_rate"],
            "delta_correct_agent_minus_random": row["delta_correct_rate_agent_minus_random"],
            "reviewer_decision": reviewer_decision(row),
            "review_status": "needs_author_confirmation",
            "notes": (
                "Draft annotation generated from validation predictions and PubMedQA text; "
                "confirm manually before manuscript use."
            ),
            "long_answer_snippet": row.get("long_answer_snippet", ""),
        }
        rows.append(out)
    return pd.DataFrame(rows)


def summarize(annotations: pd.DataFrame) -> pd.DataFrame:
    return annotations.groupby(["audit_bucket", "primary_error_type", "gold_label"]).agg(
        n=("pmid", "count"),
        mean_delta_correct_agent_minus_random=("delta_correct_agent_minus_random", "mean"),
        mean_agent_flip_rate=("agent_flip_rate", "mean"),
        example_pmids=("pmid", lambda x: ",".join(map(str, list(x)[:5]))),
    ).reset_index().sort_values(["audit_bucket", "primary_error_type", "gold_label"])


def main() -> None:
    parser = argparse.ArgumentParser(description="Draft manual PubMedQA error annotations")
    parser.add_argument("--template", default="outputs/innovation_audit/manual_error_analysis/manual_error_analysis_template.tsv")
    parser.add_argument("--out", default="outputs/innovation_audit/manual_error_analysis/manual_error_analysis_final_draft.tsv")
    parser.add_argument("--summary-out", default="outputs/manuscript_tables/table8_manual_error_taxonomy_draft.tsv")
    args = parser.parse_args()

    template = pd.read_csv(args.template, sep="\t", dtype={"pmid": str})
    annotations = build_annotations(template)
    summary = summarize(annotations)

    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    annotations.to_csv(out_path, sep="\t", index=False)

    summary_path = Path(args.summary_out)
    summary_path.parent.mkdir(parents=True, exist_ok=True)
    summary.to_csv(summary_path, sep="\t", index=False)
    print(f"wrote {len(annotations)} draft annotations to {out_path}")
    print(f"wrote summary to {summary_path}")


if __name__ == "__main__":
    main()
