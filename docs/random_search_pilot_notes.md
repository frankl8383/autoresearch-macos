# Random Search Pilot Notes

Date: 2026-05-03

## References Consulted

Literature and datasets:

- PubMedQA: validates the yes/no/maybe biomedical QA setup and provides the
  majority baseline context.
- BioBERT, SciBERT, PubMedBERT: justify domain-specific biomedical/scientific
  language modeling as a meaningful research context.
- BioGPT: supports the relevance of autoregressive biomedical LM evaluation on
  PubMedQA-like tasks.
- MLAgentBench and MLE-bench: motivate fixed-budget agent comparisons, full
  logging, and explicit failed-run accounting.

Code repositories and implementation patterns:

- `karpathy/autoresearch` and `miolini/autoresearch-macos`: fixed-budget
  experiment loop, git-based keep/discard protocol.
- `EleutherAI/lm-evaluation-harness`: conditional log-likelihood style
  evaluation for label choice.
- `microsoft/BioGPT`: biomedical generative LM framing.

Local skills used:

- `bio-machine-learning-model-validation`: keep data/evaluator locked, separate
  tuning from final test evaluation, log failed and discarded runs.
- `bio-entrez-search`: prioritize official biomedical sources and citation-ready
  references rather than ad hoc web snippets.

## Random Pilot Results

Current best before random search:

```text
da0044c  val_bpb=2.305425  acc=0.500000  macro-F1=0.296806  brier=0.671487
```

Random pilot:

| commit | status | val_bpb | acc | macro-F1 | brier | key interpretation |
| --- | --- | ---: | ---: | ---: | ---: | --- |
| dfbb49d | discard | 3.025284 | 0.526667 | 0.362889 | 0.729325 | Small batch + aggressive LR raises macro-F1 but destroys BPB/calibration. |
| 7e73835 | keep | 1.979251 | 0.586667 | 0.310853 | 0.569937 | Larger 5-layer/384-dim model is much better despite fewer tokens. |
| 8a1209b | discard | 2.400482 | 0.553333 | 0.426346 | 0.632989 | Highest macro-F1 so far but poor BPB; strong proxy-metric disagreement. |
| 615592f | discard | 2.620397 | 0.493333 | 0.329738 | 0.688910 | 4-layer conservative LR + small batch is not competitive. |

## Best Current Configuration

Commit:

```text
7e73835
```

Metrics:

```text
val_bpb:           1.979251
pubmedqa_acc:      0.586667
pubmedqa_macro_f1: 0.310853
pubmedqa_brier:    0.569937
params_M:          16.7
tokens_M:          8.0
depth:             5
```

Important constants:

```python
TOTAL_BATCH_SIZE = 2**16
EMBEDDING_LR = 0.75
UNEMBEDDING_LR = 0.003
MATRIX_LR = 0.05
WEIGHT_DECAY = 0.1
WARMUP_RATIO = 0.10
WARMDOWN_RATIO = 0.50
FINAL_LR_FRAC = 0.0
DEPTH = 5
```

## Key Scientific Observation

The early results already show metric disagreement:

- `val_bpb` and Brier improve strongly with the 5-layer model.
- PubMedQA macro-F1 peaks in a discarded run with much worse `val_bpb`.

This supports a central manuscript question:

> Is language-model validation loss a reliable proxy for biomedical evidence QA
> performance in low-resource small-model training?

So far the answer appears to be: partly, but not enough to replace locked
downstream evaluation.

## Search-Space Update for Next Batch

Keep:

- `DEPTH = 5`
- `WARMUP_RATIO = 0.10`
- `WARMDOWN_RATIO = 0.50`
- `TOTAL_BATCH_SIZE = 2**16`

Explore locally around the best:

```python
DEPTH: [5, 6]
ASPECT_RATIO: [64, 80]
EMBEDDING_LR: [0.65, 0.75, 0.85]
UNEMBEDDING_LR: [0.002, 0.003, 0.004]
MATRIX_LR: [0.045, 0.05, 0.055]
WEIGHT_DECAY: [0.05, 0.1, 0.15]
WARMDOWN_RATIO: [0.45, 0.50, 0.55]
FINAL_LR_FRAC: [0.0, 0.02]
```

Deprioritize:

- `TOTAL_BATCH_SIZE = 2**15`, because it repeatedly worsened BPB.
- `DEPTH = 3`, because it worsened BPB and Brier in manual tuning.
- `FINAL_LR_FRAC = 0.10`, because it increased macro-F1 but damaged BPB.

## Next Step

Run a second random-search batch centered around `7e73835`, or let an agent start
from `program_biomed.md` with these pilot findings in context. For a paper-quality
control group, continue until at least 20 random configurations are logged.
