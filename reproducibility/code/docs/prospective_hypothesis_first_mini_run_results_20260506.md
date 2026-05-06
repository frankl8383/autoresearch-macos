# Prospective Hypothesis-First Mini-Run Results

Date: 2026-05-06

Status: validation-only prospective protocol demonstration. PubMedQA test was
not used.

## Pre-Run Artifacts

These artifacts were written before execution:

- `docs/prospective_hypothesis_first_mini_run_20260506.md`
- `outputs/experiment_cards/prospective_aux_weight_0p02_20260506.md`
- `outputs/experiment_cards/prospective_aux_weight_0p10_20260506.md`
- `configs/prospective_hypothesis_first/aux_weight_0p02_20260506.json`
- `configs/prospective_hypothesis_first/aux_weight_0p10_20260506.json`

## Execution

Command:

```bash
uv run python run_config_replicates.py \
  --phase prospective_aux_weight_20260506 \
  --split val \
  --seeds 42,43,44,45,46 \
  --configs \
    configs/prospective_hypothesis_first/aux_weight_0p02_20260506.json \
    configs/prospective_hypothesis_first/aux_weight_0p10_20260506.json \
  --allow-dirty
```

All 10 validation-only runs completed with status `ok`.

## Summary

| config | `lm_val_bpb` mean | accuracy mean | macro-F1 mean | Brier mean | F1-no mean | predicted no fraction |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `prospective_aux_weight_0p02_20260506` | 2.0018 | 0.4613 | 0.3202 | 0.6437 | 0.3913 | 0.3893 |
| `prospective_aux_weight_0p10_20260506` | 2.2813 | 0.4640 | 0.3154 | 0.6671 | 0.2948 | 0.3307 |

Reference context from earlier repeated validation audit:

| config | `lm_val_bpb` mean | accuracy mean | macro-F1 mean | Brier mean |
| --- | ---: | ---: | ---: | ---: |
| `random_primary_best_7147e14` | 2.1403 | 0.5547 | 0.2573 | 0.5651 |
| `agent_aux_a20f5b7` | 2.3770 | 0.4960 | 0.3291 | 0.6532 |
| `random_macro_f1_best_8a1209b` | 2.5318 | 0.5253 | 0.3112 | 0.6227 |
| `manual_baseline_f1664dd` | 2.3824 | 0.5053 | 0.3105 | 0.6356 |

## Interpretation

The prospective mini-run passed the protocol-feasibility gate: both
pre-specified configurations completed five validation seeds, wrote prediction
artifacts, and did not use PubMedQA test. It also demonstrated the expected
trade-off pattern. Auxiliary weight 0.02 had lower BPB and higher no-class F1
than the earlier random primary control, but accuracy and Brier remained worse
than random primary. Auxiliary weight 0.10 did not improve on the 0.02 setting
and showed higher Brier.

The mini-run should be reported as a prospective demonstration of the
hypothesis-first protocol, not as a new agent-performance claim. It supports
the paper's main audit story: pre-specified class-balanced auxiliary
interventions can shift class behavior, but macro-F1, BPB, accuracy, and
calibration diagnostics do not move together.

## Allowed Manuscript Wording

The prospective mini-run showed that the hypothesis-first protocol could be
used before execution to define expected benefits, expected harms, and
validation-only gates. The ablation reproduced the class-behavior trade-off
pattern without producing a globally better model.

## Forbidden Manuscript Wording

- The prospective mini-run validates the agent strategy.
- The prospective mini-run confirms the result on PubMedQA test.
- Auxiliary weight 0.02 or 0.10 is the best low-resource biomedical model.
- The mini-run proves biomedical evidence reasoning.
