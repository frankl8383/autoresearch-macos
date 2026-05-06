"""
Apply GPT-5.5 Pro's case-by-case manual error-analysis confirmation.

The output files remain review/audit artifacts. They should not be described as
multi-reviewer expert adjudication unless a second independent reviewer is
added later.

Usage:
    uv run python analysis/apply_gpt55_manual_error_confirmation.py
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd


DECISIONS = [
    {
        "case_id": 1,
        "pmid": "27554179",
        "decision": "needs_full_abstract",
        "recommended_bucket": "probable_agent_corrected_no_collapse_negative_or_no_effect",
        "manuscript_use": "needs_more_review",
        "needs_full_abstract": "yes",
        "reason": "Behaviorally strong corrected-no example, but the key long-answer sentence is truncated before the final claim.",
    },
    {
        "case_id": 2,
        "pmid": "18435678",
        "decision": "confirmed",
        "recommended_bucket": "agent_corrected_no_collapse_negative_or_no_effect",
        "manuscript_use": "main_text_example",
        "needs_full_abstract": "no",
        "reason": "The conclusion clearly says Kell alloimmunization is generally not associated with substantial fetal thrombocytopenia.",
    },
    {
        "case_id": 3,
        "pmid": "20304513",
        "decision": "confirmed",
        "recommended_bucket": "agent_corrected_no_collapse_negative_or_no_effect",
        "manuscript_use": "main_text_example",
        "needs_full_abstract": "no",
        "reason": "The conclusion clearly states FDG is not a good surrogate tracer for tumor hypoxia.",
    },
    {
        "case_id": 4,
        "pmid": "19459018",
        "decision": "confirmed",
        "recommended_bucket": "agent_corrected_no_collapse_diagnostic_or_surgical_utility",
        "manuscript_use": "main_text_example",
        "needs_full_abstract": "no",
        "reason": "The conclusion says high CA19-9 alone should not preclude surgery, matching the no label.",
    },
    {
        "case_id": 5,
        "pmid": "26113007",
        "decision": "confirmed",
        "recommended_bucket": "agent_corrected_no_collapse_statistical_independence",
        "manuscript_use": "supplementary_table_only",
        "needs_full_abstract": "no",
        "reason": "The conclusion supports statistical independence, but agent correctness is only 3/5 seeds.",
    },
    {
        "case_id": 6,
        "pmid": "10781708",
        "decision": "confirmed",
        "recommended_bucket": "agent_corrected_no_collapse_no_universal_prophylaxis",
        "manuscript_use": "supplementary_table_only",
        "needs_full_abstract": "no",
        "reason": "The conclusion says prophylaxis is not justified for all patients, but includes qualification about further studies.",
    },
    {
        "case_id": 7,
        "pmid": "23999452",
        "decision": "confirmed",
        "recommended_bucket": "agent_overcorrected_clear_positive_association",
        "manuscript_use": "main_text_example",
        "needs_full_abstract": "no",
        "reason": "The conclusion clearly supports increased cardiovascular risk, while the agent predicts no in all seeds.",
    },
    {
        "case_id": 8,
        "pmid": "23972333",
        "decision": "revise",
        "recommended_bucket": "agent_overcorrected_yes_with_seed_instability",
        "manuscript_use": "supplementary_table_only",
        "needs_full_abstract": "no",
        "reason": "The yes label is clear, but the agent predictions are mixed rather than a stable no overcorrection.",
    },
    {
        "case_id": 9,
        "pmid": "23453079",
        "decision": "needs_full_abstract",
        "recommended_bucket": "mixed_yes_outcome_overcorrection_needs_review",
        "manuscript_use": "needs_more_review",
        "needs_full_abstract": "yes",
        "reason": "The outcome is mixed or partial yes, and the snippet is truncated before the complete conclusion.",
    },
    {
        "case_id": 10,
        "pmid": "24191126",
        "decision": "confirmed",
        "recommended_bucket": "agent_overcorrected_clear_biomarker_utility_yes",
        "manuscript_use": "main_text_example",
        "needs_full_abstract": "no",
        "reason": "The conclusion clearly says CA72-4 can be useful, while the agent usually predicts no.",
    },
    {
        "case_id": 11,
        "pmid": "10430303",
        "decision": "needs_full_abstract",
        "recommended_bucket": "qualified_yes_overcorrection_clinical_significance_conflict",
        "manuscript_use": "needs_more_review",
        "needs_full_abstract": "yes",
        "reason": "The snippet mixes detectable damage with no clinical significance and is truncated.",
    },
    {
        "case_id": 12,
        "pmid": "19504993",
        "decision": "needs_full_abstract",
        "recommended_bucket": "overcorrection_yes_emergency_language_needs_review",
        "manuscript_use": "needs_more_review",
        "needs_full_abstract": "yes",
        "reason": "The emergency-language yes interpretation is plausible, but the snippet is truncated and agent predictions are mixed.",
    },
    {
        "case_id": 13,
        "pmid": "23224030",
        "decision": "confirmed",
        "recommended_bucket": "seed_instability_on_clear_yes_positive_conclusion",
        "manuscript_use": "supplementary_table_only",
        "needs_full_abstract": "no",
        "reason": "The conclusion clearly supports yes, while the agent alternates between yes and no across seeds.",
    },
    {
        "case_id": 14,
        "pmid": "18568239",
        "decision": "revise",
        "recommended_bucket": "seed_instability_on_qualified_yes_surgical_experience",
        "manuscript_use": "supplementary_table_only",
        "needs_full_abstract": "no",
        "reason": "The agent is unstable, but the conclusion is qualified and somewhat indirect.",
    },
    {
        "case_id": 15,
        "pmid": "23379759",
        "decision": "needs_full_abstract",
        "recommended_bucket": "seed_instability_yes_procedure_outcome_needs_review",
        "manuscript_use": "needs_more_review",
        "needs_full_abstract": "yes",
        "reason": "The key claim about reducing conversion is truncated and needs the full abstract.",
    },
    {
        "case_id": 16,
        "pmid": "21951591",
        "decision": "confirmed",
        "recommended_bucket": "seed_instability_on_clear_yes_functional_performance",
        "manuscript_use": "main_text_example",
        "needs_full_abstract": "no",
        "reason": "The conclusion clearly supports yes, while agent predictions fluctuate across seeds.",
    },
    {
        "case_id": 17,
        "pmid": "19351635",
        "decision": "needs_full_abstract",
        "recommended_bucket": "maybe_label_ambiguity_or_qualified_negative_care_gap",
        "manuscript_use": "needs_more_review",
        "needs_full_abstract": "yes",
        "reason": "The snippet appears more no-like than maybe; the gold maybe label needs full-abstract context.",
    },
    {
        "case_id": 18,
        "pmid": "20736672",
        "decision": "needs_full_abstract",
        "recommended_bucket": "maybe_label_ambiguity_positive_conclusion_not_seed_instability",
        "manuscript_use": "needs_more_review",
        "needs_full_abstract": "yes",
        "reason": "The snippet appears yes-like, so this is more likely maybe-label ambiguity than seed instability.",
    },
    {
        "case_id": 19,
        "pmid": "16538201",
        "decision": "needs_full_abstract",
        "recommended_bucket": "maybe_label_ambiguity_positive_significance_not_seed_instability",
        "manuscript_use": "needs_more_review",
        "needs_full_abstract": "yes",
        "reason": "The snippet appears yes-like and requires full-abstract context to justify the gold maybe label.",
    },
    {
        "case_id": 20,
        "pmid": "27184293",
        "decision": "needs_full_abstract",
        "recommended_bucket": "maybe_class_failure_or_safe_no_effect_ambiguity",
        "manuscript_use": "needs_more_review",
        "needs_full_abstract": "yes",
        "reason": "The conclusion may support no or maybe rather than yes, but the gold maybe rationale needs the full abstract.",
    },
    {
        "case_id": 21,
        "pmid": "15125825",
        "decision": "confirmed",
        "recommended_bucket": "agent_overcorrected_yes_intervention_effective",
        "manuscript_use": "supplementary_table_only",
        "needs_full_abstract": "no",
        "reason": "The conclusion clearly says the intervention is effective, but both model groups show some seed flip.",
    },
    {
        "case_id": 22,
        "pmid": "23810330",
        "decision": "confirmed",
        "recommended_bucket": "agent_overcorrected_yes_association_with_qualified_trial_need",
        "manuscript_use": "supplementary_table_only",
        "needs_full_abstract": "no",
        "reason": "The conclusion supports a yes association but is qualified by a need for prospective trials.",
    },
    {
        "case_id": 23,
        "pmid": "25592625",
        "decision": "needs_full_abstract",
        "recommended_bucket": "mixed_no_limited_pretreatment_value_monitoring_caution",
        "manuscript_use": "needs_more_review",
        "needs_full_abstract": "yes",
        "reason": "The question mixes prior and during-therapy evaluation, while the snippet gives mixed pretreatment and monitoring claims.",
    },
    {
        "case_id": 24,
        "pmid": "15483019",
        "decision": "revise",
        "recommended_bucket": "seed_instability_on_qualified_yes_prognostic_bias",
        "manuscript_use": "supplementary_table_only",
        "needs_full_abstract": "yes",
        "reason": "The yes label is plausible but qualified by eligibility bias and trial-needed language; full abstract is preferred.",
    },
]

REVISED_TAXONOMY = [
    {
        "revised_bucket": "agent_corrected_no_collapse_negative_or_no_effect",
        "use": "Clear no/no-effect/not useful/not necessary examples where random primary collapsed to yes and agent shifted to no.",
        "example_pmids": "18435678;20304513",
    },
    {
        "revised_bucket": "agent_corrected_no_collapse_limited_utility_or_independence",
        "use": "No-label examples requiring limited-utility, independence, or not-universal-indication interpretation.",
        "example_pmids": "19459018;26113007;10781708",
    },
    {
        "revised_bucket": "agent_overcorrected_clear_yes",
        "use": "Clear yes examples where random was correct but agent overcorrected toward no or maybe.",
        "example_pmids": "23999452;24191126;15125825",
    },
    {
        "revised_bucket": "agent_overcorrected_or_unstable_qualified_yes",
        "use": "Gold yes examples with mixed outcomes, qualification, clinical-significance conflict, or trial-needed language.",
        "example_pmids": "23453079;10430303;23810330;15483019",
    },
    {
        "revised_bucket": "seed_instability_on_clear_yes",
        "use": "Clear yes examples where agent predictions fluctuate across seeds.",
        "example_pmids": "23224030;21951591",
    },
    {
        "revised_bucket": "maybe_class_failure_or_label_ambiguity",
        "use": "Gold maybe examples where snippet evidence appears yes-like or no-like and full abstracts are required.",
        "example_pmids": "19351635;20736672;16538201;27184293",
    },
]

MAIN_TEXT_PMIDS = {"18435678", "20304513", "19459018", "23999452", "24191126", "21951591"}


def main() -> None:
    root = Path(__file__).resolve().parents[1]
    in_path = root / "outputs" / "innovation_audit" / "manual_error_analysis" / "manual_error_analysis_final_draft.tsv"
    out_dir = root / "outputs" / "innovation_audit" / "manual_error_analysis"
    table_dir = root / "outputs" / "manuscript_tables"

    draft = pd.read_csv(in_path, sep="\t", dtype={"pmid": str})
    decisions = pd.DataFrame(DECISIONS)
    merged = draft.merge(decisions, on="pmid", how="left", validate="one_to_one")
    if merged["decision"].isna().any():
        missing = merged.loc[merged["decision"].isna(), "pmid"].tolist()
        raise RuntimeError(f"missing GPT confirmation decisions for PMIDs: {missing}")

    merged["review_source"] = "gpt55pro_manual_error_confirmation_20260505"
    merged["final_review_status"] = merged["decision"]
    merged["can_use_in_main_text"] = merged["pmid"].isin(MAIN_TEXT_PMIDS)
    merged["use_caveat"] = merged["manuscript_use"].map({
        "main_text_example": "eligible for illustrative main-text example after author check",
        "supplementary_table_only": "supplementary table only",
        "needs_more_review": "requires full abstract or additional review before use",
    })

    ordered_cols = [
        "case_id", "pmid", "pubmed_url", "question", "gold_label",
        "random_pred_distribution", "agent_pred_distribution",
        "audit_bucket", "primary_error_type", "decision",
        "recommended_bucket", "manuscript_use", "needs_full_abstract",
        "can_use_in_main_text", "reason", "biomedical_reason",
        "requires_quantitative_reasoning", "negation_or_no_effect",
        "label_ambiguity", "agent_correct_rate", "random_correct_rate",
        "agent_flip_rate", "random_flip_rate", "delta_correct_agent_minus_random",
        "review_source", "final_review_status", "use_caveat",
        "long_answer_snippet",
    ]
    merged[ordered_cols].sort_values("case_id").to_csv(
        out_dir / "manual_error_analysis_gpt55pro_confirmed.tsv",
        sep="\t",
        index=False,
    )

    summary = (
        merged.groupby(["decision", "manuscript_use", "needs_full_abstract"], dropna=False)
        .size()
        .reset_index(name="n")
        .sort_values(["decision", "manuscript_use", "needs_full_abstract"])
    )
    summary.to_csv(table_dir / "table8_manual_error_taxonomy_reviewed.tsv", sep="\t", index=False)

    merged.loc[merged["can_use_in_main_text"], [
        "case_id", "pmid", "gold_label", "question", "recommended_bucket",
        "random_pred_distribution", "agent_pred_distribution", "reason",
    ]].sort_values("case_id").to_csv(
        table_dir / "table9_manual_error_main_text_examples.tsv",
        sep="\t",
        index=False,
    )

    pd.DataFrame(REVISED_TAXONOMY).to_csv(
        table_dir / "table10_manual_error_revised_taxonomy.tsv",
        sep="\t",
        index=False,
    )

    print(f"wrote reviewed manual error-analysis outputs to {out_dir} and {table_dir}")


if __name__ == "__main__":
    main()
