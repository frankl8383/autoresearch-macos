# Prediction-Level Audit Results

Date: 2026-05-04

## Purpose

This audit examines repeated validation predictions directly, focusing on:

- per-class precision, recall, and F1;
- mean confusion matrices;
- predicted-label distribution;
- example-level bootstrap confidence intervals;
- paired bootstrap differences between agent auxiliary, random primary, and
  majority baselines.

The audit uses the already-frozen PubMedQA validation predictions from
`results_repeated_controls.tsv`. It does not use PubMedQA test results or make
new model-selection decisions.

## References Consulted

- PubMedQA task and majority-reference context:
  https://aclanthology.org/D19-1259/
- scikit-learn metrics conventions for precision/recall/F-score and confusion
  matrices:
  https://scikit-learn.org/stable/modules/generated/sklearn.metrics.precision_recall_fscore_support.html
  and
  https://scikit-learn.org/stable/modules/generated/sklearn.metrics.confusion_matrix.html
- SciPy bootstrap confidence interval documentation:
  https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.bootstrap.html
- EleutherAI `lm-evaluation-harness`, as a mature example of saving evaluation
  artifacts and reporting uncertainty:
  https://github.com/EleutherAI/lm-evaluation-harness

## Command

```bash
uv run python analysis/prediction_level_audit.py \
  --results results_repeated_controls.tsv \
  --configs agent_aux_a20f5b7 random_primary_best_7147e14 \
  --comparisons agent_aux_a20f5b7:random_primary_best_7147e14 \
                agent_aux_a20f5b7:majority_val \
                random_primary_best_7147e14:majority_val \
  --outdir outputs/prediction_level_audit \
  --bootstrap-iters 10000
```

Bootstrap design:

- resample the 150 validation PMIDs with replacement;
- apply the same bootstrap sample to all compared models;
- compute each metric for every seed;
- average across the five seeds;
- report 2.5% and 97.5% quantiles from 10,000 paired bootstrap samples.

## Files

```text
analysis/prediction_level_audit.py
outputs/prediction_level_audit/metrics_by_seed.tsv
outputs/prediction_level_audit/per_class_by_seed.tsv
outputs/prediction_level_audit/per_class_summary.tsv
outputs/prediction_level_audit/confusion_by_seed.tsv
outputs/prediction_level_audit/confusion_mean.tsv
outputs/prediction_level_audit/prediction_distribution_summary.tsv
outputs/prediction_level_audit/bootstrap_metric_ci.tsv
outputs/prediction_level_audit/paired_bootstrap_diffs.tsv
outputs/prediction_level_audit/audit_metadata.tsv
```

## Per-Class Summary

Mean +/- SD over five seeds.

| config | class | predicted / 150 | precision | recall | F1 |
| --- | --- | ---: | ---: | ---: | ---: |
| agent auxiliary | yes | 100.2 +/- 17.9 | 0.566 +/- 0.035 | 0.684 +/- 0.131 | 0.616 +/- 0.067 |
| agent auxiliary | no | 45.2 +/- 17.5 | 0.392 +/- 0.068 | 0.341 +/- 0.124 | 0.355 +/- 0.081 |
| agent auxiliary | maybe | 4.6 +/- 3.1 | 0.025 +/- 0.056 | 0.013 +/- 0.028 | 0.017 +/- 0.037 |
| random primary | yes | 146.4 +/- 4.2 | 0.556 +/- 0.006 | 0.981 +/- 0.030 | 0.710 +/- 0.011 |
| random primary | no | 3.6 +/- 4.2 | 0.307 +/- 0.332 | 0.035 +/- 0.040 | 0.062 +/- 0.070 |
| random primary | maybe | 0.0 +/- 0.0 | 0.000 +/- 0.000 | 0.000 +/- 0.000 | 0.000 +/- 0.000 |
| majority | yes | 150.0 +/- 0.0 | 0.553 +/- 0.000 | 1.000 +/- 0.000 | 0.712 +/- 0.000 |
| majority | no | 0.0 +/- 0.0 | 0.000 +/- 0.000 | 0.000 +/- 0.000 | 0.000 +/- 0.000 |
| majority | maybe | 0.0 +/- 0.0 | 0.000 +/- 0.000 | 0.000 +/- 0.000 | 0.000 +/- 0.000 |

## Mean Confusion Patterns

Rows are true labels; entries are mean counts over five seeds.

Agent auxiliary:

| truth \ pred | yes | no | maybe |
| --- | ---: | ---: | ---: |
| yes | 56.8 | 22.6 | 3.6 |
| no | 32.8 | 17.4 | 0.8 |
| maybe | 10.6 | 5.2 | 0.2 |

Random primary:

| truth \ pred | yes | no | maybe |
| --- | ---: | ---: | ---: |
| yes | 81.4 | 1.6 | 0.0 |
| no | 49.2 | 1.8 | 0.0 |
| maybe | 15.8 | 0.2 | 0.0 |

Majority:

| truth \ pred | yes | no | maybe |
| --- | ---: | ---: | ---: |
| yes | 83.0 | 0.0 | 0.0 |
| no | 51.0 | 0.0 | 0.0 |
| maybe | 16.0 | 0.0 | 0.0 |

## Bootstrap Confidence Intervals

Selected point estimates with 95% example-level bootstrap CIs:

| config | metric | point | 95% CI |
| --- | --- | ---: | --- |
| agent auxiliary | macro-F1 | 0.3291 | 0.2936 to 0.3608 |
| random primary | macro-F1 | 0.2573 | 0.2302 to 0.2834 |
| majority | macro-F1 | 0.2375 | 0.2142 to 0.2585 |
| agent auxiliary | F1-no | 0.3548 | 0.2748 to 0.4269 |
| random primary | F1-no | 0.0622 | 0.0211 to 0.1059 |
| agent auxiliary | F1-maybe | 0.0167 | 0.0000 to 0.0500 |

## Paired Bootstrap Differences

`diff` is left minus right.

| comparison | metric | diff | 95% CI | sign p |
| --- | --- | ---: | --- | ---: |
| agent - random primary | macro-F1 | +0.0718 | +0.0313 to +0.1092 | 0.0010 |
| agent - random primary | F1-no | +0.2925 | +0.2044 to +0.3718 | 0.0000 |
| agent - random primary | F1-yes | -0.0938 | -0.1365 to -0.0526 | 0.0000 |
| agent - random primary | accuracy | -0.0587 | -0.1200 to 0.0000 | 0.0534 |
| agent - random primary | Brier | +0.0881 | +0.0477 to +0.1290 | 0.0000 |
| agent - majority | macro-F1 | +0.0916 | +0.0544 to +0.1269 | 0.0000 |
| agent - majority | F1-no | +0.3548 | +0.2764 to +0.4259 | 0.0000 |
| random primary - majority | macro-F1 | +0.0198 | +0.0048 to +0.0360 | 0.0062 |

The sign p column is a paired bootstrap sign statistic, not a formal
confirmatory hypothesis test. Values displayed as `0.0000` mean no sign reversal
was observed in 10,000 bootstrap samples.

For Brier score, lower is better. Therefore, the positive agent-minus-random
Brier difference means the agent auxiliary objective is less well calibrated
than the random primary configuration.

## Interpretation

The agent auxiliary objective improves macro-F1 because it makes the model
predict `no` much more often and recover a meaningful fraction of true `no`
examples. It does not meaningfully solve the rare `maybe` class.

Random primary behaves like a softened majority classifier:

```text
random primary predicted yes for 97.6% of validation examples on average
and never predicted maybe.
```

Agent auxiliary shifts the prediction distribution:

```text
agent auxiliary predicted yes for 66.8%, no for 30.1%, and maybe for 3.1%
of validation examples on average.
```

The manuscript claim should therefore be narrow:

```text
The agent-discovered delayed class-balanced auxiliary objective improved
macro-F1 on validation by increasing no-class behavior, but reduced yes-class
F1, did not improve maybe-class F1, and worsened calibration relative to the
random primary BPB-selected configuration.
```

This is stronger and safer than claiming that the agent found a generally
superior PubMedQA model.
