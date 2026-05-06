# Agent Prior Knowledge for PubMedQA Autoresearch

Date: 2026-05-05

## Purpose

This note defines the minimum prior knowledge that an autonomous experiment
agent should receive before proposing or editing a PubMedQA training experiment.
It is designed to prevent the agent from rediscovering known failure modes by
trial and error and to make each experiment auditable.

The goal is not to make the agent omniscient. The goal is to give it the same
basic task, data, metric, and leakage knowledge that a careful biomedical NLP
researcher would use before touching the training code.

## Task Facts

PubMedQA PQA-L is a small expert-labeled biomedical literature QA task:

- Labels: `yes`, `no`, `maybe`.
- Locked split in this project: 700 train, 150 validation, 150 test.
- Validation and test have strong yes-majority imbalance.
- The maybe class has only 16 validation and 17 test examples, so maybe-class
  metrics are unstable.
- PubMedQA examples combine question text and abstract context; downstream
  metrics can be affected by question wording, label priors, and context
  artifacts.

## Metric Facts

`lm_val_bpb` is a language-model validation loss proxy. It is useful for
monitoring language modeling, but it is not sufficient evidence of downstream
biomedical evidence QA behavior.

The following metrics answer different questions:

- `lm_val_bpb`: language-model proxy loss.
- Accuracy: dominated by the yes-majority class in PubMedQA.
- Macro-F1: more sensitive to no and maybe behavior.
- Class-wise F1: required to understand the source of macro-F1 changes.
- Brier/ECE: sanity-check diagnostics for probabilistic reliability.
- Context-use checks: needed before claiming abstract-grounded reasoning.

No single metric is allowed to justify a broad performance claim.

## Known Failure Modes

1. Single-run optimism:
   A one-seed improvement can disappear under exact rerun or repeated seeds.

2. Yes-collapse:
   A model can achieve majority-level accuracy by predicting yes for nearly all
   examples while failing no and maybe.

3. Proxy mismatch:
   Lower `lm_val_bpb` can select a configuration with worse macro-F1.

4. Metric trade-off:
   A class-balanced auxiliary objective can improve no-class F1 while worsening
   accuracy, Brier, ECE, or yes-class recall.

5. Question-only artifact:
   Question-only TF-IDF and frozen BiomedBERT can be unexpectedly strong, so
   high PubMedQA macro-F1 is not direct proof of abstract-grounded reasoning.

6. Calibration overconfidence:
   A stronger macro-F1 reference model can still be overconfident on a small
   validation split.

7. Manual-case overclaiming:
   Selected error examples are illustrative unless independently reviewed by
   multiple human reviewers.

## Locked Boundaries

The agent may edit:

- `train_biomed.py`

The agent may append:

- `results_biomed.tsv`

The agent must not edit:

- `prepare_biomed.py`
- `eval_pubmedqa.py`
- dataset splits
- tokenizer files
- cached data
- test labels
- any PubMedQA test metric after the test freeze for method selection

## Required Experiment Card

Before any new experiment, the agent must write or update an experiment card
with:

- hypothesis;
- expected metric direction;
- known risks;
- allowed claim if successful;
- forbidden claim even if successful;
- repeated-seed requirement;
- rollback condition.

Single-run outputs are only candidates. A result becomes manuscript evidence
only after repeated-seed and claim-safety review.

## Claim Rules

Allowed wording:

```text
The agent yielded a plausible class-behavior intervention.
```

Allowed wording:

```text
The intervention improved no-class F1 and macro-F1 relative to the BPB-selected
random primary control, but worsened accuracy and calibration diagnostics.
```

Forbidden wording:

```text
The agent found a better biomedical QA model.
```

Forbidden wording:

```text
The model performs clinically useful biomedical reasoning.
```

Forbidden wording:

```text
SciFact validates the autoresearch-trained small LM.
```

## External References

- PubMedQA defines the biomedical evidence QA task and yes/no/maybe endpoint:
  https://aclanthology.org/D19-1259/
- MLAgentBench and MLE-bench motivate transparent fixed-budget agent evaluation:
  https://arxiv.org/abs/2310.03302 and https://github.com/openai/mle-bench
- Annotation-artifact and HANS-style analyses motivate partial-input and
  heuristic stress checks:
  https://aclanthology.org/N18-2017/ and https://aclanthology.org/P19-1334/
- Calibration work motivates separating confidence reliability from accuracy:
  https://proceedings.mlr.press/v70/guo17a.html
