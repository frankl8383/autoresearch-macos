# Exact Agent Reproduction Plan

Date: 2026-05-03

GPT-5.5 Pro noted that the frozen seed-aware protocol is not a bit-for-bit
replication of the original single-run agent commit `a20f5b7`.

Reason:

- Original `a20f5b7` used the auxiliary QA dataloader default seed
  `20260504`.
- The frozen protocol later introduced `AUTORESEARCH_RUN_SEED` and seeds the
  auxiliary QA dataloader as `RUN_SEED + 2_026_050`.

Therefore, two different audits are needed:

1. **Exact reproduction audit**
   - Checkout `a20f5b7`.
   - Run the original script once with default behavior.
   - Confirm whether the original single-run result is approximately
     reproducible on the same machine.

2. **Fair repeated-seed comparison**
   - Use the current seed-aware protocol.
   - Compare key manual/random/agent configurations under the same seed
     machinery.

Suggested exact reproduction commands:

```bash
cd /Users/doctorliu/Downloads/autoresearch-macos
git checkout -b audit/exact-agent-repro a20f5b7
PUBMEDQA_EVAL_SPLIT=val uv run train_biomed.py > run_repro_a20f5b7_original_seed42.log 2>&1
grep "^val_bpb:\\|^pubmedqa_acc:\\|^pubmedqa_macro_f1:\\|^pubmedqa_brier:" run_repro_a20f5b7_original_seed42.log
```

Do not mix exact-reproduction results with the seed-aware repeated comparison
table. They answer different questions.
