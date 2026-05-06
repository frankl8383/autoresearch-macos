# Auditing Low-Resource Autonomous Experimentation for Biomedical Evidence Question Answering: Methods and Results Draft

Date: 2026-05-04

## Working Title

Auditing Low-Resource Autonomous Experimentation for Biomedical Evidence Question Answering: A PubMedQA and SciFact Methodological Study

Alternative title:

Reproducibility and Proxy-Metric Limitations of Autonomous Small Biomedical Language-Model Experiments on Consumer Hardware

## Target Framing

This manuscript should be framed as a biomedical informatics methods and audit
study. It should not be framed as a state-of-the-art biomedical question
answering system or as a clinically deployable model.

Core claim:

```text
In a locked PubMedQA autoresearch harness with fixed 5-minute Apple Silicon
training budgets, an autonomous agent discovered a plausible delayed
class-balanced auxiliary objective that changed downstream class behavior and
improved validation macro-F1 relative to the BPB-selected random control.
However, repeated-seed and prediction-level audits showed that the strategy did
not improve accuracy or calibration, did not solve maybe-class behavior, and
that language-model validation BPB was an incomplete proxy for biomedical
evidence QA performance.
```

## Abstract Draft

### Background

Autonomous machine-learning agents are increasingly able to modify training
code, run experiments, and select configurations based on validation metrics.
However, their behavior in biomedical natural language processing remains
understudied, particularly under low-resource conditions where single-run
results, class imbalance, and proxy metrics may be misleading.

### Objective

We developed and audited a low-resource autonomous experimentation harness for
small biomedical language-model training on PubMedQA. We asked whether
agent-discovered training strategies under a fixed 5-minute consumer-hardware
budget improve biomedical evidence question-answering behavior compared with
manual and random controls, and whether language-model validation BPB is a
sufficient proxy for downstream PubMedQA performance.

### Methods

We adapted an autonomous small-language-model training harness to a locked
PubMedQA expert-labeled split. The agent and baseline searches were constrained
to modify training code while keeping data preparation, splits, tokenizer, and
evaluation fixed. We compared manual, random, and agent-discovered
configurations across repeated seeds. Downstream PubMedQA predictions were
audited with accuracy, macro-F1, class-wise F1, Brier score, confusion
matrices, predicted-label distributions, and paired bootstrap confidence
intervals. We also added a validation-only calibration sanity check using
top-label confidence, expected calibration error, and high-confidence error
rates. We added TF-IDF logistic regression and frozen BiomedBERT embeddings
with logistic regression as reference baselines. SciFact cited-document claim
verification was used as an external stress test for biomedical/scientific
evidence classification.

### Results

Across five validation seeds, the agent auxiliary configuration improved
PubMedQA macro-F1 relative to the BPB-selected random primary configuration
(0.3291 vs. 0.2573; paired bootstrap difference +0.0718, 95% CI +0.0316 to
+0.1090). This improvement was driven primarily by no-class F1 (+0.2925, 95%
CI +0.2025 to +0.3716). However, full pairwise validation audit showed that
the macro-F1 advantage over the strongest macro-F1 random control (+0.0179,
95% CI -0.0207 to +0.0549), manual baseline (+0.0186, 95% CI -0.0187 to
+0.0563), and manual warmup control (+0.0192, 95% CI -0.0182 to +0.0564) was
small and uncertain. The same auxiliary configuration had lower accuracy than
the random primary configuration (0.4960 vs. 0.5547) and worse Brier score
(0.6532 vs. 0.5651), ECE (0.1614 vs. 0.0321), and high-confidence wrong-rate
(0.0747 vs. 0.0000). Frozen BiomedBERT achieved the strongest PubMedQA
validation macro-F1 among reference baselines (0.4365) but did not exceed
majority accuracy and was overconfident on the small validation split. On
SciFact dev, frozen BiomedBERT improved macro-F1 over the majority baseline
(0.4381 vs. 0.1929), while CONTRADICT-class F1 remained low (0.1486).

### Conclusions

Low-resource autonomous biomedical ML experimentation can generate useful
training hypotheses, but single-run or proxy-metric improvements are not
sufficient evidence of downstream task improvement. Repeated seeds, random
controls, traditional baselines, prediction-level audits, and external
validation are necessary before claiming benefit. In this setting,
language-model validation BPB was an incomplete proxy for biomedical evidence
QA behavior.

## Introduction Draft

Biomedical NLP systems are often evaluated on downstream task metrics, but the
training and model-selection processes that produce those systems are
increasingly automated. Autonomous experimentation loops, in which an agent
edits training code, runs short experiments, and keeps changes that improve a
validation metric, are attractive for low-cost model development because they
can explore implementation and optimization choices that would be tedious to
test manually. The risk is that such loops may optimize a proxy metric rather
than the downstream biomedical behavior of interest.

PubMedQA provides a useful testbed for this problem. It asks models to answer
biomedical research questions using PubMed abstract contexts with yes/no/maybe
answers. The original PubMedQA paper describes the task as requiring reasoning
over biomedical research text and reports 1,000 expert-labeled, 61.2k
unlabeled, and 211.3k artificially generated QA instances. It also reports that
BioBERT multi-phase fine-tuning reached 68.1% accuracy on the expert-labeled
task, compared with 55.2% majority accuracy and 78.0% single-human accuracy.
Those reference numbers make PubMedQA useful not because a small consumer
hardware model is expected to reach state of the art, but because it exposes the
difference between majority-driven accuracy and evidence-oriented class
behavior.

The biomedical and scientific NLP literature also motivates domain-specific
reference baselines. BioBERT, SciBERT, and PubMedBERT/BiomedBERT show that
pretraining on biomedical or scientific corpora can improve domain tasks
relative to general-domain language models. In this study, we therefore include
frozen BiomedBERT embeddings with logistic regression as a reference encoder
baseline. We also include TF-IDF logistic regression as a traditional sparse
text baseline, following common scikit-learn text-classification practice.

This study asks a narrower methodological question: in a locked, low-resource
PubMedQA harness, what can and cannot be concluded from autonomous
experimentation under a fixed 5-minute training budget? We focus on
reproducibility, class-wise behavior, proxy-metric limitations, claim safety,
and external stress testing rather than on clinical deployment or benchmark
leadership.

## Methods Draft

### Study Design

We conducted a methodological audit of autonomous small-language-model
experimentation for biomedical evidence question answering. The study had four
stages:

1. Build a locked PubMedQA biomedical autoresearch harness.
2. Compare manual, random, and agent-discovered training configurations under a
   fixed 5-minute training budget.
3. Audit prediction-level behavior with repeated seeds, bootstrap intervals,
   class-wise metrics, and confusion matrices.
4. Add context-use, calibration, and claim-safety guardrails.
5. Add traditional and biomedical pretrained-encoder reference baselines, then
   evaluate an external SciFact stress test.

The design deliberately separates method development from final confirmation.
PubMedQA validation metrics were used for selection and analysis. PubMedQA test
results were treated as confirmatory/audit-only after the split was opened, and
no later method selection used PubMedQA test results. SciFact was added as an
external labeled train/dev stress test because its official test labels are not
public.

### Hypothesis-First Autonomous Experimentation

We upgraded the agent loop to a hypothesis-first audit protocol. Before any
future experiment, the agent must read an agent prior-knowledge note describing
PubMedQA class imbalance, `lm_val_bpb` proxy limitations, question-only
artifact risk, calibration caveats, and test-freeze boundaries. It must then
write an experiment card containing the hypothesis, expected metric gains,
expected metric harms, rollback condition, allowed claim, and forbidden claim.

The protocol separates two roles. The builder role proposes and implements a
training-script change. The auditor role cannot edit training code and instead
checks data locks, test-freeze compliance, repeated-seed evidence, pairwise
controls, context-use checks, calibration diagnostics, and manuscript claim
safety. In this single-author project, both roles are documented by the same
author, but the evidence artifacts are separated.

Single-run experiments are treated only as candidate hypotheses. A result can
support a manuscript claim only after repeated validation seeds, relevant
manual/random/reference controls, paired prediction-level intervals, and
claim-safety review.

The hypothesis-first protocol was formalized after the initial PubMedQA
searches. We therefore distinguish retrospective alignment from prospective
use. The protocol does not change any previously reported numeric result; it
reclassifies existing outputs by evidence level and defines stricter rules for
future agent runs.

### Data Sources

#### PubMedQA

The primary dataset was PubMedQA PQA-L, the 1,000 expert-labeled subset of
PubMedQA. PubMedQA instances contain a biomedical research question, abstract
context, long answer, and yes/no/maybe answer. We created a locked stratified
split:

| split | n | yes | no | maybe |
| --- | ---: | ---: | ---: | ---: |
| train | 700 | 386 | 237 | 77 |
| validation | 150 | 83 | 51 | 16 |
| test | 150 | 83 | 50 | 17 |

The decoder-language-model training text serialized each item as question,
context, and answer text. Test labels were not made available to the
autonomous agent during search.

#### SciFact

SciFact was used as an external stress test for scientific/biomedical
claim-evidence classification. The original SciFact task involves scientific
claim verification against evidence abstracts with labels and rationales. The
official GitHub repository notes that train and dev contain labels whereas test
is unlabeled. We therefore used the official labeled train/dev data only. We
constructed a cited-document claim-verification task by pairing each claim with
each cited document abstract and labeling the pair as SUPPORT, CONTRADICT, or
NOT_ENOUGH_INFO. One duplicate claim-document pair in the official dev cited
document list was deduplicated.

| split | n | SUPPORT | CONTRADICT | NOT_ENOUGH_INFO |
| --- | ---: | ---: | ---: | ---: |
| train | 919 | 370 | 194 | 355 |
| dev | 339 | 138 | 71 | 130 |

### Autonomous PubMedQA Experiment Harness

The harness was adapted from an autoresearch loop designed for small real LLM
training experiments. The agent could modify only the training script. Data
preparation, tokenizer, split definitions, and evaluation scripts were locked.
Each experiment ran for a fixed 5-minute budget on Apple Silicon using MPS when
available. The primary language-model metric was validation bits per byte
(`lm_val_bpb`) on the locked biomedical validation stream.

The downstream PubMedQA evaluator used answer-label scoring. For each example,
the model received the question and context prompt, and the labels yes, no, and
maybe were scored by length-normalized label log-probability. The predicted
label was the argmax over label scores.

### Compared Configurations

We compared:

- the original/manual baseline configuration;
- manual variants;
- random-search configurations around the best 5-layer protocol;
- an agent-discovered delayed class-balanced auxiliary answer-label objective.

The key repeated-seed comparison used five seeds: 42, 43, 44, 45, and 46.

The agent-discovered auxiliary objective used a delayed weak class-balanced
answer-label loss. Its purpose was not to replace the language-modeling
objective, but to alter downstream answer-label behavior late in the fixed
training run.

### Reference Baselines

#### Majority Baseline

For PubMedQA, the train-majority label was yes. For SciFact, the train-majority
label was SUPPORT. Majority baselines were included because both tasks are
class-imbalanced and accuracy can be dominated by the majority class.

#### TF-IDF Logistic Regression

We trained a traditional sparse text baseline using TF-IDF features and
logistic regression. PubMedQA input text was the concatenated question and
context. Hyperparameters were selected on the PubMedQA validation split from a
small grid over `C`, n-gram range, and class weighting. PubMedQA test was
reported only once for the selected configuration.

#### Frozen BiomedBERT Embeddings

We used `microsoft/BiomedNLP-BiomedBERT-base-uncased-abstract-fulltext` as a
frozen biomedical encoder. The model card identifies this model as formerly
named PubMedBERT (abstracts + full text), pretrained from scratch on PubMed
abstracts and PubMed Central full-text articles, with an MIT license. We used
mean-pooled encoder embeddings and trained z-scored saga logistic-regression
classifiers on top without fine-tuning the encoder. PubMedQA hyperparameters
were selected on validation only. SciFact hyperparameters were selected on a
stratified inner split from SciFact train; official SciFact dev was used only
as an external stress-test split.

Frozen BiomedBERT is not compute-matched to the 5-minute autoresearch runs. It
is included as a biomedical pretrained reference line.

### Metrics

We reported:

- accuracy;
- macro-F1;
- class-wise precision, recall, and F1;
- Brier score for probabilistic calibration;
- predicted-label distribution;
- row-normalized confusion matrices;
- `lm_val_bpb` for language-model validation loss;
- tokens processed and crash status for training runs.

Macro-F1 and class-wise metrics were emphasized because yes-majority prediction
can make accuracy look deceptively strong while failing on no or maybe classes.

### Statistical Analysis

For repeated PubMedQA autoresearch configurations, aggregate metrics were
reported as mean and standard deviation across five seeds. For prediction-level
comparisons, we used paired example-level bootstrap with 10,000 resamples.
For multi-seed models, the point estimate was the mean metric across seeds, and
each bootstrap resample recomputed this seed-mean metric. This avoids treating
multiple random seeds as additional independent examples.

Paired bootstrap differences were reported as left-minus-right differences
with 95% bootstrap intervals. For Brier score, lower is better, so positive
agent-minus-comparator differences indicate worse calibration for the agent.

### Context-Use Sanity Check

To test whether reference baselines depended on PubMedQA abstract context, we
ran a validation-only partial-input audit for TF-IDF logistic regression and
frozen BiomedBERT. For each baseline family, we trained and evaluated three
input modes: question plus context, question only, and context only. We also
trained the question-plus-context model and evaluated it after deterministically
replacing each validation context with another validation context. This audit
was not used for PubMedQA test selection.

### Calibration Sanity Check

Because Brier score and macro-F1 moved in opposite directions for several
models, we added a validation-only top-label calibration audit. For each
prediction, we recorded the predicted label, the top-label confidence, and
whether the prediction was correct. For decoder language-model runs,
confidence was computed from the normalized label-score probabilities over
yes, no, and maybe; for TF-IDF and frozen BiomedBERT, confidence was taken
from classifier probabilities. We then computed Brier score, expected
calibration error (ECE), maximum calibration error, mean confidence, mean
entropy, and the fraction of all predictions that were wrong with confidence
at least 0.8.

These calibration metrics are sanity-check diagnostics, not formal probability
calibration. The decoder label scores are not calibrated class probabilities,
and multi-seed autoresearch rows aggregate 150 validation examples across five
random seeds only for audit visualization.

### Reproducibility and Audit Trail

The study maintains:

- locked data preparation scripts;
- locked evaluation scripts;
- tabular results for all repeated configurations;
- prediction TSVs;
- per-class audit tables;
- generated figure packages;
- Git commits for each major analysis stage.

The manuscript table package is stored in:

```text
outputs/manuscript_tables/
```

The reference-baseline audit package is stored in:

```text
outputs/reference_baseline_audit/
```

## Results Draft

### Dataset and Majority Baselines

The PubMedQA validation and test splits were similarly imbalanced toward yes
answers. Validation contained 83 yes, 51 no, and 16 maybe examples; test
contained 83 yes, 50 no, and 17 maybe examples. The yes-majority baseline
therefore achieved 0.5533 accuracy but only 0.2375 macro-F1 on both validation
and test.

SciFact dev was also imbalanced but less dominated by a single class: 138
SUPPORT, 71 CONTRADICT, and 130 NOT_ENOUGH_INFO examples. The SUPPORT-majority
baseline achieved 0.4071 accuracy and 0.1929 macro-F1.

### Hypothesis-First Guardrail Audit

The hypothesis-first upgrade produced a claim-safety matrix and protocol
guardrail checklist. The guardrails were complete for locked data/evaluation,
test-freeze audit-only use, agent prior knowledge, experiment cards,
repeated-seed gate, full pairwise controls, context-use audit, calibration
audit, manual error-analysis labeling, run registry, and JSON-configured
reproduction entry points. AI-use disclosure remains a
manuscript-declarations task before submission.

The claim-safety matrix made the allowed and forbidden manuscript language
explicit. The agent auxiliary configuration is allowed to support a
class-behavior shift claim relative to the BPB-selected random primary control.
It is not allowed to support claims that the agent generally outperformed
random/manual search, improved calibration, proved abstract-grounded reasoning,
or produced a clinically useful model.

| claim family | verdict | required interpretation |
| --- | --- | --- |
| Agent auxiliary class-behavior shift | allowed | no-class recovery with metric trade-off |
| Agent beats random/manual search | forbidden | strongest controls have uncertain macro-F1 differences |
| Agent improves calibration | forbidden | Brier and ECE are worse than random primary |
| Lower BPB is sufficient downstream proxy | forbidden | BPB winner and macro-F1 winner disagree |
| Manual examples are expert consensus | conditional/forbidden | author-adjudicated illustrative audit unless a second reviewer is added |
| Original search was prospectively governed by the hypothesis-first protocol | forbidden | protocol retrospectively grades current evidence and prospectively constrains future runs |
| Opened PubMedQA test is a blind held-out confirmation | forbidden | test split is post-freeze audit-only |
| Calibration sanity checks are clinical reliability estimates | forbidden | Brier/ECE are small-split diagnostics only |
| Fixed 5-minute budget finds the best low-resource model | forbidden | fixed budget is a stress-test constraint |

Because the protocol was added after the original search phase, we generated a
retrospective alignment audit. This table marks all existing numerical results
as unchanged and separates legacy search traces, retrospective repeated-seed
evidence, post-review guardrails, and prospective-only requirements. The
important manuscript implication is that the new protocol strengthens the
interpretation of existing results but must not be described as having governed
the original single-run search prospectively.

The legacy `run_locked_replicates.py` wrapper was deprecated for future
manuscript-facing reruns because it does not load explicit JSON configurations.
Current reproducibility should use `run_config_replicates.py` with
`configs/repeated_seed_controls/*.json`, so the agent auxiliary protocol is
enabled explicitly rather than inferred from mutable training defaults.

### Repeated-Seed PubMedQA Search Audit

Across five validation seeds, the agent auxiliary objective achieved the
highest point-estimate macro-F1 among the repeated autoresearch/control
configurations, but not the best accuracy, Brier score, or language-model
validation BPB. Its macro-F1 advantage over the strongest macro-F1 random and
manual controls was small and uncertain, so this result should be interpreted
as an audit of a class-behavior intervention rather than evidence that the
agent generally outperformed random or manual search.

| configuration | group | `lm_val_bpb` mean | accuracy mean | macro-F1 mean | Brier mean |
| --- | --- | ---: | ---: | ---: | ---: |
| manual baseline | manual | 2.3824 | 0.5053 | 0.3105 | 0.6356 |
| random primary | random | 2.1403 | 0.5547 | 0.2573 | 0.5651 |
| agent auxiliary | agent | 2.3770 | 0.4960 | 0.3291 | 0.6532 |

The BPB-selected random primary model had the best language-model validation
loss among the highlighted configurations and essentially matched the
yes-majority baseline in accuracy. However, its macro-F1 was low because it
predicted yes for nearly all validation examples. The agent auxiliary model
reduced yes-majority collapse and increased no predictions, improving macro-F1
while lowering accuracy and worsening Brier score.

### Prediction-Level PubMedQA Audit

In paired bootstrap analysis, agent auxiliary improved macro-F1 over random
primary by +0.0718 (95% CI +0.0316 to +0.1090). This was primarily explained
by improved no-class F1 (+0.2925, 95% CI +0.2025 to +0.3716). The maybe-class
effect was small and uncertain (+0.0167, 95% CI 0.0000 to +0.0500).

The expanded full pairwise validation audit qualified this result. Relative to
the strongest macro-F1 random control, the agent auxiliary macro-F1 difference
was only +0.0179 (95% CI -0.0207 to +0.0549). Relative to the manual baseline
and manual warmup controls, the differences were +0.0186 (95% CI -0.0187 to
+0.0563) and +0.0192 (95% CI -0.0182 to +0.0564). These intervals crossed
zero. The more consistent effect was higher no-class F1, not global
superiority across downstream metrics.

At the same time, the agent auxiliary configuration had lower point-estimate
accuracy than random primary (-0.0587, 95% CI -0.1187 to +0.0013) and worsened
Brier score (+0.0881, 95% CI +0.0488 to +0.1286). Because lower Brier is
better, this indicates worse calibration for the agent auxiliary configuration.

These results show that the agent-discovered auxiliary objective was not a
globally better training strategy. It was a class-behavior intervention that
traded majority-label accuracy and calibration for improved minority-class
macro-F1.

### Traditional and Frozen Biomedical Encoder Baselines

On PubMedQA validation, TF-IDF logistic regression achieved 0.5067 accuracy and
0.3771 macro-F1. Frozen BiomedBERT achieved 0.5267 accuracy and 0.4365
macro-F1. Both outperformed the small autoresearch models in macro-F1, but
neither exceeded the yes-majority baseline in accuracy.

| model | validation accuracy | validation macro-F1 | validation Brier | F1 yes | F1 no | F1 maybe |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Majority | 0.5533 | 0.2375 | 0.8933 | 0.7124 | 0.0000 | 0.0000 |
| Random primary | 0.5547 | 0.2573 | 0.5651 | 0.7096 | 0.0622 | 0.0000 |
| Agent auxiliary | 0.4960 | 0.3291 | 0.6532 | 0.6158 | 0.3548 | 0.0167 |
| TF-IDF LR | 0.5067 | 0.3771 | 0.6653 | 0.6118 | 0.4144 | 0.1053 |
| Frozen BiomedBERT | 0.5267 | 0.4365 | 0.8100 | 0.5974 | 0.5357 | 0.1765 |

This comparison helps calibrate the autoresearch results. The agent auxiliary
configuration changed class behavior in a useful direction, but a simple
reference encoder baseline still produced stronger macro-F1. The result is
therefore best interpreted as evidence about the audit framework and proxy
metrics, not evidence that the small autoresearch model is competitive with
biomedical pretrained encoders.

### Context-Use Sanity Check

The partial-input audit showed that question-only baselines were unexpectedly
strong. TF-IDF LR achieved 0.3886 macro-F1 with question plus context and
0.3925 with question only. Frozen BiomedBERT achieved 0.4365 macro-F1 with
question plus context and 0.4441 with question only. Context-only variants also
retained substantial macro-F1 (0.3546 for TF-IDF LR and 0.4290 for frozen
BiomedBERT).

When validation contexts were shuffled while keeping the question-plus-context
model fixed, macro-F1 decreased to 0.3002 for TF-IDF LR and 0.2895 for frozen
BiomedBERT. This indicates that question-context alignment contains useful
signal, but the strong question-only results caution against interpreting
PubMedQA macro-F1 as direct evidence of abstract-grounded biomedical reasoning.

### Calibration Sanity Check

The calibration audit showed that class-wise gains and probabilistic
reliability diverged. Random primary had the lowest ECE among the highlighted
models (0.0321) and a low Brier score (0.5651), but it achieved weak macro-F1
because it mostly retained yes-majority behavior. Agent auxiliary had higher
macro-F1 than random primary but worse Brier (0.6532), worse ECE (0.1614), and
a higher high-confidence wrong-rate (0.0747). Frozen BiomedBERT achieved the
strongest macro-F1 reference result but had high mean confidence (0.8756), high
ECE (0.3559), and a high-confidence wrong-rate of 0.3200 on the small
validation split.

| model | accuracy | Brier | ECE | mean confidence | high-confidence wrong rate |
| --- | ---: | ---: | ---: | ---: | ---: |
| Majority | 0.5533 | 0.8933 | 0.4467 | 1.0000 | 0.4467 |
| Random primary | 0.5547 | 0.5651 | 0.0321 | 0.5736 | 0.0000 |
| Agent auxiliary | 0.4960 | 0.6532 | 0.1614 | 0.6510 | 0.0747 |
| TF-IDF LR | 0.5067 | 0.6653 | 0.1719 | 0.3347 | 0.0000 |
| Frozen BiomedBERT | 0.5267 | 0.8100 | 0.3559 | 0.8756 | 0.3200 |

This result strengthens the audit framing: minority-class recovery can come at
the cost of reliability, and a stronger macro-F1 reference model can still be
overconfident. The calibration panel is therefore a complement to, not a
replacement for, the prediction-level class audit.

### Confirmatory PubMedQA Test Audit

On the PubMedQA test split, TF-IDF logistic regression achieved 0.5400 accuracy
and 0.3752 macro-F1. Frozen BiomedBERT achieved 0.4667 accuracy and 0.3952
macro-F1. The locked agent auxiliary test replicate mean was 0.4667 accuracy
and 0.3619 macro-F1 across three seeds.

These test results should be interpreted cautiously because PubMedQA test had
already been opened during earlier audit work. They are confirmatory/audit-only
and should not be used for further model selection. Still, they reinforce the
central observation: macro-F1 improves when models move away from yes-only
prediction, but accuracy can remain below the majority baseline.

### SciFact External Stress Test

On SciFact dev, frozen BiomedBERT improved over the SUPPORT-majority baseline:

| model | accuracy | macro-F1 | Brier | F1 SUPPORT | F1 CONTRADICT | F1 NOT_ENOUGH_INFO |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Majority | 0.4071 | 0.1929 | 1.1858 | 0.5786 | 0.0000 | 0.0000 |
| Frozen BiomedBERT | 0.4867 | 0.4381 | 0.8519 | 0.4328 | 0.1486 | 0.7328 |

Paired bootstrap differences for frozen BiomedBERT minus majority were +0.0796
accuracy (95% CI +0.0000 to +0.1593), +0.2452 macro-F1 (95% CI +0.1964 to
+0.2938), and -0.3339 Brier (95% CI -0.4797 to -0.1837). The largest class
gain was for NOT_ENOUGH_INFO, while CONTRADICT remained weak.

The SciFact result supports the methodological emphasis on class-wise audit:
external scientific claim verification also shows that aggregate accuracy is
insufficient to understand evidence-classification behavior. However, this
does not demonstrate that the autoresearch-trained small causal language model
generalizes to SciFact, because only the frozen BiomedBERT reference baseline
was evaluated externally.

### Proxy-Metric Limitation

The repeated-control results show that `lm_val_bpb` was not a sufficient proxy
for downstream PubMedQA behavior. The random primary configuration had better
BPB, accuracy, and Brier score, but worse macro-F1 and much worse no-class F1
than the agent auxiliary configuration. Conversely, the agent auxiliary
configuration improved macro-F1 while worsening calibration. This mismatch is
the core negative finding: a language-model validation metric can rank
configurations differently from a clinically or scientifically relevant
minority-class audit.

The proxy-metric mismatch is visualized in:

```text
outputs/figures/proxy_metric_mismatch/proxy_metric_mismatch.png
```

Suggested caption:

```text
Figure X. Proxy-metric mismatch in repeated PubMedQA autoresearch runs. Each
small point is one validation seed, and each large point is a five-seed mean
with standard-deviation error bars. Lower `lm_val_bpb` indicates better
language-model validation loss. The BPB-selected random primary configuration
achieved the best mean BPB and matched majority accuracy, but it did not
achieve the best macro-F1. The agent auxiliary configuration had worse BPB and
accuracy but higher macro-F1, showing that language-model validation loss was
an incomplete proxy for downstream evidence-QA class behavior.
```

### Audit Framework Extensions

To strengthen the methods contribution, the current analysis now includes three
additional audit modules:

1. Proxy-Metric Mismatch Audit:
   `outputs/innovation_audit/proxy_metric_mismatch/`
2. Per-Example Instability Audit:
   `outputs/innovation_audit/example_instability/`
3. Agent Trace Taxonomy:
   `outputs/innovation_audit/agent_trace_taxonomy/`

The proxy-metric audit formalizes rank inversions between `lm_val_bpb` and
downstream PubMedQA metrics. For macro-F1, seed-level Spearman correlation
between `lm_val_bpb` and macro-F1 was +0.389, opposite the expected direction
if lower BPB were a sufficient downstream proxy. The BPB-selected random
primary configuration ranked 6th of 7 by macro-F1, whereas the agent auxiliary
configuration ranked 1st by macro-F1 but only 5th by BPB.

The per-example instability audit identifies PubMedQA examples whose
predictions change across repeated seeds and examples where the agent
auxiliary objective changes behavior relative to the random primary
configuration. This supports targeted biomedical error analysis rather than
only aggregate reporting.

The manual error-analysis package further prioritizes validation examples for
review:

```text
outputs/innovation_audit/manual_error_analysis/manual_error_analysis_template.tsv
```

The preliminary triage found 12 no-labeled examples where agent auxiliary
corrected random-primary yes collapse (mean change in correct rate +0.6833)
and 8 yes-labeled examples where agent auxiliary over-corrected a random
primary correct answer into a stable error (mean change in correct rate
-0.7750). Agent auxiliary also increased seed-instability in examples from all
three labels. These results support interpreting the auxiliary objective as a
class-behavior intervention rather than a generally superior model.

An AI-assisted draft annotation table was generated for 24 selected validation
examples:

```text
outputs/innovation_audit/manual_error_analysis/manual_error_analysis_final_draft.tsv
outputs/manuscript_tables/table8_manual_error_taxonomy_draft.tsv
```

GPT-5.5 Pro reviewed these 24 candidate examples as a conservative
single-reviewer confirmation exercise. Six examples were judged eligible for
illustrative main-text use, five were confirmed for supplementary-table use,
three required revised bucket labels, and ten required full abstract review
before use. These labels should still not be described as definitive
multi-reviewer expert adjudication.

```text
outputs/innovation_audit/manual_error_analysis/manual_error_analysis_gpt55pro_confirmed.tsv
outputs/manuscript_tables/table8_manual_error_taxonomy_reviewed.tsv
outputs/manuscript_tables/table9_manual_error_main_text_examples.tsv
outputs/manuscript_tables/table10_manual_error_revised_taxonomy.tsv
```

The reviewed examples support a cautious interpretation: the auxiliary
objective corrected selected no-labeled examples with explicit negative,
no-effect, or limited-utility conclusions, but also over-corrected clear
yes-labeled examples and left maybe or qualified cases unstable or unresolved.
The review does not support the claim that the agent improved biomedical
reasoning.

The examples that required complete abstract review were fetched from PubMed
using NCBI E-utilities. Full-abstract adjudication resolved all previously
flagged cases but kept them out of the main text: nine were confirmed for
supplementary use, and two were revised to maybe-label ambiguity. The final
manual error-analysis table therefore contains six main-text illustrative
examples and eighteen supplementary-only examples.

```text
outputs/innovation_audit/manual_error_analysis/pubmed_full_abstracts.tsv
outputs/innovation_audit/manual_error_analysis/manual_error_analysis_final_reviewed.tsv
outputs/manuscript_tables/table11_full_abstract_adjudication.tsv
outputs/manuscript_tables/table12_manual_error_final_use_summary.tsv
```

The agent trace taxonomy records whether each experiment was a manual change,
random hyperparameter search, or agent-discovered auxiliary-objective
intervention. It also records keep/discard status, metric deltas from baseline,
and proxy/downstream conflicts. This turns the autonomous experimentation loop
itself into an auditable object.

## Discussion Draft

This study demonstrates that low-resource autonomous experimentation can
produce meaningful training hypotheses, but also that such hypotheses require
strict audit before interpretation. The agent-discovered delayed
class-balanced auxiliary objective was not simply "better"; it shifted model
behavior away from majority-label collapse. That shift improved macro-F1 and
no-class F1 relative to the BPB-selected random control, but it also reduced
accuracy and worsened Brier, ECE, and high-confidence error behavior. Moreover,
its macro-F1 advantage over the strongest macro-F1 random and manual controls
was small and uncertain. The
appropriate interpretation is agent-guided hypothesis generation, not proof
that the agent generally surpassed random or manual experimentation.

The hypothesis-first upgrade is therefore not cosmetic. It changes the unit of
analysis from "best score found by an agent" to "claim-safe experimental
hypothesis evaluated under guardrails." This is closer to a biomedical
informatics governance problem than a leaderboard problem: the system must
record what the agent knew, what it predicted, what risks it anticipated, which
controls were required, and which claims remained forbidden after the run.

The findings are useful precisely because they are mixed. In biomedical NLP,
the most important failure modes are often class-conditional: a system that
predicts the majority class can appear acceptable by accuracy while failing
the minority evidence categories that matter for evidence triage. This study
therefore argues for prediction-level audits, class-wise metrics, calibration
metrics, repeated seeds, and traditional baselines as minimum requirements for
claims about autonomous biomedical ML experimentation.

The reference baselines also clarify the role of pretrained biomedical
encoders. Frozen BiomedBERT with logistic regression achieved stronger
PubMedQA macro-F1 than the low-resource autoresearch models, and it improved
SciFact dev macro-F1 over majority. These results are expected given the
benefits of biomedical-domain pretraining, and they should be used as
calibration rather than as direct compute-matched competitors.

### Limitations

1. The PubMedQA expert-labeled split is small, so all estimates have wide
   uncertainty.
2. PubMedQA test had been opened during the audit workflow; later results are
   confirmatory/audit-only.
3. The autoresearch-trained small model was not evaluated on SciFact; only the
   frozen BiomedBERT reference baseline was.
4. The fixed 5-minute training budget is useful for methodological stress
   testing but is not intended to maximize downstream performance.
5. The current system is not clinically validated and should not be used for
   clinical decision support.
6. The agent search space was constrained to training-script edits and did not
   include retrieval, larger biomedical corpora, or supervised fine-tuning of a
   pretrained biomedical encoder.
7. Calibration metrics were computed from uncalibrated label-score or
   classifier probabilities and should be interpreted as sanity-check
   diagnostics, not as clinical reliability estimates.
8. The hypothesis-first guardrails were applied retrospectively to the current
   project state and should be used prospectively for future agent runs.

### Recommended Manuscript Positioning

Strong wording:

```text
The agent discovered a plausible class-behavior intervention that improved
macro-F1 under repeated validation, but this improvement was metric-specific
and came with worse accuracy and calibration.
```

Avoid:

```text
The agent learned a better biomedical question-answering model.
```

Strong wording:

```text
Validation BPB was an incomplete proxy for biomedical evidence QA behavior,
especially for minority-class metrics.
```

Avoid:

```text
Validation BPB predicts PubMedQA performance.
```

## Tables and Figures To Include

Recommended tables:

1. Dataset split and label distribution:
   `outputs/manuscript_tables/table1_dataset_splits.tsv`
2. Repeated-seed manual/random/agent comparison:
   `outputs/manuscript_tables/table2_repeated_seed_comparison.tsv`
3. PubMedQA reference baselines:
   `outputs/manuscript_tables/table3_pubmedqa_reference_baselines.tsv`
4. PubMedQA per-class audit:
   `outputs/manuscript_tables/table4_pubmedqa_per_class_audit.tsv`
5. SciFact external stress-test reference:
   `outputs/manuscript_tables/table5_scifact_external_validation.tsv`
6. Key paired bootstrap differences:
   `outputs/manuscript_tables/table6_key_paired_bootstrap_differences.tsv`
7. Full pairwise validation audit:
   `outputs/manuscript_tables/table7_full_pairwise_validation_audit.tsv`
8. Proxy-metric mismatch audit:
   `outputs/innovation_audit/proxy_metric_mismatch/proxy_metric_mismatch_summary.tsv`
9. Agent trace taxonomy:
   `outputs/innovation_audit/agent_trace_taxonomy/trace_family_summary.tsv`
10. Per-example instability examples for error analysis:
   `outputs/innovation_audit/example_instability/agent_random_shift_examples.tsv`
11. Manual error-analysis template:
    `outputs/innovation_audit/manual_error_analysis/manual_error_analysis_template.tsv`
12. Draft manual error-analysis taxonomy:
    `outputs/manuscript_tables/table8_manual_error_taxonomy_draft.tsv`
13. GPT-5.5 Pro reviewed manual error-analysis summary:
    `outputs/manuscript_tables/table8_manual_error_taxonomy_reviewed.tsv`
14. Main-text candidate manual error-analysis examples:
    `outputs/manuscript_tables/table9_manual_error_main_text_examples.tsv`
15. Revised manual error-analysis taxonomy:
    `outputs/manuscript_tables/table10_manual_error_revised_taxonomy.tsv`
16. Full-abstract adjudication table:
    `outputs/manuscript_tables/table11_full_abstract_adjudication.tsv`
17. Final manual error-analysis use summary:
    `outputs/manuscript_tables/table12_manual_error_final_use_summary.tsv`
18. Context-use sanity check:
    `outputs/manuscript_tables/table13_context_use_sanity.tsv`
19. Calibration sanity check:
    `outputs/manuscript_tables/table14_calibration_sanity.tsv`
20. Claim-safety matrix:
    `outputs/manuscript_tables/table15_claim_safety_matrix.tsv`
21. Protocol guardrail checklist:
    `outputs/manuscript_tables/table16_protocol_guardrail_checklist.tsv`
22. Retrospective alignment audit:
    `outputs/manuscript_tables/table17_retrospective_alignment_audit.tsv`

Recommended figures:

1. PubMedQA prediction-level audit multi-panel figure:
   `outputs/figures/prediction_audit/prediction_audit_figure_package.png`
2. Best-so-far search curve from existing search results.
3. `lm_val_bpb` vs downstream accuracy/macro-F1 proxy-metric mismatch figure:
   `outputs/figures/proxy_metric_mismatch/proxy_metric_mismatch.png`
4. SciFact external stress-test confusion matrix or distribution plot if space
   allows.
5. Context-use sanity-check figure:
   `outputs/figures/context_use_sanity/context_use_sanity.png`
6. Calibration sanity-check figure:
   `outputs/figures/calibration_sanity/calibration_sanity.png`
7. Hypothesis-first workflow figure:
   `outputs/figures/hypothesis_first_workflow/hypothesis_first_workflow.png`

## References and Code Sources

1. PubMedQA paper and task definition: https://aclanthology.org/D19-1259/
2. PubMedQA official code/data repository: https://github.com/pubmedqa/pubmedqa
3. SciFact paper: https://aclanthology.org/2020.emnlp-main.609/
4. SciFact official code/data repository: https://github.com/allenai/scifact
5. BiomedBERT/PubMedBERT model card:
   https://huggingface.co/microsoft/BiomedNLP-BiomedBERT-base-uncased-abstract-fulltext
6. SciBERT paper and scientific-domain pretraining context:
   https://aclanthology.org/D19-1371/
7. BioBERT paper and biomedical-domain pretraining context:
   https://pmc.ncbi.nlm.nih.gov/articles/PMC7703786/
8. scikit-learn sparse text classification example:
   https://scikit-learn.org/stable/auto_examples/text/plot_document_classification_20newsgroups.html
9. scikit-learn probability calibration documentation:
   https://scikit-learn.org/stable/modules/calibration.html
10. Guo et al. calibration paper:
    https://proceedings.mlr.press/v70/guo17a.html
11. MLAgentBench:
    https://arxiv.org/abs/2310.03302
12. MLE-bench:
    https://github.com/openai/mle-bench
13. The AI Scientist:
    https://github.com/SakanaAI/AI-Scientist
14. Agent Laboratory:
    https://github.com/SamuelSchmidgall/AgentLaboratory
15. Karpathy autoresearch repository:
   https://github.com/karpathy/autoresearch
16. Karpathy nanochat repository:
    https://github.com/karpathy/nanochat

## Immediate Next Writing Tasks

1. Convert this draft into the target journal style.
2. Add a 250-word structured abstract for the selected journal.
3. Create a concise Methods figure caption for the full workflow.
4. Decide whether calibration appears in main text or supplement.
5. Decide target journal before formatting references.
