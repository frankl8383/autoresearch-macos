# Exact Agent Reproduction Result

Date: 2026-05-03

## Purpose

GPT-5.5 Pro noted that the seed-aware frozen protocol is not a bit-for-bit
replication of the original single-run agent commit `a20f5b7`.

This audit reran the original `a20f5b7` code path once, without the later
`AUTORESEARCH_RUN_SEED` machinery, to test whether the original single-run high
point was approximately reproducible on the same Apple Silicon machine.

## Setup

Main branch:

```text
biomed/pubmedqa-harness
```

Exact reproduction worktree:

```text
/Users/doctorliu/Downloads/autoresearch-macos/worktrees/exact-agent-a20f5b7
```

Reproduced commit:

```text
a20f5b7 Agent experiment 002 delayed weak answer loss
```

Command:

```bash
/Users/doctorliu/Downloads/autoresearch-macos/.venv/bin/python train_biomed.py \
  > /Users/doctorliu/Downloads/autoresearch-macos/run_repro_a20f5b7_original_seed42.log 2>&1
```

The log is intentionally kept as a local audit artifact because repository
logs are ignored by `.gitignore`.

## Result

| run | lm_val_bpb | pubmedqa_acc | pubmedqa_macro_f1 | pubmedqa_brier | tokens_M | steps |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| original `run_biomed_agent002.log` | 1.763899 | 0.540000 | 0.402165 | 0.596773 | 6.6 | 101 |
| exact rerun of `a20f5b7` | 1.872564 | 0.553333 | 0.371414 | 0.605468 | 7.8 | 119 |

## Interpretation

The exact rerun did not recover the original single-run high point. The rerun
had worse language-model validation BPB and lower macro-F1, although accuracy
rose to the majority-class level.

This supports the revised paper framing:

```text
The agent found a mechanism-plausible auxiliary objective, but the apparent
single-run win is unstable and must not be reported as definitive evidence that
the agent outperforms random/manual search.
```

This exact-reproduction result should remain separate from the fair
repeated-seed comparison, which uses the newer seed-aware protocol for all
manual, random, and agent configurations.
