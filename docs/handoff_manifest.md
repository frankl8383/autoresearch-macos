# Handoff Manifest

Date: 2026-05-03

This archive is a handoff package for external evaluation of the PubMedQA
biomedical autoresearch project.

## Current Branch

```text
biomed/pubmedqa-harness
```

## Current Head

```text
29438ad Summarize locked seed and final test results
```

## What Is Included

- biomedical PubMedQA harness code
- manual/random/agent experiment scripts
- locked seed replication runner
- results tables
- all `docs/*.md` protocol and summary files
- all `run_biomed*.log` training logs
- git history, excluding the local virtual environment

## Most Important Files

```text
docs/gpt55pro_evaluation_prompt.md
docs/locked_seed_test_results.md
docs/agent_vs_random_manual_summary.md
docs/phase2_random_search_summary.md
results_biomed.tsv
results_locked_replicates.tsv
train_biomed.py
prepare_biomed.py
eval_pubmedqa.py
run_locked_replicates.py
```

## Key Results

Single-run agent best:

```text
val_bpb=1.763899
accuracy=0.540000
macro-F1=0.402165
Brier=0.596773
```

3-seed final test:

```text
accuracy=0.466667 ± 0.043716
macro-F1=0.361929 ± 0.039643
Brier=0.645190 ± 0.017116
```

Test majority baseline:

```text
accuracy=0.553333
macro-F1=0.237482
```

## Interpretation

The agent-discovered strategy improves balanced yes/no/maybe behavior relative
to the majority macro-F1 baseline, but does not beat majority accuracy and shows
substantial seed sensitivity. Treat this as a methodology / feasibility result,
not a clinical performance claim.
