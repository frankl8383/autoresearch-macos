# Repeated-Seed Control Protocol

Date: 2026-05-03

## Purpose

This protocol compares selected manual, random-search, and agent-discovered
configurations under the same seed-aware training and validation machinery.

The goal is not to select a new model from PubMedQA test results. The PubMedQA
test split is frozen; repeated-control work is performed on the locked
validation split unless explicitly marked as an audit-only final evaluation.

## Validation Principle

Following the local biomedical model-validation skill, all model-selection
signals remain separated from final test reporting:

- fixed train/validation/test split;
- no test-guided hyperparameter updates;
- repeated seeds for unstable small-data estimates;
- same training code and evaluator for all configurations;
- prediction files saved for later per-class and bootstrap audits.

## Pre-Registered Configurations

Configuration JSON files live in:

```text
configs/repeated_seed_controls/
```

The first validation batch includes:

| config | group | source | reason |
| --- | --- | --- | --- |
| `manual_baseline_f1664dd` | manual | `f1664dd` | original PubMedQA harness baseline |
| `manual_warmup10_da0044c` | manual | `da0044c` | manual best validation BPB |
| `random_accuracy_best_7e73835` | random | `7e73835` | best validation accuracy from random search |
| `random_primary_best_7147e14` | random | `7147e14` | best validation BPB from phase2 random search |
| `random_macro_f1_best_8a1209b` | random | `8a1209b` | best validation macro-F1 from random search |
| `random_brier_best_8dc23be` | random | `8dc23be` | best validation Brier score from random search |
| `agent_aux_a20f5b7` | agent | `a20f5b7` | agent-discovered delayed class-balanced answer-label auxiliary objective |

## Command

```bash
uv run python run_config_replicates.py \
  --phase repeated_val \
  --split val \
  --seeds 42,43,44,45,46 \
  --configs configs/repeated_seed_controls/*.json
```

## Outputs

The runner writes:

```text
results_repeated_controls.tsv
outputs/predictions/pubmedqa_repeated_val_val_<config>_seed<seed>.tsv
run_biomed_repeated_val_val_<config>_seed<seed>.log
```

Logs are ignored by git, but the result table and prediction TSV files are
intended to be committed after review.
