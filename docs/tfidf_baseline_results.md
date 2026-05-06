# TF-IDF PubMedQA Baseline Results

Date: 2026-05-03

## Purpose

This baseline addresses one of the highest-priority gaps identified by the
external review: the project needs a cheap, traditional NLP control before any
agent or small-LM result can be interpreted.

The design follows the standard sparse text-classification pattern used in
scikit-learn examples: TF-IDF features over text, followed by a linear
classifier. All hyperparameter selection was performed on the locked validation
split only.

## References Consulted

- PubMedQA: Jin et al., 2019, ACL Anthology, for the biomedical yes/no/maybe
  task and majority/BioBERT context: https://aclanthology.org/D19-1259/
- scikit-learn text classification example, for TF-IDF sparse feature
  baselines: https://scikit-learn.org/stable/auto_examples/text/plot_document_classification_20newsgroups.html
- scikit-learn `LogisticRegression` documentation, for solver and class-weight
  behavior: https://scikit-learn.org/stable/modules/generated/sklearn.linear_model.LogisticRegression.html

## Files

Script:

```text
baselines/tfidf_pubmedqa.py
```

Metric output:

```text
outputs/tfidf_pubmedqa_metrics.tsv
```

Prediction output:

```text
outputs/tfidf_pubmedqa_predictions.tsv
```

Prediction audit:

```text
outputs/tfidf_pubmedqa_prediction_audit.tsv
```

## Model Selection

Grid searched on validation:

- `C`: `0.01`, `0.1`, `1.0`, `10.0`
- n-grams: `(1,1)`, `(1,2)`
- class weight: none or balanced

Selected by highest validation macro-F1, with lower Brier score as tie-breaker:

```text
tfidf_lr_c0.01_ng12_cwbalanced
```

## Main Metrics

| model | split | acc | macro_f1 | brier | f1_yes | f1_no | f1_maybe |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| majority_train | val | 0.553333 | 0.237482 | 0.893333 | 0.712446 | 0.000000 | 0.000000 |
| majority_train | test | 0.553333 | 0.237482 | 0.893333 | 0.712446 | 0.000000 | 0.000000 |
| TF-IDF LR balanced | val | 0.506667 | 0.377147 | 0.665342 | 0.611765 | 0.414414 | 0.105263 |
| TF-IDF LR balanced | test | 0.540000 | 0.375180 | 0.665230 | 0.639053 | 0.486486 | 0.000000 |

## Test Confusion Matrix for Selected TF-IDF Baseline

Rows are true labels and columns are predicted labels.

| truth \ pred | yes | no | maybe |
| --- | ---: | ---: | ---: |
| yes | 54 | 27 | 2 |
| no | 22 | 27 | 1 |
| maybe | 10 | 7 | 0 |

Prediction distribution on test:

| label | true | predicted |
| --- | ---: | ---: |
| yes | 83 | 86 |
| no | 50 | 61 |
| maybe | 17 | 3 |

## Interpretation

The selected TF-IDF baseline does not beat the majority baseline in test
accuracy, but it substantially improves macro-F1 by predicting non-yes labels.
It improves the `no` class relative to majority prediction, while still failing
on the rare `maybe` class in the held-out test split.

This is important for the paper:

```text
Any claim about the small LM or agent protocol must be compared against this
cheap traditional baseline, especially on macro-F1 and per-class behavior.
```

It also supports the revised framing that accuracy alone is misleading on this
small, imbalanced PubMedQA split.
