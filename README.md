# PubMedQA Autoresearch Claim-Safety Audit

This release accompanies the IJMI-style manuscript draft:

**A Claim-Safety and Reproducibility Audit of Low-Resource Autonomous Biomedical NLP: A PubMedQA Case Study**

This is a non-clinical medical informatics methods audit. It does not propose a
clinical decision-support system, does not claim PubMedQA state-of-the-art
performance, and does not claim that an agent outperformed random or manual
search.

## Quick Start for Reviewers

1. Read the manuscript draft: `manuscript/manuscript_v3.md`.
2. Inspect the transparency appendix: `manuscript/transparency_appendix.md`.
3. Review the main figures: `figures/main/`.
4. Review compact main tables: `tables/main/`.
5. Check run provenance: `results/run_registry.tsv`.
6. Re-run or inspect code from `reproducibility/code/`.

## Repository Layout

| Path | Purpose |
| --- | --- |
| `manuscript/` | Manuscript draft, IJMI transparency appendix, data/code availability text, and references. |
| `figures/main/` | Five manuscript-facing figures, renamed in manuscript order. |
| `figures/source_data/` | Source data for selected main figures. |
| `tables/main/` | Compact main-text tables. |
| `tables/supplement/` | Full supplementary table set. |
| `results/` | Run registry and selected key metric tables. |
| `protocols/` | Test-freeze notice, hypothesis-first protocol, provenance, and AI-use disclosure draft. |
| `review_history/` | AI-assisted audit prompts, GPT-5.5 Pro review prompts/results, and implementation log. |
| `reproducibility/code/` | Self-contained code-and-artifact snapshot with the original execution-oriented layout. |

## Design Rationale

The root directory is intentionally small. This follows common paper-code
repository practice: give readers a short README, clear manuscript artifacts,
main figures/tables, a manifest, license/citation metadata, and a reproducible
code snapshot. The layout was informed by public paper-code repositories and
documentation patterns from PubMedQA, SciFact, MLE-bench/MLAgentBench-style
experiment packages, and GitHub's README/citation guidance.

## Reproduction Notes

The execution entry point remains inside `reproducibility/code/` because several
scripts use paths relative to their repository root.

```bash
cd reproducibility/code
uv run python run_config_replicates.py \
  --phase repeated_val \
  --split val \
  --seeds 42,43,44,45,46 \
  --configs configs/repeated_seed_controls/*.json
```

The studied hardware setting is Apple Silicon / MPS under a fixed low-resource
training budget. Independent reproduction on other hardware remains a
limitation.

## Test Split Status

The PubMedQA test split was opened during an early audit stage. It is treated
only as post-freeze audit evidence and not as a blind held-out confirmation.
New method-selection decisions should use validation or external reference data
only.

## Data and Code Availability Boundary

This release includes processed split metadata, prediction files, metric tables,
paired bootstrap summaries, figure source data, configuration files, experiment
cards, test-freeze documentation, and AI-use/protocol audit documents. It
excludes virtual environments, local model-weight caches, duplicated raw public
dataset caches, and local macOS metadata.

PubMedQA and SciFact remain public third-party datasets and should be cited from
their original sources.

