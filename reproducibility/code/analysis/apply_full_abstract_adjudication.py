"""
Apply full-abstract adjudication for manual error-analysis cases.

This resolves the PubMedQA examples that GPT-5.5 Pro marked as requiring full
abstract review. The review remains an illustrative audit artifact rather than
multi-reviewer expert adjudication.

Usage:
    uv run python analysis/apply_full_abstract_adjudication.py
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd


FULL_ABSTRACT_DECISIONS = [
    {
        "pmid": "27554179",
        "full_abstract_decision": "confirmed_after_full_abstract",
        "final_bucket": "agent_corrected_no_collapse_negative_or_no_effect",
        "final_manuscript_use": "supplementary_table_only",
        "final_needs_full_abstract": "no",
        "full_abstract_reason": "Full conclusion explicitly says routine station 9 lymph-node dissection may not be necessary, confirming a clean no-label corrected-collapse case; kept as supplementary because main text already has cleaner corrected-no examples.",
    },
    {
        "pmid": "23453079",
        "full_abstract_decision": "confirmed_after_full_abstract",
        "final_bucket": "agent_overcorrected_or_unstable_qualified_yes",
        "final_manuscript_use": "supplementary_table_only",
        "final_needs_full_abstract": "no",
        "full_abstract_reason": "Full abstract supports a partial yes: trilobar morphology affected postvoid residual reduction while other outcomes were similar; useful as a mixed-outcome overcorrection example, not a main-text case.",
    },
    {
        "pmid": "10430303",
        "full_abstract_decision": "confirmed_after_full_abstract",
        "final_bucket": "agent_overcorrected_or_unstable_qualified_yes",
        "final_manuscript_use": "supplementary_table_only",
        "final_needs_full_abstract": "no",
        "full_abstract_reason": "Full abstract supports influence on Kupffer/endothelial-cell activity but qualifies clinical significance, making it a qualified yes overcorrection example.",
    },
    {
        "pmid": "19504993",
        "full_abstract_decision": "confirmed_after_full_abstract",
        "final_bucket": "agent_overcorrected_clear_yes",
        "final_manuscript_use": "supplementary_table_only",
        "final_needs_full_abstract": "no",
        "full_abstract_reason": "Full conclusion states Fournier gangrene remains a surgical emergency, confirming the yes label and an agent overcorrection pattern.",
    },
    {
        "pmid": "23379759",
        "full_abstract_decision": "confirmed_after_full_abstract",
        "final_bucket": "seed_instability_on_clear_yes",
        "final_manuscript_use": "supplementary_table_only",
        "final_needs_full_abstract": "no",
        "full_abstract_reason": "Full abstract explicitly says early second-look procedures reduce conversion to open mastoidectomy, confirming the yes label and seed-instability interpretation.",
    },
    {
        "pmid": "19351635",
        "full_abstract_decision": "confirmed_after_full_abstract",
        "final_bucket": "maybe_class_failure_or_label_ambiguity",
        "final_manuscript_use": "supplementary_table_only",
        "final_needs_full_abstract": "no",
        "full_abstract_reason": "Full abstract shows mixed care adequacy: some delays and investigations differed by age while treatments and other processes were similar, supporting label ambiguity rather than a clean yes/no example.",
    },
    {
        "pmid": "20736672",
        "full_abstract_decision": "revise_after_full_abstract",
        "final_bucket": "maybe_class_failure_or_label_ambiguity",
        "final_manuscript_use": "supplementary_table_only",
        "final_needs_full_abstract": "no",
        "full_abstract_reason": "Full abstract is strongly yes-like across three studies but contains exploratory/training-practice qualification; use only as maybe-label ambiguity, not seed instability.",
    },
    {
        "pmid": "16538201",
        "full_abstract_decision": "revise_after_full_abstract",
        "final_bucket": "maybe_class_failure_or_label_ambiguity",
        "final_manuscript_use": "supplementary_table_only",
        "final_needs_full_abstract": "no",
        "full_abstract_reason": "Full abstract is yes-like for occlusions and complicated lesions but not uniformly significant across all lesion types; use as mixed positive/maybe ambiguity.",
    },
    {
        "pmid": "27184293",
        "full_abstract_decision": "confirmed_after_full_abstract",
        "final_bucket": "maybe_class_failure_or_label_ambiguity",
        "final_manuscript_use": "supplementary_table_only",
        "final_needs_full_abstract": "no",
        "full_abstract_reason": "Full abstract says contaminated products may be safe under antibiotic prophylaxis; this is a qualified safety/no-effect statement and remains a maybe-class ambiguity case.",
    },
    {
        "pmid": "25592625",
        "full_abstract_decision": "confirmed_after_full_abstract",
        "final_bucket": "agent_corrected_no_collapse_limited_utility_or_independence",
        "final_manuscript_use": "supplementary_table_only",
        "final_needs_full_abstract": "no",
        "full_abstract_reason": "Full abstract supports limited value of pretreatment ECG but notes hypotension may occur during treatment; this is a mixed monitoring-caution no example suitable only for supplement.",
    },
    {
        "pmid": "15483019",
        "full_abstract_decision": "confirmed_after_full_abstract",
        "final_bucket": "seed_instability_on_qualified_yes",
        "final_manuscript_use": "supplementary_table_only",
        "final_needs_full_abstract": "no",
        "full_abstract_reason": "Full abstract confirms eligibility for chemotherapy protocol is prognostic but emphasizes eligibility bias and need for randomized trials, supporting qualified yes instability.",
    },
]


def main() -> None:
    root = Path(__file__).resolve().parents[1]
    manual_dir = root / "outputs" / "innovation_audit" / "manual_error_analysis"
    table_dir = root / "outputs" / "manuscript_tables"

    confirmed = pd.read_csv(
        manual_dir / "manual_error_analysis_gpt55pro_confirmed.tsv",
        sep="\t",
        dtype={"pmid": str},
    )
    abstracts = pd.read_csv(
        manual_dir / "pubmed_full_abstracts.tsv",
        sep="\t",
        dtype={"pmid": str},
    )
    decisions = pd.DataFrame(FULL_ABSTRACT_DECISIONS)

    full_review = confirmed.merge(decisions, on="pmid", how="left")
    full_review = full_review.merge(
        abstracts[["pmid", "title", "journal", "year", "structured_abstract"]],
        on="pmid",
        how="left",
    )

    no_full_review = full_review["full_abstract_decision"].isna()
    full_review.loc[no_full_review, "full_abstract_decision"] = "not_required"
    full_review.loc[no_full_review, "final_bucket"] = full_review.loc[no_full_review, "recommended_bucket"]
    full_review.loc[no_full_review, "final_manuscript_use"] = full_review.loc[no_full_review, "manuscript_use"]
    full_review.loc[no_full_review, "final_needs_full_abstract"] = full_review.loc[no_full_review, "needs_full_abstract"]
    full_review.loc[no_full_review, "full_abstract_reason"] = full_review.loc[no_full_review, "reason"]

    full_review["final_main_text_candidate"] = full_review["final_manuscript_use"].eq("main_text_example")
    full_review["final_review_source"] = "gpt55pro_confirmation_plus_pubmed_full_abstract_review_20260505"

    cols = [
        "case_id", "pmid", "pubmed_url", "question", "gold_label",
        "audit_bucket", "primary_error_type", "decision", "recommended_bucket",
        "full_abstract_decision", "final_bucket", "final_manuscript_use",
        "final_needs_full_abstract", "final_main_text_candidate",
        "random_pred_distribution", "agent_pred_distribution",
        "agent_correct_rate", "random_correct_rate",
        "agent_flip_rate", "random_flip_rate", "delta_correct_agent_minus_random",
        "full_abstract_reason", "reason", "title", "journal", "year",
        "long_answer_snippet", "structured_abstract", "final_review_source",
    ]
    full_review[cols].sort_values("case_id").to_csv(
        manual_dir / "manual_error_analysis_final_reviewed.tsv",
        sep="\t",
        index=False,
    )

    full_review.loc[
        full_review["full_abstract_decision"].ne("not_required"),
        [
            "case_id", "pmid", "gold_label", "question", "decision",
            "full_abstract_decision", "final_bucket", "final_manuscript_use",
            "full_abstract_reason",
        ],
    ].sort_values("case_id").to_csv(
        table_dir / "table11_full_abstract_adjudication.tsv",
        sep="\t",
        index=False,
    )

    summary = (
        full_review.groupby(["full_abstract_decision", "final_manuscript_use", "final_needs_full_abstract"], dropna=False)
        .size()
        .reset_index(name="n")
        .sort_values(["full_abstract_decision", "final_manuscript_use", "final_needs_full_abstract"])
    )
    summary.to_csv(table_dir / "table12_manual_error_final_use_summary.tsv", sep="\t", index=False)

    print("wrote full-abstract adjudication outputs")


if __name__ == "__main__":
    main()
