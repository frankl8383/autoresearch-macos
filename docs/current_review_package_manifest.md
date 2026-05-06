# Current Review Package Manifest

Date: 2026-05-06

Purpose:

```text
Package the current PubMedQA autoresearch project state for external review by
GPT-5.5 Pro or another senior reviewer.
```

Recommended review prompt:

```text
docs/gpt55pro_current_review_prompt.md
```

Most important documents:

```text
docs/manuscript_methods_results_draft.md
docs/innovation_audit_upgrade_plan.md
docs/manual_error_analysis_results.md
docs/manuscript_results_synthesis.md
docs/repeated_seed_control_results.md
docs/scifact_biomedbert_external_validation.md
docs/test_split_freeze_notice.md
docs/gpt55pro_review_implementation_log.md
docs/gpt55pro_confirmation_prompt.md
docs/manual_error_analysis_gpt55pro_review.md
docs/agent_prior_knowledge.md
docs/hypothesis_first_autoresearch_protocol.md
docs/hypothesis_first_upgrade_plan.md
docs/related_work_agent_audit_sources.md
docs/ai_use_disclosure_draft.md
docs/deprecated_locked_replicates_notice.md
docs/ijmi_literature_code_map_20260506.md
docs/ijmi_manuscript_v2_20260506.md
docs/ijmi_manuscript_v3_20260506.md
docs/ijmi_transparency_appendix_20260506.md
docs/ijmi_v2_submission_cleanup_plan_20260506.md
docs/references_vancouver_20260506.md
docs/prospective_hypothesis_first_mini_run_20260506.md
docs/prospective_hypothesis_first_mini_run_results_20260506.md
docs/prospective_mini_run_provenance_20260506.md
```

Most important outputs:

```text
outputs/manuscript_tables/
outputs/innovation_audit/
outputs/innovation_audit/manual_error_analysis/manual_error_analysis_final_draft.tsv
outputs/innovation_audit/manual_error_analysis/manual_error_analysis_gpt55pro_confirmed.tsv
outputs/innovation_audit/manual_error_analysis/manual_error_analysis_final_reviewed.tsv
outputs/innovation_audit/manual_error_analysis/pubmed_full_abstracts.tsv
outputs/manuscript_tables/table8_manual_error_taxonomy_reviewed.tsv
outputs/manuscript_tables/table9_manual_error_main_text_examples.tsv
outputs/manuscript_tables/table10_manual_error_revised_taxonomy.tsv
outputs/manuscript_tables/table11_full_abstract_adjudication.tsv
outputs/manuscript_tables/table12_manual_error_final_use_summary.tsv
outputs/manuscript_tables/table13_context_use_sanity.tsv
outputs/manuscript_tables/table14_calibration_sanity.tsv
outputs/manuscript_tables/table15_claim_safety_matrix.tsv
outputs/manuscript_tables/table16_protocol_guardrail_checklist.tsv
outputs/manuscript_tables/table17_retrospective_alignment_audit.tsv
outputs/manuscript_tables/table18_prospective_mini_run.tsv
outputs/figures/prediction_audit/
outputs/figures/proxy_metric_mismatch/
outputs/figures/context_use_sanity/
outputs/figures/calibration_sanity/
outputs/figures/hypothesis_first_workflow/
outputs/figures/full_pairwise_forest/
outputs/context_use_sanity/
outputs/calibration_sanity/
outputs/hypothesis_audit/
outputs/hypothesis_audit/retrospective_alignment_audit.tsv
outputs/experiment_cards/
outputs/prospective_mini_run/
outputs/prediction_level_audit/
outputs/prediction_level_audit_full/
outputs/reference_baseline_audit/
outputs/run_registry.tsv
```

Core result files:

```text
results_biomed.tsv
results_repeated_controls.tsv
results_locked_replicates.tsv
```

Core scripts:

```text
prepare_biomed.py
eval_pubmedqa.py
train_biomed.py
prepare_scifact.py
baselines/tfidf_pubmedqa.py
baselines/tfidf_scifact.py
baselines/frozen_biomedbert.py
analysis/
analysis/summarize_prospective_mini_run.py
configs/prospective_hypothesis_first/
```

Current framing:

```text
This should be reviewed as a biomedical informatics audit/reproducibility study
of low-resource autonomous ML experimentation, with hypothesis-first
experiment cards and claim-safety guardrails. It should not be reviewed as a
state-of-the-art PubMedQA performance paper.
```
