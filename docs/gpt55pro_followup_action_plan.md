# GPT-5.5 Pro Follow-Up Action Plan

Date: 2026-05-03

## Decision

Adopt the external evaluation as:

```text
Conditional Go
```

The paper direction is revised from an agent-performance claim to a methods and
audit claim:

> Low-resource autonomous biomedical language-model experiments can generate
> plausible training hypotheses, but single-run wins are unstable, validation
> BPB is an incomplete proxy for downstream biomedical QA, and rigorous
> repeated-seed/random-baseline/prediction-level audits are required.

## Immediate Corrections

1. Document that the PubMedQA test split is now frozen.
2. Rename final replicate BPB reporting to `lm_val_bpb` to avoid implying test
   BPB.
3. Add prediction-level export hooks for future repeated runs.
4. Add a TF-IDF baseline directory as the first traditional baseline target.
5. Do not make any additional PubMedQA test-guided model changes.

## External Design References

Reference points used for the current audit work:

- PubMedQA paper and task definition:
  https://aclanthology.org/D19-1259/
- scikit-learn sparse text classification and logistic-regression
  documentation for the traditional TF-IDF baseline:
  https://scikit-learn.org/stable/auto_examples/text/plot_document_classification_20newsgroups.html
  and
  https://scikit-learn.org/stable/modules/generated/sklearn.linear_model.LogisticRegression.html
- EleutherAI `lm-evaluation-harness`, as an example of locked, task-specific
  language-model evaluation infrastructure:
  https://github.com/EleutherAI/lm-evaluation-harness
- MLAgentBench, as a related benchmark for language agents performing machine
  learning experimentation:
  https://arxiv.org/abs/2310.03302

## Next Experiments

Priority order:

1. Exact reproduction of original `a20f5b7` before the seed-aware protocol
   changed auxiliary sampling. **Completed 2026-05-03; see
   `docs/exact_agent_reproduction_result.md`.**
2. Repeated-seed comparison for key random/manual/agent configurations.
3. TF-IDF + Logistic Regression baselines, including class-balanced variants.
   **Completed 2026-05-03; see `docs/tfidf_baseline_results.md`.**
4. Prediction-level audit: per-class F1, confusion matrices, predicted-label
   distribution, bootstrap confidence intervals.
5. External validation on SciFact after PubMedQA test freeze.

## Revised Paper Claim

Do not claim:

```text
The agent outperforms random search.
```

Claim instead:

```text
The agent found a mechanism-plausible auxiliary objective, but repeated-seed
evaluation showed substantial instability. The study demonstrates why autonomous
biomedical ML experiments need locked splits, traditional baselines, repeated
seeds, and prediction-level audits.
```
