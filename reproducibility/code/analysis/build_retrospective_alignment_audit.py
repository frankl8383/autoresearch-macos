"""
Build a retrospective alignment audit for the hypothesis-first upgrade.

The hypothesis-first protocol was formalized after the initial PubMedQA
autoresearch runs. This script documents how each existing result should be
interpreted under the new guardrails, without changing any numeric results.

Usage:
    uv run python analysis/build_retrospective_alignment_audit.py
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
OUTDIR = ROOT / "outputs" / "hypothesis_audit"
TABLEDIR = ROOT / "outputs" / "manuscript_tables"


def main() -> None:
    OUTDIR.mkdir(parents=True, exist_ok=True)
    TABLEDIR.mkdir(parents=True, exist_ok=True)

    rows = [
        {
            "result_block": "Manual/random/agent single-run search",
            "original_status": "legacy_pre_protocol",
            "numeric_results_changed": "no",
            "new_protocol_effect": "Reclassified as hypothesis-generating search trace rather than confirmatory evidence.",
            "retrospective_upgrade": "Preserve logs and results_biomed.tsv; interpret single-run wins as candidates only.",
            "prospective_requirement": "Future runs must create experiment cards before execution.",
            "evidence_files": "results_biomed.tsv; run_biomed_*.log",
            "allowed_current_use": "search history and traceability",
        },
        {
            "result_block": "Agent auxiliary a20f5b7",
            "original_status": "legacy_pre_protocol_candidate",
            "numeric_results_changed": "no",
            "new_protocol_effect": "Upgraded from single-run candidate to repeated-seed class-behavior audit case.",
            "retrospective_upgrade": "5-seed validation, full pairwise audit, calibration audit, context-use caveat, and experiment card.",
            "prospective_requirement": "Future agent interventions must define expected harms before the first run.",
            "evidence_files": "outputs/experiment_cards/agent_aux_a20f5b7.md; table2; table7; table14; table15",
            "allowed_current_use": "no-class recovery with accuracy/calibration trade-off",
        },
        {
            "result_block": "Repeated-seed controls",
            "original_status": "retrospective_validation_audit",
            "numeric_results_changed": "no",
            "new_protocol_effect": "Meets the volatility gate for current manuscript use.",
            "retrospective_upgrade": "Used as the evidence base for claim-safety decisions.",
            "prospective_requirement": "Keep at least five validation seeds for any future candidate result.",
            "evidence_files": "results_repeated_controls.tsv; table2_repeated_seed_comparison.tsv",
            "allowed_current_use": "seed-variance and control comparison",
        },
        {
            "result_block": "Full pairwise prediction audit",
            "original_status": "retrospective_prediction_audit",
            "numeric_results_changed": "no",
            "new_protocol_effect": "Meets the pairwise control gate and prevents broad agent-superiority claims.",
            "retrospective_upgrade": "Agent compared against random primary, random macro-F1 best, manual controls, TF-IDF, frozen BiomedBERT, and majority.",
            "prospective_requirement": "All future claimed improvements need full pairwise comparison against strongest relevant controls.",
            "evidence_files": "outputs/prediction_level_audit_full/; table7_full_pairwise_validation_audit.tsv",
            "allowed_current_use": "class-wise trade-off and uncertainty evidence",
        },
        {
            "result_block": "Proxy-metric mismatch audit",
            "original_status": "retrospective_metric_audit",
            "numeric_results_changed": "no",
            "new_protocol_effect": "Supports the proxy-metric gate; lower BPB cannot be treated as sufficient downstream evidence.",
            "retrospective_upgrade": "BPB/downstream rank inversion formalized in manuscript narrative.",
            "prospective_requirement": "Future BPB-selected candidates must also pass downstream and class-wise checks.",
            "evidence_files": "outputs/innovation_audit/proxy_metric_mismatch/; proxy_metric_mismatch figure",
            "allowed_current_use": "negative finding on proxy-metric selection",
        },
        {
            "result_block": "Context-use sanity check",
            "original_status": "post_review_guardrail",
            "numeric_results_changed": "no",
            "new_protocol_effect": "Adds artifact guardrail and limits claims about abstract-grounded reasoning.",
            "retrospective_upgrade": "Question-only and shuffled-context analyses applied to TF-IDF and frozen BiomedBERT reference baselines.",
            "prospective_requirement": "Future evidence-reasoning claims require partial-input/context checks.",
            "evidence_files": "outputs/context_use_sanity/; table13_context_use_sanity.tsv",
            "allowed_current_use": "artifact and grounding caveat",
        },
        {
            "result_block": "Calibration sanity check",
            "original_status": "post_review_guardrail",
            "numeric_results_changed": "no",
            "new_protocol_effect": "Adds reliability guardrail; separates macro-F1 gains from calibration claims.",
            "retrospective_upgrade": "Brier, ECE, confidence, entropy, and high-confidence wrong-rate computed for key models.",
            "prospective_requirement": "Future reliability or triage claims require calibration diagnostics.",
            "evidence_files": "outputs/calibration_sanity/; table14_calibration_sanity.tsv",
            "allowed_current_use": "macro-F1 versus reliability trade-off",
        },
        {
            "result_block": "Manual error-analysis package",
            "original_status": "illustrative_author_adjudicated",
            "numeric_results_changed": "no",
            "new_protocol_effect": "Limits case analysis to illustrative audit unless a second human reviewer is added.",
            "retrospective_upgrade": "GPT-5.5 Pro confirmation and PubMed full-abstract adjudication completed.",
            "prospective_requirement": "Use 'expert-reviewed' only after independent human reviewer agreement.",
            "evidence_files": "outputs/innovation_audit/manual_error_analysis/; tables 8-12",
            "allowed_current_use": "selected illustrative examples and qualitative taxonomy",
        },
        {
            "result_block": "SciFact stress test",
            "original_status": "external_reference_stress_test",
            "numeric_results_changed": "no",
            "new_protocol_effect": "Clarifies that SciFact supports external reference context, not autoresearch small-LM generalization.",
            "retrospective_upgrade": "Frozen BiomedBERT evaluated with train-inner selection and official dev stress test.",
            "prospective_requirement": "A future autoresearch SciFact claim would require small-LM adaptation and locked external evaluation.",
            "evidence_files": "outputs/biomedbert_scifact_metrics.tsv; table5_scifact_external_validation.tsv",
            "allowed_current_use": "external stress-test reference baseline",
        },
        {
            "result_block": "Hypothesis-first protocol itself",
            "original_status": "new_protocol_layer",
            "numeric_results_changed": "no",
            "new_protocol_effect": "Provides retrospective claim-safety grading for current results and prospective rules for future runs.",
            "retrospective_upgrade": "Claim-safety matrix, guardrail checklist, experiment cards, workflow figure, and AI-use disclosure added.",
            "prospective_requirement": "Future runs should follow this protocol before execution.",
            "evidence_files": "docs/agent_prior_knowledge.md; docs/hypothesis_first_autoresearch_protocol.md; outputs/hypothesis_audit/",
            "allowed_current_use": "methods contribution and transparent limitation",
        },
    ]
    df = pd.DataFrame(rows)
    df.to_csv(OUTDIR / "retrospective_alignment_audit.tsv", sep="\t", index=False)
    df.to_csv(TABLEDIR / "table17_retrospective_alignment_audit.tsv", sep="\t", index=False)

    readme = """# Retrospective Alignment Audit

The hypothesis-first protocol was formalized after the original PubMedQA
autoresearch runs. This table documents how existing results are reclassified
under the new guardrails. It does not change numeric results or pretend the
new protocol was prospective for the original search.
"""
    (OUTDIR / "retrospective_alignment_README.md").write_text(readme, encoding="utf-8")
    print(f"wrote retrospective alignment audit to {OUTDIR}")


if __name__ == "__main__":
    main()
