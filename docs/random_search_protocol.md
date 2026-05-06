# Random Search Protocol for PubMedQA Autoresearch

Date: 2026-05-03

## Purpose

This file pre-registers the random-search control group. The goal is to avoid
comparing the agent only against weak or hindsight-tuned baselines.

## External Design References

- PubMedQA: biomedical research question answering with yes/no/maybe labels.
- BioBERT, SciBERT, PubMedBERT: domain-specific pretraining can matter, but this
  project is a low-resource method study, not a SOTA biomedical model.
- BioGPT: an autoregressive biomedical LM can be evaluated on PubMedQA, which
  supports our causal-LM label-scoring setup.
- EleutherAI lm-evaluation-harness: conditional log-likelihood and
  multiple-choice-style evaluation motivate the locked `eval_pubmedqa.py`.
- MLAgentBench and MLE-bench: fixed resources, repeated runs, full logging, and
  transparent failed-run accounting are essential for agent comparisons.
- Local `bio-machine-learning-model-validation` skill: tuning and evaluation
  must stay separated; the final test split must not guide model selection.

## Locked Rules

Random search may edit only constants in `train_biomed.py`.

It must not edit:

- `prepare_biomed.py`
- `eval_pubmedqa.py`
- PubMedQA splits
- tokenizer files
- processed data
- test labels

Primary selection metric:

- lower validation `val_bpb`

Secondary metrics:

- PubMedQA validation macro-F1
- PubMedQA validation accuracy
- PubMedQA Brier score
- simplicity and crash avoidance

## Current Best Before Random Search

Current best commit:

- `da0044c`: `WARMUP_RATIO = 0.10`

Current best metrics:

```text
val_bpb:           2.305425
pubmedqa_acc:      0.500000
pubmedqa_macro_f1: 0.296806
pubmedqa_brier:    0.671487
```

## Search Space

The space is intentionally conservative. Manual runs showed that:

- Lower embedding LR improved macro-F1 but worsened BPB.
- Depth 3 improved macro-F1 but strongly worsened BPB and Brier.
- Lower matrix LR worsened all metrics.
- Warmup 0.05 and 0.10 improved BPB; 0.10 is current best.

Random search therefore explores around the warmup direction while keeping the
model close to the current stable configuration.

```python
SEARCH_SPACE = {
    "WARMUP_RATIO": [0.05, 0.10, 0.15, 0.20],
    "WARMDOWN_RATIO": [0.35, 0.50, 0.65],
    "FINAL_LR_FRAC": [0.0, 0.02, 0.05, 0.10],
    "EMBEDDING_LR": [0.45, 0.60, 0.75],
    "UNEMBEDDING_LR": [0.003, 0.004, 0.006],
    "MATRIX_LR": [0.03, 0.04, 0.05],
    "WEIGHT_DECAY": [0.1, 0.2, 0.3],
    "TOTAL_BATCH_SIZE": ["2**15", "2**16"],
    "DEPTH": [4, 5],
}
```

Do not include `DEPTH = 3` in the first random-search batch because it already
showed poor BPB and calibration. It can be revisited later if optimizing
macro-F1 instead of BPB.

## Batch Size Constraint

`TOTAL_BATCH_SIZE` must be divisible by:

```text
DEVICE_BATCH_SIZE * MAX_SEQ_LEN
```

With `DEVICE_BATCH_SIZE = 16` and `MAX_SEQ_LEN = 1024`, both `2**15` and
`2**16` are valid.

## Run Count

Minimum pilot:

- 5 random configurations

Paper-quality control:

- 20-30 random configurations

The first pilot batch is enough to verify the machinery and decide whether the
space needs widening.

## Phase 2 Centered Search

The pilot found a new best configuration:

```text
7e73835  val_bpb=1.979251  acc=0.586667  macro-F1=0.310853  brier=0.569937
```

The second random-search phase is therefore centered around the 5-layer model
rather than the original 4-layer baseline. This follows the same philosophy as
machine-learning agent benchmarks such as MLAgentBench and MLE-bench: compare
agent decisions against a transparent, fixed-budget, non-hindsight control
group.

Phase 2 search space:

```python
SEARCH_SPACE = {
    "ASPECT_RATIO": [64, 80],
    "WARMUP_RATIO": [0.08, 0.10, 0.12, 0.15],
    "WARMDOWN_RATIO": [0.45, 0.50, 0.55, 0.60],
    "FINAL_LR_FRAC": [0.0, 0.02, 0.05],
    "EMBEDDING_LR": [0.65, 0.75, 0.85],
    "UNEMBEDDING_LR": [0.002, 0.003, 0.004],
    "MATRIX_LR": [0.045, 0.05, 0.055],
    "WEIGHT_DECAY": [0.05, 0.1, 0.15],
    "TOTAL_BATCH_SIZE": ["2**16"],
    "DEPTH": [5, 6],
}
```

Rationale:

- Keep `TOTAL_BATCH_SIZE = 2**16` because the pilot small-batch runs repeatedly
  worsened BPB.
- Prioritize `DEPTH = 5` and test `DEPTH = 6` as a local capacity extension.
- Search around the successful warmup/warmdown region instead of reopening the
  much weaker early search space.
- Log macro-F1 tradeoffs even when the primary BPB metric rejects the run,
  because proxy-metric disagreement is one of the manuscript questions.

## Logging

Each random-search run appends one row to `results_biomed.tsv`.

Descriptions should start with:

```text
random search:
```

and include all edited constants.

## Keep/Discard

Keep a random configuration if:

1. `val_bpb` improves over the current best, or
2. `val_bpb` is within 0.01 of current best and PubMedQA macro-F1 improves
   substantially, or
3. it reveals a clinically/methodologically interesting tradeoff worth carrying
   into an ablation.

Otherwise record and revert.
