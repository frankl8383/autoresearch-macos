# PubMedQA Autoresearch Claim-Safety Audit

This repository release accompanies the IJMI-style manuscript draft:

**A Claim-Safety and Reproducibility Audit of Low-Resource Autonomous Biomedical NLP: A PubMedQA Case Study**

The project is a non-clinical medical informatics methods audit. It does not propose a clinical decision-support system, does not claim PubMedQA state-of-the-art performance, and does not claim that an agent outperformed random/manual search. The release supports inspection of a fixed-budget Apple Silicon PubMedQA autoresearch harness, repeated-seed controls, prediction-level audits, proxy-metric mismatch analyses, context-use checks, calibration diagnostics, and a validation-only pre-specified mini-run.

## Manuscript-facing entry points

- Manuscript draft: `docs/ijmi_manuscript_v3_20260506.md`
- IJMI transparency appendix: `docs/ijmi_transparency_appendix_20260506.md`
- Data/code availability package: `docs/ijmi_data_code_availability_package_20260506.md`
- Literature/code map: `docs/ijmi_literature_code_map_20260506.md`
- Run registry: `outputs/run_registry.tsv`
- Main compact tables: `outputs/ijmi_submission_tables/`
- Full supplement tables: `outputs/manuscript_tables/`
- Main figures: `outputs/figures/`
- Per-run prediction files: `outputs/predictions/`
- Repeated-seed configs: `configs/repeated_seed_controls/`
- Prospective mini-run configs: `configs/prospective_hypothesis_first/`

## Test split status

The PubMedQA test split was opened during an early audit stage. It is treated only as post-freeze audit evidence and not as a blind held-out confirmation. New method-selection decisions should use validation or external reference data only.

## Data and code availability boundary

This release includes processed split metadata, prediction files, metric tables, paired bootstrap summaries, figure source data, configuration files, experiment cards, test-freeze documentation, and AI-use/protocol audit documents. It excludes virtual environments, local model-weight caches, duplicated raw public dataset caches, and local macOS metadata.

PubMedQA and SciFact remain public third-party datasets and should be cited from their original sources.

## Reproduction notes

The main local reproduction entry point is `run_config_replicates.py` with explicit JSON configuration files. The older `run_locked_replicates.py` is retained for historical provenance but is deprecated for new manuscript evidence.

The studied hardware setting is Apple Silicon / MPS under a fixed low-resource training budget. Independent reproduction on other hardware remains a limitation.
