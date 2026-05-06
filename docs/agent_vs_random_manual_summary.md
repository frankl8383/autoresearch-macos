# Agent vs Random vs Manual Summary

Date: 2026-05-03

Status update, 2026-05-05:

This document summarizes the early single-run search phase and is superseded by
the repeated-seed and full pairwise validation audits. Do not cite the early
single-run wording as a final manuscript claim. The current evidence supports
agent-guided hypothesis generation and no-class behavior change, not a broad
claim that the agent outperformed random or manual search.

## Completed Runs

```text
manual runs: 6
random runs: 24
agent runs: 4
```

The final test split has not been used for model selection. All comparisons here
are on the locked validation split.

## Best By Primary Metric

| group | commit | val_bpb | acc | macro-F1 | Brier | status |
| --- | --- | ---: | ---: | ---: | ---: | --- |
| manual | da0044c | 2.305425 | 0.500000 | 0.296806 | 0.671487 | keep |
| random | 7147e14 | 1.802148 | 0.560000 | 0.251326 | 0.566909 | keep |
| agent | a20f5b7 | 1.763899 | 0.540000 | 0.402165 | 0.596773 | keep |

## Main Agent Finding

The best agent run added a delayed, weak, class-balanced answer-label auxiliary
loss:

```python
QA_AUX_WEIGHT = 0.05
QA_AUX_BATCH_SIZE = 4
QA_AUX_START_PROGRESS = 0.5
```

In the early single-run search trace, this improved the BPB-selected random
best in both primary BPB and downstream macro-F1:

```text
random best:  val_bpb=1.802148  macro-F1=0.251326
agent best:   val_bpb=1.763899  macro-F1=0.402165
```

The tradeoff is calibration:

```text
random best Brier: 0.566909
agent best Brier:  0.596773
```

## Agent Ablation

| run | change | val_bpb | acc | macro-F1 | Brier | decision |
| --- | --- | ---: | ---: | ---: | ---: | --- |
| #001 | auxiliary label loss from start, weight 0.15 | 1.862049 | 0.506667 | 0.335294 | 0.638085 | discard |
| #002 | delayed auxiliary label loss from 50%, weight 0.05 | 1.763899 | 0.540000 | 0.402165 | 0.596773 | keep |
| #003 | delayed auxiliary label loss from 50%, weight 0.03 | 1.912144 | 0.493333 | 0.356331 | 0.637307 | discard |
| #004 | delayed auxiliary label loss from 65%, weight 0.05 | 1.907523 | 0.400000 | 0.291228 | 0.640031 | discard |

Interpretation:

- The answer-label auxiliary signal is useful, but only in a narrow timing and
  weight range.
- Strong auxiliary loss from the start improves macro-F1 but harms BPB and
  calibration.
- Too weak or too late auxiliary loss loses the benefit.
- The agent discovered a targeted training-objective change that random
  hyperparameter search did not include.

## Paper-Relevant Claim

The current repeated-seed evidence supports a more restrained claim:

> In a fixed 5-minute Apple Silicon training budget on PubMedQA, an
> evidence-guided agent experiment found a delayed class-balanced answer-label
> auxiliary objective that shifted validation behavior toward no-class recovery
> relative to the BPB-selected random primary control, but this came with worse
> accuracy/calibration and did not clearly outperform the strongest
> macro-F1-oriented random/manual controls.

This is a validation-set audit result. PubMedQA test results are now treated as
post-freeze audit-only and must not be used for further method selection.
