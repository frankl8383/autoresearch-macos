# Agent Experiment Protocol

Date: 2026-05-03

## Purpose

This protocol starts the LLM-agent experiment group after the manual and random
controls. Agent experiments are allowed to use the accumulated evidence in
`results_biomed.tsv`, `program_biomed.md`, and the Phase 2 random-search
summary, but must keep the biomedical data and evaluators locked.

Update 2026-05-05:

This historical protocol has been superseded by the hypothesis-first audit
protocol:

```text
docs/agent_prior_knowledge.md
docs/hypothesis_first_autoresearch_protocol.md
outputs/hypothesis_audit/claim_safety_matrix.tsv
```

Future agent runs should treat single-run outcomes as candidate hypotheses and
must use experiment cards plus repeated-seed and claim-safety gates before
making manuscript claims.

## External Design References

- PubMedQA motivates the yes/no/maybe biomedical evidence QA endpoint.
- BioBERT, SciBERT, PubMedBERT, and BioGPT motivate biomedical/scientific
  language modeling as a meaningful domain adaptation problem.
- EleutherAI `lm-evaluation-harness` motivates label scoring by conditional
  log-likelihood rather than adding an unlocked classifier head.
- MLAgentBench and MLE-bench motivate fixed-budget agent comparisons, transparent
  logs, and retaining failed or discarded runs.
- Local `bio-machine-learning-model-validation` guidance motivates separation of
  tuning and locked evaluation, stratification, and leakage prevention.

## Locked Rules

The agent may edit:

- `train_biomed.py`

The agent may append rows to:

- `results_biomed.tsv`

The agent must not edit:

- `prepare_biomed.py`
- `eval_pubmedqa.py`
- cached PubMedQA data
- tokenizer files
- dataset splits
- test labels

## Starting Point

Agent experiments start from the Phase 2 random-search best:

```text
7147e14  val_bpb=1.802148  acc=0.560000  macro-F1=0.251326  brier=0.566909
```

The current best model shape is:

```text
DEPTH = 5
ASPECT_RATIO = 64
model_dim = 384
params_M = 16.7
```

## Agent Search Prior

Random search strongly suggests:

- Do not prioritize `ASPECT_RATIO = 80`; wider models process fewer tokens and
  did not improve BPB.
- Do not prioritize `DEPTH = 6`; deeper 384-dim models did not beat the 5-layer
  best.
- Keep `FINAL_LR_FRAC = 0.0` unless explicitly testing downstream metrics.
- The main unresolved problem is not BPB alone, but weak yes/no/maybe class
  discrimination.

## First Agent Hypothesis

The LM loss is dominated by context tokens, while the PubMedQA downstream task
depends on a tiny answer span. A label-focused, class-balanced auxiliary loss may
improve PubMedQA macro-F1 or calibration, even if it slightly worsens BPB.

This is not a change to the data split or evaluator. It is a training objective
change inside `train_biomed.py` using only the locked training split.

## Keep / Discard Rule

Keep an agent change if:

1. it lowers `val_bpb`, or
2. it keeps `val_bpb` within 0.05 of the current best and improves macro-F1 or
   Brier meaningfully, or
3. it produces an important proxy-metric disagreement worth a planned ablation.

Otherwise record and revert.

Important: keep/discard is not a manuscript claim. Manuscript claims require
the newer hypothesis-first guardrails, repeated seeds, full pairwise controls,
context-use checks, calibration checks, and claim-safety review.
