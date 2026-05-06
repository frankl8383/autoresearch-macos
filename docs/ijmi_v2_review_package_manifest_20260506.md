# IJMI v2 Review Package Manifest

Date: 2026-05-06

Package file:

```text
/Users/doctorliu/Downloads/autoresearch_ijmi_v2_review_package_20260506.zip
```

Purpose:

```text
Package the IJMI-facing v2 candidate state for GPT-5.5 Pro review, with the
prospective hypothesis-first mini-run and post-review submission cleanup
included.
```

## Start Here

```text
docs/gpt55pro_ijmi_v2_review_prompt_20260506.md
docs/ijmi_manuscript_v2_20260506.md
docs/gpt55pro_review_implementation_log.md
docs/prospective_hypothesis_first_mini_run_20260506.md
docs/prospective_hypothesis_first_mini_run_results_20260506.md
docs/prospective_mini_run_provenance_20260506.md
docs/ijmi_transparency_appendix_20260506.md
docs/ijmi_v2_submission_cleanup_plan_20260506.md
outputs/manuscript_tables/table18_prospective_mini_run.tsv
outputs/run_registry.tsv
```

Note: `docs/ijmi_manuscript_v2_20260506.md` is the current v2 candidate draft
for review. Earlier v0/v1 drafts are intentionally excluded from the curated
cleanup package to avoid mixing superseded wording into the review.

## Core Manuscript and Review Documents

```text
docs/ijmi_manuscript_v2_20260506.md
docs/ijmi_manuscript_v3_20260506.md
docs/ijmi_literature_code_map_20260506.md
docs/gpt55pro_ijmi_v2_review_prompt_20260506.md
docs/gpt55pro_ijmi_review_prompt_20260506.md
docs/gpt55pro_review_implementation_log.md
docs/ijmi_send_package_manifest_20260506.md
docs/current_review_package_manifest.md
docs/ai_use_disclosure_draft.md
docs/ijmi_transparency_appendix_20260506.md
docs/ijmi_v2_submission_cleanup_plan_20260506.md
docs/references_vancouver_20260506.md
```

## Protocol, Guardrail, and Claim-Safety Documents

```text
docs/hypothesis_first_autoresearch_protocol.md
docs/agent_prior_knowledge.md
docs/prospective_hypothesis_first_mini_run_20260506.md
docs/prospective_hypothesis_first_mini_run_results_20260506.md
docs/prospective_mini_run_provenance_20260506.md
docs/test_split_freeze_notice.md
docs/deprecated_locked_replicates_notice.md
outputs/hypothesis_audit/
outputs/experiment_cards/
outputs/manuscript_tables/table15_claim_safety_matrix.tsv
outputs/manuscript_tables/table16_protocol_guardrail_checklist.tsv
outputs/manuscript_tables/table17_retrospective_alignment_audit.tsv
outputs/manuscript_tables/table18_prospective_mini_run.tsv
```

## Main Result Tables and Figures

```text
outputs/manuscript_tables/
outputs/figures/hypothesis_first_workflow/
outputs/figures/proxy_metric_mismatch/
outputs/figures/prediction_audit/
outputs/figures/full_pairwise_forest/
outputs/figures/context_use_sanity/
outputs/figures/calibration_sanity/
outputs/prediction_level_audit_full/
outputs/reference_baseline_audit/
outputs/context_use_sanity/
outputs/calibration_sanity/
outputs/prospective_mini_run/
```

## Manual Case Review and External Stress Test

```text
docs/manual_error_analysis_gpt55pro_review.md
docs/manual_error_analysis_results.md
docs/scifact_biomedbert_external_validation.md
outputs/innovation_audit/manual_error_analysis/
outputs/manuscript_tables/table9_manual_error_main_text_examples.tsv
outputs/manuscript_tables/table10_manual_error_revised_taxonomy.tsv
outputs/manuscript_tables/table11_full_abstract_adjudication.tsv
outputs/manuscript_tables/table12_manual_error_final_use_summary.tsv
outputs/manuscript_tables/table5_scifact_external_validation.tsv
outputs/tfidf_scifact_metrics.tsv
outputs/tfidf_scifact_predictions.tsv
outputs/biomedbert_scifact_metrics.tsv
outputs/biomedbert_scifact_predictions.tsv
```

## Reproducibility Code and Configs

```text
prepare_biomed.py
eval_pubmedqa.py
train_biomed.py
prepare_scifact.py
run_config_replicates.py
run_locked_replicates.py
configs/repeated_seed_controls/
configs/prospective_hypothesis_first/
analysis/
baselines/
results_biomed.tsv
results_repeated_controls.tsv
results_locked_replicates.tsv
outputs/run_registry.tsv
```

## Review Framing

Review this as:

```text
a medical informatics claim-safety and reproducibility audit of low-resource
autonomous biomedical NLP experimentation for evidence-question-answering
claims.
```

Do not review it as:

```text
a PubMedQA model-performance paper, clinical decision-support paper, or claim
that an agent generally outperformed random/manual search.
```

## Key New v2 Addition

The package now includes a true validation-only prospective mini-run:

```text
aux_weight_0p02_20260506: 5 validation seeds
aux_weight_0p10_20260506: 5 validation seeds
PubMedQA test not used
all 10 runs completed
```

The intended interpretation is protocol feasibility and class-behavior
trade-off replication, not model superiority.

## Latest Submission Cleanup

The package now also includes the latest IJMI v2 cleanup:

```text
docs/ijmi_v2_submission_cleanup_plan_20260506.md
outputs/run_registry.tsv rebuilt to 85 data rows
10 prospective mini-run rows indexed with opened_test=false
AI-use disclosure names GPT-5.5 Pro by OpenAI and OpenAI Codex explicitly
pre-specified/local provenance wording replaces external-registration claims
```
