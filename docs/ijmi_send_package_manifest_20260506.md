# IJMI Send Package Manifest

Date: 2026-05-06

Package purpose: send the current IJMI-facing project state to GPT-5.5 Pro,
a human reviewer, or a journal-preparation collaborator for review.

## Start Here

1. `docs/ijmi_manuscript_v2_20260506.md`
   - Current IJMI v2 candidate after post-review title/abstract downgrading,
     mini-run provenance wording, exact AI-use disclosure, rebuilt run
     registry, and full-control figure planning.

2. `docs/ijmi_manuscript_v3_20260506.md`
   - Current submission-oriented IJMI v3 manuscript draft with structured
     summary, IMRAD body, main figure/table plan, declarations, and references.

3. `docs/ijmi_literature_code_map_20260506.md`
   - Literature, reporting-guideline, and GitHub/codebase map used to shape
     the IJMI framing.

4. `docs/gpt55pro_ijmi_v2_review_prompt_20260506.md`
   - Suggested prompt for GPT-5.5 Pro to review the v2 candidate package.

5. `docs/gpt55pro_ijmi_review_prompt_20260506.md`
   - Suggested prompt for GPT-5.5 Pro to review the current package under IJMI,
     single-author, 0-APC/subscription-route, and AI-use-disclosure constraints.

## Core Review Documents

- `docs/manuscript_methods_results_draft.md`
- `docs/manuscript_results_synthesis.md`
- `docs/gpt55pro_review_implementation_log.md`
- `docs/current_review_package_manifest.md`
- `docs/test_split_freeze_notice.md`
- `docs/deprecated_locked_replicates_notice.md`
- `docs/ai_use_disclosure_draft.md`
- `docs/hypothesis_first_autoresearch_protocol.md`
- `docs/agent_prior_knowledge.md`
- `docs/related_work_agent_audit_sources.md`
- `docs/prospective_hypothesis_first_mini_run_20260506.md`
- `docs/prospective_hypothesis_first_mini_run_results_20260506.md`
- `docs/prospective_mini_run_provenance_20260506.md`
- `docs/ijmi_transparency_appendix_20260506.md`
- `docs/ijmi_manuscript_v3_20260506.md`
- `docs/ijmi_v2_submission_cleanup_plan_20260506.md`
- `docs/references_vancouver_20260506.md`

## Main Outputs

- `outputs/manuscript_tables/`
- `outputs/figures/`
- `outputs/figures/full_pairwise_forest/`
- `outputs/hypothesis_audit/`
- `outputs/experiment_cards/`
- `outputs/prospective_mini_run/`
- `outputs/innovation_audit/manual_error_analysis/`
- `outputs/innovation_audit/proxy_metric_mismatch/`
- `outputs/prediction_level_audit_full/`
- `outputs/reference_baseline_audit/`
- `outputs/tfidf_scifact_metrics.tsv`
- `outputs/tfidf_scifact_predictions.tsv`
- `outputs/calibration_sanity/`
- `outputs/context_use_sanity/`
- `outputs/run_registry.tsv`

## Reproducibility Code

- `prepare_biomed.py`
- `eval_pubmedqa.py`
- `train_biomed.py`
- `prepare_scifact.py`
- `run_config_replicates.py`
- `run_locked_replicates.py`
- `configs/repeated_seed_controls/`
- `configs/prospective_hypothesis_first/`
- `analysis/`
- `baselines/`

## Exclusions

The package intentionally excludes heavy or redundant artifacts such as model
caches, local virtual environments, raw downloaded caches, and large frozen
encoder embedding `.npz` files. Metrics, prediction TSVs, manuscript tables,
figures, configuration JSON files, and analysis scripts are included.

## Current Claim Boundary

The manuscript should be reviewed as a medical informatics
claim-safety/reproducibility audit of low-resource autonomous biomedical NLP
experimentation. It should not be reviewed as a PubMedQA model-performance
paper, a clinical decision-support system, or a claim that the agent generally
outperformed random/manual search.
