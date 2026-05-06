# Repeated-Seed Control Results

Date: 2026-05-03

## Run

All pre-registered validation repeats completed without crashes.

Command:

```bash
uv run python run_config_replicates.py \
  --phase repeated_val \
  --split val \
  --seeds 42,43,44,45,46 \
  --configs configs/repeated_seed_controls/manual_baseline_f1664dd.json \
            configs/repeated_seed_controls/manual_warmup10_da0044c.json \
            configs/repeated_seed_controls/random_primary_best_7147e14.json \
            configs/repeated_seed_controls/random_accuracy_best_7e73835.json \
            configs/repeated_seed_controls/random_macro_f1_best_8a1209b.json \
            configs/repeated_seed_controls/random_brier_best_8dc23be.json \
            configs/repeated_seed_controls/agent_aux_a20f5b7.json
```

Training/evaluation code commit:

```text
84d5239
```

Outputs:

```text
results_repeated_controls.tsv
outputs/repeated_controls_summary.tsv
outputs/repeated_controls_correlations.tsv
outputs/predictions/pubmedqa_repeated_val_val_<config>_seed<seed>.tsv
```

## Summary

Mean +/- SD over five seeds.

| config | group | lm_val_bpb | accuracy | macro-F1 | Brier |
| --- | --- | ---: | ---: | ---: | ---: |
| `agent_aux_a20f5b7` | agent | 2.376961 +/- 0.231823 | 0.496000 +/- 0.050684 | 0.329060 +/- 0.042150 | 0.653167 +/- 0.033853 |
| `manual_baseline_f1664dd` | manual | 2.382384 +/- 0.040953 | 0.505333 +/- 0.029212 | 0.310461 +/- 0.027785 | 0.635583 +/- 0.022344 |
| `manual_warmup10_da0044c` | manual | 2.352199 +/- 0.088756 | 0.513333 +/- 0.031270 | 0.309832 +/- 0.035935 | 0.640919 +/- 0.033936 |
| `random_accuracy_best_7e73835` | random | 2.281023 +/- 0.087842 | 0.546667 +/- 0.006667 | 0.248216 +/- 0.015562 | 0.572232 +/- 0.007532 |
| `random_brier_best_8dc23be` | random | 2.319124 +/- 0.100475 | 0.554667 +/- 0.011926 | 0.285328 +/- 0.020363 | 0.568450 +/- 0.003619 |
| `random_macro_f1_best_8a1209b` | random | 2.531849 +/- 0.095507 | 0.525333 +/- 0.037830 | 0.311206 +/- 0.029949 | 0.622730 +/- 0.029157 |
| `random_primary_best_7147e14` | random | 2.140252 +/- 0.223685 | 0.554666 +/- 0.011926 | 0.257257 +/- 0.022469 | 0.565098 +/- 0.005777 |

## Main Interpretation

The agent auxiliary objective has the highest repeated-seed validation macro-F1
among the pre-registered configurations, but it does not have the best
accuracy, Brier score, or language-model validation BPB.

This supports a metric-specific claim:

```text
The agent-discovered delayed class-balanced auxiliary objective appears to
change downstream class behavior and improve macro-F1 on average, but it is not
a globally better training strategy and does not optimize calibration or
language-model validation loss.
```

It does not support a broad claim that the agent outperforms random search.

## Single-Run Winner Stability

Several single-run high points weakened under repeated seeds:

- `random_macro_f1_best_8a1209b` had original single-run macro-F1 `0.426346`,
  but repeated validation macro-F1 `0.311206 +/- 0.029949`.
- `random_accuracy_best_7e73835` had original single-run accuracy `0.586667`,
  but repeated validation accuracy `0.546667 +/- 0.006667`.
- `agent_aux_a20f5b7` had original single-run macro-F1 `0.402165`, but
  repeated validation macro-F1 `0.329060 +/- 0.042150`.

The repeated-control experiment therefore strengthens the revised paper framing:

```text
Single-run autonomous biomedical ML results are unstable and require repeated
seeds, random controls, and prediction-level audits before making claims.
```

## Proxy-Metric Correlations

Across the 35 repeated validation runs:

| x | y | Pearson | Spearman |
| --- | --- | ---: | ---: |
| `lm_val_bpb` | `pubmedqa_acc` | -0.420945 | -0.463276 |
| `lm_val_bpb` | `pubmedqa_macro_f1` | 0.402431 | 0.389236 |
| `lm_val_bpb` | `pubmedqa_brier` | 0.517569 | 0.558824 |

Lower `lm_val_bpb` tends to align with better accuracy and Brier score, but not
with macro-F1. In this repeated-control set, better BPB is associated with worse
macro-F1 directionally, because low-BPB configurations often collapse toward
majority-style yes prediction.

## Next Required Analysis

The next step is prediction-level aggregation:

- per-class F1 by configuration and seed;
- mean confusion matrices;
- predicted-label distributions;
- bootstrap confidence intervals;
- paired bootstrap differences for agent auxiliary vs random primary and
  majority baseline.
