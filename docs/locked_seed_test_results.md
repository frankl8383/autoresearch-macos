# Locked Seed Replication and Final Test Results

Date: 2026-05-03

## Protocol Status

The agent-discovered protocol was frozen before repeated-seed and final-test
runs. The PubMedQA test split was not used to select the model.

Training seeds:

```text
42, 43, 44
```

The repeated-seed runner controls model initialization, training-window sampling,
and auxiliary QA sampling through `AUTORESEARCH_RUN_SEED`.

## Validation Replication

Validation replicate metrics:

| seed | lm_val_bpb | acc | macro-F1 | Brier | tokens_M |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 42 | 1.839283 | 0.453333 | 0.311519 | 0.627610 | 7.3 |
| 43 | 1.889034 | 0.446667 | 0.312764 | 0.675819 | 7.1 |
| 44 | 1.869463 | 0.466667 | 0.349009 | 0.663708 | 7.0 |

Mean ± sample SD:

```text
lm_val_bpb:        1.865927 ± 0.025063
pubmedqa_acc:      0.455556 ± 0.010184
pubmedqa_macro_f1: 0.324431 ± 0.021295
pubmedqa_brier:    0.655712 ± 0.025079
tokens_M:          7.133333 ± 0.152753
```

Interpretation:

- The single best agent run (`a20f5b7`, macro-F1 `0.402165`) was not fully
  reproduced across seeds.
- Repeated-seed validation suggests substantial seed sensitivity.
- Validation macro-F1 remained above the majority-class macro-F1 baseline
  (`0.237482`) but accuracy fell below the majority-class accuracy baseline.

## Final PubMedQA Test

Test replicate metrics:

| seed | lm_val_bpb | test acc | test macro-F1 | test Brier | tokens_M |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 42 | 1.887089 | 0.420000 | 0.339091 | 0.655005 | 7.5 |
| 43 | 1.937828 | 0.506667 | 0.407705 | 0.625426 | 7.2 |
| 44 | 1.925048 | 0.473333 | 0.338992 | 0.655139 | 6.7 |

Mean ± sample SD:

```text
lm_val_bpb:        1.916655 ± 0.026390
pubmedqa_acc:      0.466667 ± 0.043716
pubmedqa_macro_f1: 0.361929 ± 0.039643
pubmedqa_brier:    0.645190 ± 0.017116
tokens_M:          7.133333 ± 0.404145
```

Test majority baseline:

```text
majority label:     yes
majority accuracy:  0.553333
majority macro-F1:  0.237482
```

Interpretation:

- The frozen agent protocol did not beat the majority baseline in test accuracy.
- It did beat the majority baseline in test macro-F1, suggesting better
  minority-class behavior than a yes-only classifier.
- Calibration remained weak, with Brier around `0.645`.
- Seed variance is large enough that single-run claims would be misleading.
- `lm_val_bpb` in this section is still the locked validation-stream BPB, not a
  PubMedQA test-set BPB.

## Paper-Ready Claim

A cautious, defensible claim is:

> In a locked PubMedQA low-resource setting on Apple Silicon, an evidence-guided
> agent discovered a delayed class-balanced answer-label auxiliary objective.
> Repeated-seed evaluation showed improved balanced label behavior over the
> majority macro-F1 baseline, but accuracy and calibration remained limited and
> seed sensitivity was substantial.

This is stronger as a methods and feasibility result than as a biomedical QA
performance claim.

## Next Required Analyses

- Add per-class F1 and confusion matrices for the three test seeds.
- Compare repeated-seed random best against repeated-seed agent best if time
  permits.
- Add bootstrap confidence intervals for test macro-F1.
- Keep the test split closed for any future architecture or objective changes;
  future changes need a new validation-only cycle or an external dataset.
