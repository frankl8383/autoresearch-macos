# SciFact External Stress Test and Frozen BiomedBERT Baseline

Date: 2026-05-04

## Purpose

This step adds two manuscript-strengthening controls:

- an external SciFact cited-document claim-verification stress test;
- a frozen biomedical encoder reference baseline using
  `microsoft/BiomedNLP-BiomedBERT-base-uncased-abstract-fulltext`.

The frozen encoder is not compute-matched to the 5-minute autoresearch runs. It
is a domain-specific reference line showing what a pretrained biomedical encoder
can do with a small logistic-regression classifier.

## References Consulted

- SciFact paper: https://aclanthology.org/2020.emnlp-main.609/
- SciFact official repository and data layout: https://github.com/allenai/scifact
- BiomedBERT/PubMedBERT model card:
  https://huggingface.co/microsoft/BiomedNLP-BiomedBERT-base-uncased-abstract-fulltext
- PubMedQA paper for the main task context: https://aclanthology.org/D19-1259/

## Data Protocol

SciFact official test labels are not public. To avoid inventing a pseudo-test,
`prepare_scifact.py` prepares only the official labeled train/dev files. The
frozen encoder classifier selects hyperparameters on an inner split from
SciFact train by default; the official dev split is used only as the external
stress-test split.

The task is cited-document claim verification:

```text
Claim: [scientific claim]
Title: [cited paper title]
Abstract: [cited paper abstract]
```

Labels:

```text
SUPPORT
CONTRADICT
NOT_ENOUGH_INFO
```

Prepared split sizes:

| split | n | SUPPORT | CONTRADICT | NOT_ENOUGH_INFO |
| --- | ---: | ---: | ---: | ---: |
| train | 919 | 370 | 194 | 355 |
| dev | 339 | 138 | 71 | 130 |

## Commands

```bash
uv run python prepare_scifact.py

uv run python baselines/frozen_biomedbert.py --task pubmedqa \
  --out outputs/biomedbert_pubmedqa_metrics.tsv \
  --pred-out outputs/biomedbert_pubmedqa_predictions.tsv \
  --batch-size 16 \
  --max-length 384

uv run python baselines/frozen_biomedbert.py --task scifact \
  --out outputs/biomedbert_scifact_metrics.tsv \
  --pred-out outputs/biomedbert_scifact_predictions.tsv \
  --batch-size 16 \
  --max-length 384
```

## PubMedQA Result

Selection used the locked PubMedQA validation split. Test is reported once for
the selected frozen-encoder classifier.

Selected validation variant:

```text
frozen_mean_zscore_lr_c10.0_cwbalanced
```

| split | accuracy | macro-F1 | Brier | F1 yes | F1 no | F1 maybe |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| val | 0.5267 | 0.4365 | 0.8100 | 0.5974 | 0.5357 | 0.1765 |
| test | 0.4667 | 0.3952 | 0.8830 | 0.5590 | 0.4565 | 0.1702 |

Interpretation:

```text
Frozen BiomedBERT gives a stronger macro-F1 reference than the small 5-minute
autoresearch models, but its accuracy remains below the yes-majority baseline.
This reinforces the manuscript framing: macro-F1 reflects minority-class
behavior, while accuracy is dominated by yes-label prevalence.
```

## SciFact External Stress-Test Result

Selection used a stratified 80/20 inner split from SciFact train. Official dev
was not used for selecting `C` or class weighting.

Selected inner-validation variant:

```text
frozen_mean_zscore_lr_c1.0_cwnone
```

| split | accuracy | macro-F1 | Brier | F1 SUPPORT | F1 CONTRADICT | F1 NOT_ENOUGH_INFO |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| dev majority | 0.4071 | 0.1929 | 1.1858 | 0.5786 | 0.0000 | 0.0000 |
| dev frozen BiomedBERT | 0.4867 | 0.4381 | 0.8519 | 0.4328 | 0.1486 | 0.7328 |

Interpretation:

```text
On an external biomedical/scientific claim-verification stress-test split,
frozen BiomedBERT improves substantially over majority in macro-F1, but
CONTRADICT remains weak and Brier remains imperfect. This is useful as a
reference baseline and as evidence that minority-class behavior should be
audited explicitly.
```

## Outputs

```text
prepare_scifact.py
baselines/frozen_biomedbert.py
outputs/biomedbert_pubmedqa_metrics.tsv
outputs/biomedbert_pubmedqa_predictions.tsv
outputs/biomedbert_scifact_metrics.tsv
outputs/biomedbert_scifact_predictions.tsv
```

Embedding caches are stored under:

```text
outputs/frozen_encoder/embeddings/
```

They are ignored by git because they are reproducible from the scripts and model
identifier.

## Manuscript Use

Recommended wording:

```text
We included frozen BiomedBERT embeddings with logistic regression as a
domain-specific reference baseline. This baseline used z-scored mean-pooled
embeddings and a logistic-regression classifier, and was not compute-matched to
the autonomous 5-minute training budget.
```

For SciFact:

```text
Because the official SciFact test labels are not public, we selected classifier
hyperparameters on an inner split from SciFact train and used the labeled dev
split only as an external cited-document claim-verification stress test.
```

Do not claim this proves the autoresearch agent generalizes to SciFact. It is a
reference external stress-test baseline and a foundation for later
SciFact-native autoresearch experiments.
