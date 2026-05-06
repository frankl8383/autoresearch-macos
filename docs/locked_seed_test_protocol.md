# Locked Seed Replication and Final Test Protocol

Date: 2026-05-03

## Purpose

This protocol freezes the current agent-discovered training strategy before
running repeated seeds and the final PubMedQA test split.

The selected strategy is the kept agent experiment:

```text
a20f5b7  val_bpb=1.763899  acc=0.540000  macro-F1=0.402165  brier=0.596773
```

## References and Design Rules

- PubMedQA defines the biomedical yes/no/maybe evidence QA endpoint.
- EleutherAI `lm-evaluation-harness` motivates conditional log-likelihood style
  label scoring instead of an unlocked classifier head.
- MLAgentBench and MLE-bench motivate fixed budgets, repeated runs, complete
  logging, and retaining failed/discarded experiments.
- Local `bio-machine-learning-model-validation` guidance motivates separating
  tuning from final evaluation and avoiding test-set feedback.

## Frozen Configuration

Architecture and optimization:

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

Agent-discovered auxiliary objective:

```python
QA_AUX_WEIGHT = 0.05
QA_AUX_BATCH_SIZE = 4
QA_AUX_START_PROGRESS = 0.5
```

## Seed Plan

Use exactly three training seeds:

```text
42, 43, 44
```

Seed controls:

- model initialization
- train-window sampling
- class-balanced auxiliary QA sampling

The PubMedQA split, tokenizer, validation BPB stream, and evaluator remain
locked. BPB is reported as `lm_val_bpb` because it is always computed on the
locked language-model validation token stream, even when PubMedQA label metrics
are computed on the test split.

## Evaluation Plan

1. Run the frozen model for seeds 42, 43, and 44 with `PUBMEDQA_EVAL_SPLIT=val`.
2. Summarize mean and sample standard deviation on validation metrics.
3. Without changing the model protocol, run the same seeds with
   `PUBMEDQA_EVAL_SPLIT=test`.
4. Report final test metrics as confirmatory estimates only.

Do not use test metrics to choose another configuration.

## Results File

Seed replicate results are recorded in:

```text
results_locked_replicates.tsv
```

Columns:

```text
phase	split	seed	commit	lm_val_bpb	pubmedqa_acc	pubmedqa_macro_f1	pubmedqa_brier	memory_gb	params_M	tokens_M	status	log	description
```
