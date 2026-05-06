# PubMedQA Biomedical Autoresearch Program

You are running an autonomous low-resource biomedical language-model experiment.

## Goal

Improve small biomedical language-model training under a fixed 5-minute budget
on the locked PubMedQA harness while preserving a claim-safe audit trail.

Primary metric:

- Lower `val_bpb` / `lm_val_bpb` on the locked biomedical validation stream.

Secondary metrics:

- Higher `pubmedqa_macro_f1`.
- Higher `pubmedqa_acc`.
- Lower `pubmedqa_brier`.
- Lower calibration risk diagnostics when available.
- Lower crash rate and simpler code.

Important:

- A single run is only a candidate result.
- A training change must be interpreted through repeated seeds, pairwise
  controls, context-use sanity checks, and calibration diagnostics before it
  becomes a manuscript claim.
- Improving `val_bpb` alone does not prove PubMedQA evidence-QA improvement.

## Hard Constraints

You may edit:

- `train_biomed.py`

You must not edit:

- `prepare_biomed.py`
- `eval_pubmedqa.py`
- processed data
- tokenizer files
- dataset splits
- test labels
- `program_biomed.md`

You may append rows to:

- `results_biomed.tsv`

Every experiment must use the fixed time budget from `prepare_biomed.py`.

Before proposing an experiment, read:

- `docs/agent_prior_knowledge.md`
- `docs/hypothesis_first_autoresearch_protocol.md`

Before making a broad claim, consult:

- `outputs/hypothesis_audit/claim_safety_matrix.tsv`
- `outputs/hypothesis_audit/protocol_guardrail_checklist.tsv`

## Setup

Before experiments:

1. Confirm branch and git status.
2. Run `uv run prepare_biomed.py` if `~/.cache/autoresearch_biomed/` is missing.
3. Run `uv run eval_pubmedqa.py` to confirm locked split statistics.
4. Initialize `results_biomed.tsv` if missing with:

```text
commit	val_bpb	pubmedqa_acc	pubmedqa_macro_f1	pubmedqa_brier	memory_gb	params_M	tokens_M	status	description
```

## First Run

The first run is always the unmodified baseline:

```bash
uv run train_biomed.py > run_biomed.log 2>&1
```

Extract:

```bash
grep "^val_bpb:\\|^pubmedqa_acc:\\|^pubmedqa_macro_f1:\\|^pubmedqa_brier:\\|^peak_vram_mb:\\|^num_params_M:\\|^total_tokens_M:" run_biomed.log
```

## Experiment Loop

For each new experiment:

1. Inspect the current best row in `results_biomed.tsv`.
2. Write an experiment card or extend an existing one with:
   hypothesis, expected metric gains, expected metric harms, risk, rollback
   condition, allowed claim, and forbidden claim.
3. Make one coherent change to `train_biomed.py`.
4. Commit the change.
5. Run:

```bash
uv run train_biomed.py > run_biomed.log 2>&1
```

6. Parse metrics from the log.
7. Append one row to `results_biomed.tsv`.
8. Keep the commit as a candidate only if it improves `val_bpb` meaningfully,
   improves PubMedQA metrics without unacceptable proxy loss, or creates a
   scientifically interesting proxy-metric disagreement.
9. If it crashes or regresses, record it and reset to the previous kept commit.
10. Do not write manuscript-style improvement claims until repeated-seed and
    claim-safety checks have been run.

## Search Space

Reasonable first changes:

- `DEPTH`
- `ASPECT_RATIO`
- `HEAD_DIM`
- `DEVICE_BATCH_SIZE`
- `TOTAL_BATCH_SIZE`
- learning rates
- warmdown/warmup schedule
- weight decay
- MLP activation
- tied embeddings
- small dropout
- value embedding on/off
- window pattern

Avoid:

- changing data splits
- changing labels
- changing evaluator
- printing fake metrics
- optimizing against the test set
- treating PubMedQA test as available for method selection
- claiming biomedical reasoning from macro-F1 alone
- claiming calibration from uncalibrated label-score probabilities
- claiming superiority from a single seed

## Paper-Aware Logging

Descriptions should be useful for a later methods paper. Examples:

- `baseline`
- `lower embedding lr from 0.6 to 0.3`
- `reduce depth to 3 for higher steps per budget`
- `add dropout 0.1 before lm head`
- `tie token embedding and lm head`

Do not use vague descriptions such as `try stuff`.

## Hypothesis-First Claim Rules

Allowed:

```text
This experiment produced a candidate class-behavior shift.
```

Allowed only after repeated-seed audit:

```text
This configuration improved macro-F1 relative to the BPB-selected random
primary control, mainly through no-class recovery, while worsening accuracy and
calibration diagnostics.
```

Forbidden:

```text
The agent found a better biomedical QA model.
```

Forbidden:

```text
The model is clinically useful.
```
