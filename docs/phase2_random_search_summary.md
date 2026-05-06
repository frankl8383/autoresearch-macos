# Phase 2 Random Search Summary

Date: 2026-05-03

## Purpose

Phase 2 ran a centered random-search control around the best 5-layer pilot
model. The goal was to create a stronger non-agent baseline before judging
agent-discovered changes.

This phase followed the project's locked PubMedQA validation setup:

- fixed train/validation/test split
- fixed tokenizer and validation BPB evaluator
- fixed PubMedQA yes/no/maybe label-scoring evaluator
- fixed 5-minute training budget per run
- full git logging of kept and reverted configurations

## Main Result

The best Phase 2 configuration was:

```text
commit:            7147e14
val_bpb:           1.802148
pubmedqa_acc:      0.560000
pubmedqa_macro_f1: 0.251326
pubmedqa_brier:    0.566909
params_M:          16.7
tokens_M:          7.2
```

Configuration:

```python
ASPECT_RATIO = 64
TOTAL_BATCH_SIZE = 2**16
EMBEDDING_LR = 0.65
UNEMBEDDING_LR = 0.002
MATRIX_LR = 0.045
WEIGHT_DECAY = 0.15
WARMUP_RATIO = 0.12
WARMDOWN_RATIO = 0.45
FINAL_LR_FRAC = 0.0
DEPTH = 5
```

This improved the prior random-search pilot best:

```text
7e73835  val_bpb=1.979251  acc=0.586667  macro-F1=0.310853  brier=0.569937
```

and the original biomedical baseline:

```text
f1664dd  val_bpb=2.396699  acc=0.526667  macro-F1=0.319719  brier=0.647955
```

## Useful Negative Findings

Wider models with `ASPECT_RATIO = 80` usually failed to improve BPB despite
higher parameter counts:

```text
26.2M to 29.4M parameters, typically 4.6M-6.1M tokens in budget
```

The best current model stayed at:

```text
16.7M parameters, 7.2M tokens in budget
```

Six-layer models also did not beat the 5-layer best in this fixed-budget
setting. The best six-layer BPB was:

```text
56e7cb2  val_bpb=1.857842
```

## Proxy Metric Disagreement

Phase 2 strengthened the central paper question. Lower `val_bpb` did not always
correspond to better downstream PubMedQA behavior.

Best BPB:

```text
7147e14  val_bpb=1.802148  acc=0.560000  macro-F1=0.251326  brier=0.566909
```

Best Phase 2 Brier / macro-F1:

```text
8dc23be  val_bpb=1.946446  acc=0.566667  macro-F1=0.275480  brier=0.553283
```

Earlier random search still had the best macro-F1:

```text
8a1209b  val_bpb=2.400482  acc=0.553333  macro-F1=0.426346  brier=0.632989
```

This supports treating `val_bpb` as a useful but incomplete proxy for
biomedical evidence QA.

## Phase 2 Correlations

Within the 20 Phase 2 runs:

```text
val_bpb vs PubMedQA accuracy:   Pearson -0.260, Spearman -0.400
val_bpb vs PubMedQA macro-F1:   Pearson -0.186, Spearman -0.400
val_bpb vs PubMedQA Brier:      Pearson  0.323, Spearman  0.254
val_bpb vs tokens_M:            Pearson -0.426, Spearman -0.405
val_bpb vs params_M:            Pearson  0.543, Spearman  0.537
```

Interpretation:

- More parameters were not reliably better under the 5-minute budget.
- More tokens processed tended to help BPB.
- BPB had only weak-to-moderate relationship with PubMedQA classification
  metrics.

## Agent Implications

The first agent experiments should not continue broad architecture search.
They should start from `7147e14` and focus on:

- keeping the 5-layer, 384-dim model
- preserving the stable lower LR / higher weight-decay basin
- improving yes/no/maybe discrimination
- testing whether label-focused or class-balanced auxiliary training improves
  macro-F1 without destroying BPB
