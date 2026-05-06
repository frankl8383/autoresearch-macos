# IJMI Manuscript Draft v1

Date: 2026-05-06

Status: safer IJMI-style draft after GPT-5.5 Pro review. This version moves the
audit framework forward, tightens overclaims, adds the SciFact TF-IDF stress
baseline, adds a validation-only prospective mini-run demonstration, and keeps
PubMedQA test results as audit-only.

## Title

A Claim-Safety and Reproducibility Audit Framework for Autonomous Biomedical
Evidence-Triage Experiments: A PubMedQA Case Study

## Highlights

- We audited a low-resource autonomous biomedical NLP experiment workflow.
- An agent-generated auxiliary objective shifted class behavior, not global performance.
- Lower validation BPB was an incomplete proxy for PubMedQA macro-F1.
- Question-only and calibration checks limited evidence-reasoning claims.
- Claim-safety gates clarified safe reporting for agent-generated hypotheses.

## Abstract

Autonomous experimentation agents can modify training code and select candidate
models using proxy metrics. In biomedical NLP, this creates informatics risk
when single-run improvements, class-prior shifts, or proxy-metric gains are
interpreted as evidence understanding. We retrospectively formalized and
audited a claim-safety workflow for low-resource autonomous biomedical NLP
experimentation using PubMedQA evidence question answering as a case study.

A fixed-budget Apple Silicon autoresearch harness was adapted to a locked
PubMedQA PQA-L split. Manual, random, and agent-generated configurations were
evaluated with repeated validation seeds, class-wise metrics, paired bootstrap
intervals, language-model validation BPB, Brier/ECE diagnostics, context-use
sanity checks, TF-IDF and frozen BiomedBERT reference baselines, and
author-adjudicated illustrative cases. The hypothesis-first protocol was
applied retrospectively to current evidence and then demonstrated in a
validation-only prospective auxiliary-weight mini-run. SciFact was used as an
external reference stress test, not as validation of the autoresearch small
language model.

Across five validation seeds, the agent-generated delayed class-balanced
auxiliary objective increased macro-F1 relative to the BPB-selected random
primary control, mainly through no-class recovery. However, it reduced
accuracy, worsened Brier/ECE diagnostics, did not resolve the maybe class, and
showed small uncertain differences versus the strongest random/manual controls.
TF-IDF and frozen BiomedBERT achieved higher PubMedQA macro-F1 than the small
autoresearch model. Question-only baselines were unexpectedly strong, limiting
abstract-grounding claims. SciFact TF-IDF and frozen BiomedBERT baselines both
improved macro-F1 over majority, supporting the value of external reference
stress testing. The prospective mini-run completed all 10 validation runs and
reproduced the expected class-behavior and calibration trade-off without
producing a globally better model.

In this case study, autonomous biomedical NLP experimentation generated a
plausible but claim-limited training hypothesis. Such experiments should be
reported as hypothesis generation unless repeated-seed, control,
proxy-metric, context-use, calibration, and claim-safety gates support stronger
claims.

## Keywords

Medical informatics; biomedical natural language processing; autonomous
machine learning; PubMedQA; reproducibility; model audit; evidence question
answering; calibration.

## 1. Introduction

Biomedical literature-triage and evidence-screening workflows increasingly
depend on iterative NLP model development. When these iterations are delegated
to autonomous agents that modify code and select configurations using proxy
metrics, the informatics risk shifts from model performance alone to claim
safety: what evidence is sufficient before reporting biomedical improvement?
This question matters even when no clinical deployment is attempted, because
unsafe experimental claims can influence downstream tool design, literature
screening assumptions, and trust in automated biomedical NLP workflows.

PubMedQA provides a useful stress-test setting. It asks models to answer yes,
no, or maybe to biomedical research questions using PubMed abstracts. The
expert-labeled subset is small and imbalanced, with a rare maybe class. These
features make it suitable for testing whether an autonomous experiment loop
can produce claim-safe evidence under low-resource constraints. PubMedQA is
not, however, a clinical workflow evaluation, and high PubMedQA scores alone
should not be interpreted as clinical decision-support performance or
abstract-grounded biomedical reasoning.

Domain-specific biomedical language models such as BioBERT and
PubMedBERT/BiomedBERT show that biomedical corpora and domain adaptation matter
for biomedical NLP. In parallel, autonomous ML benchmarks such as
MLAgentBench and MLE-bench show growing interest in agents that run machine
learning experiments. Less well characterized is how a medical informatics
study should audit an autonomous biomedical NLP experiment when the goal is
not leaderboard performance, but safe interpretation of agent-generated
training hypotheses.

This study audits a fixed-budget PubMedQA autoresearch harness as a
claim-safety case study. The contribution is not a state-of-the-art PubMedQA
model. The contribution is a reproducibility and claim-safety framework:
locked data and evaluation, repeated-seed comparisons, full pairwise controls,
prediction-level audits, context-use checks, calibration diagnostics,
author-adjudicated illustrative review, AI-use disclosure, and explicit
forbidden-claim boundaries.

## 2. Methods

### 2.1 Claim-Safety Audit Design and Non-Clinical Scope

This was an in silico medical informatics methods and audit study. It did not
evaluate clinical decision support, patient-level data, clinician interaction,
or healthcare deployment. The object of evaluation was the autonomous
experimentation workflow and the safety of claims made from its outputs, not a
deployable PubMedQA model.

The initial manual, random, and agent-assisted search runs were performed
before the hypothesis-first protocol was formalized. The protocol therefore
retrospectively grades current evidence and prospectively constrains future
runs. No numerical result was changed by the protocol upgrade. Future runs
must create experiment cards before execution and must define expected
benefits, expected harms, and pass/fail gates before model selection.

After the protocol was formalized, one prospective validation-only mini-run was
performed to demonstrate feasibility. Before execution, two experiment cards
and explicit JSON configurations were written for the random-primary backbone
with delayed class-balanced auxiliary weights of 0.02 and 0.10. Each setting
was evaluated on PubMedQA validation seeds 42-46 only; PubMedQA test metrics
were not used.

### 2.2 Data Sources and Locked Splits

The primary dataset was PubMedQA PQA-L. It was split into 700 training
examples, 150 validation examples, and 150 test examples. The validation split
contained 83 yes, 51 no, and 16 maybe examples; the test split contained 83
yes, 50 no, and 17 maybe examples. The yes-majority baseline achieved 0.5533
accuracy and 0.2375 macro-F1 on both validation and test. The PubMedQA test
split was opened during an early audit stage and is therefore treated only as
a post-freeze audit split, not an untouched blind test.

SciFact was used as an external reference stress test for scientific evidence
classification. The current SciFact analysis included majority, TF-IDF
logistic regression, and frozen BiomedBERT baselines. It does not validate the
autoresearch-trained small language model or the PubMedQA agent intervention.

### 2.3 Autoresearch Harness and Configured Reproduction

The autoresearch loop was adapted into a biomedical harness that reads locked
PubMedQA-derived token streams and prints language-model validation BPB plus
PubMedQA label-scoring metrics. Runs used a fixed 5-minute Apple Silicon
budget. This budget is a stress-test constraint, not an estimate of the best
possible low-resource biomedical model.

Current manuscript-facing reruns use `run_config_replicates.py` with explicit
JSON configurations under `configs/repeated_seed_controls/`. The older
`run_locked_replicates.py` wrapper is deprecated for new evidence because it
does not load the `agent_aux_a20f5b7` configuration explicitly and could
silently run the neutral no-auxiliary default.

### 2.4 Comparators, Metrics, and Audits

Seven manual, random, and agent configurations were evaluated across seeds
42-46. The key agent candidate was a delayed weak class-balanced answer-label
auxiliary objective. The primary random control was the BPB-selected five-layer
backbone without the auxiliary objective. Additional controls included random
accuracy-best, Brier-best, macro-F1-best, manual baseline, and manual warmup
configurations.

PubMedQA was evaluated by label scoring over yes, no, and maybe. Metrics
included language-model validation BPB, accuracy, macro-F1, class-wise F1,
Brier score, ECE, predicted-label distribution, and paired bootstrap
intervals. TF-IDF logistic regression and frozen BiomedBERT were included as
reference baselines. Context-use checks compared question+context,
question-only, context-only, and shuffled-context inputs for the reference
baselines. Calibration metrics were interpreted as sanity diagnostics because
probability sources differ across model families.

Twenty-four selected PubMedQA validation cases were author-adjudicated as
illustrative case examples after AI-assisted triage and PubMed full-abstract
review. They are not independent expert consensus unless a second human
reviewer is added.

## 3. Results

### 3.1 Audit Framework Outputs

The hypothesis-first upgrade produced a 24-item claim-safety matrix and a
12-item guardrail checklist. Allowed claims were narrow: the agent auxiliary
configuration can support a no-class recovery or class-behavior shift claim
relative to the BPB-selected random primary control in the locked PubMedQA
validation audit. Forbidden claims include agent superiority over random/manual
search, improved calibration, sufficient BPB proxy validity, abstract-grounded
reasoning, SciFact validation of the autoresearch model, clinical usefulness,
prospective governance of the original search, blind test confirmation,
fixed-budget best-model claims, hardware generalization, and guaranteed
reproducibility from open artifacts alone.

### 3.2 Repeated-Seed PubMedQA Validation Audit

Across five validation seeds, the BPB-selected random primary configuration
had the best language-model validation BPB among the key autoresearch controls
(mean 2.1403), with accuracy 0.5547, macro-F1 0.2573, and Brier 0.5651. The
agent auxiliary configuration had worse BPB (2.3770), lower accuracy (0.4960),
and worse Brier (0.6532), but higher macro-F1 (0.3291). This is a trade-off,
not global improvement.

Agent auxiliary exceeded random primary by +0.0718 macro-F1 (95% bootstrap CI
+0.0316 to +0.1090), largely through no-class recovery. However, its
macro-F1 advantage over the random macro-F1-best control was only +0.0179 and
the interval crossed zero. The difference versus manual baseline was similarly
small and uncertain. The safe interpretation is that the agent generated a
class-behavior hypothesis relative to the BPB-selected random primary control,
not that the agent fairly outperformed random or manual search algorithms.

### 3.3 Prediction-Level Class Behavior

Prediction-level auditing showed that the macro-F1 gain was driven mainly by
no-class recovery. Agent auxiliary improved F1-no by +0.2925 relative to
random primary (95% CI +0.2025 to +0.3716). This came with reduced yes recall
and little meaningful progress on maybe. Author-adjudicated illustrative cases
were consistent with this pattern: some no-labeled examples with negative,
no-effect, or limited-utility conclusions were corrected away from random
yes-collapse, while clear yes-labeled examples were sometimes overcorrected
toward no or maybe.

### 3.4 Reference Baselines and External Stress Test

Reference baselines prevented overstatement of the small autoresearch model.
On PubMedQA validation, TF-IDF logistic regression achieved macro-F1 0.3771
and frozen BiomedBERT achieved 0.4365, both above agent auxiliary at 0.3291.
Thus, the current contribution is audit methodology rather than competitive
PubMedQA modeling.

On SciFact dev, majority achieved macro-F1 0.1929. TF-IDF logistic regression
achieved macro-F1 0.4264 and frozen BiomedBERT achieved 0.4381. This supports
the usefulness of external reference stress testing for evidence-classification
behavior, while not validating the autoresearch small language model.

### 3.5 Proxy-Metric Mismatch

Language-model validation BPB was an incomplete proxy for downstream PubMedQA
class behavior. The BPB-selected random primary control had better BPB and
Brier than agent auxiliary, but lower macro-F1. Conversely, the
macro-F1-favored agent auxiliary had worse BPB. This does not show that BPB is
generally invalid; it shows that in this low-resource PubMedQA audit, BPB was
insufficient for selecting configurations that improve minority-class macro-F1.

### 3.6 Context-Use and Calibration Sanity Checks

Context-use checks limited abstract-grounding claims. For TF-IDF, question-only
macro-F1 was 0.3925, slightly higher than question+context macro-F1 at 0.3886.
For frozen BiomedBERT, question-only macro-F1 was 0.4441, again slightly higher
than question+context macro-F1 at 0.4365. Shuffled context reduced performance,
but strong question-only results show that PubMedQA behavior can reflect
question artifacts or label priors in addition to abstract use.

Calibration diagnostics told a different story from macro-F1. Random primary
had Brier 0.5651 and ECE 0.0321. Agent auxiliary had Brier 0.6532 and ECE
0.1614, indicating worse calibration diagnostics despite no-class recovery.
Frozen BiomedBERT had the strongest PubMedQA macro-F1 but was overconfident on
the small validation split. These results are sanity diagnostics, not clinical
reliability estimates.

### 3.7 Prospective Hypothesis-First Mini-Run

The validation-only prospective mini-run completed all 10 planned runs. The
auxiliary-weight 0.02 setting had mean BPB 2.0018, accuracy 0.4613,
macro-F1 0.3202, Brier 0.6437, and F1-no 0.3913 across five seeds. The
auxiliary-weight 0.10 setting had worse BPB (2.2813), similar accuracy
(0.4640), macro-F1 0.3154, Brier 0.6671, and F1-no 0.2948. These results show
that the hypothesis-first protocol can pre-specify expected benefits, harms,
and gates before execution. They also reinforce the main audit finding:
auxiliary class balancing can shift no-class behavior while preserving or
worsening accuracy and calibration trade-offs.

## 4. Discussion

This study shows why autonomous biomedical NLP experimentation needs audit
guardrails before model-selection outputs become scientific claims. The agent
generated a plausible training hypothesis: a delayed class-balanced auxiliary
objective shifted predictions away from yes-collapse and increased no-class
recovery relative to the BPB-selected random primary control. However, the same
intervention reduced accuracy, worsened Brier/ECE diagnostics, failed to solve
the maybe class, and did not outperform stronger reference baselines. The
result is best understood as a class-behavior intervention and audit case, not
as a superior biomedical QA model.

The proxy-metric finding is central to the informatics contribution. Validation
BPB is natural for language-model training, but PubMedQA macro-F1 and
minority-class behavior can move in a different direction. If an autonomous
workflow accepts lower BPB as sufficient downstream evidence, it may select a
configuration that preserves yes-collapse and misses literature-triage-relevant
negative or uncertain evidence categories. Proxy metrics need downstream,
class-wise, and calibration checks before biomedical claims are made.

The context-use analysis further restricts interpretation. Strong question-only
performance suggests that PubMedQA predictions can be influenced by question
wording, label priors, or dataset artifacts. This does not invalidate PubMedQA;
it means evidence-reasoning claims require partial-input and shuffled-context
guardrails. If such workflows were later adapted to healthcare-facing
settings, the separation between class behavior and probabilistic reliability
would become a safety and governance issue.

This study has limitations. PQA-L is small, with validation and test splits of
150 examples. The PubMedQA test split was opened during the audit and is not a
blind held-out confirmation. The original search was not prospectively
governed by the hypothesis-first protocol, although a later validation-only
mini-run demonstrated prospective use of the protocol. The agent phase
included few original runs and was not a fair algorithm-level benchmark of
agent versus random search. The manual case audit was author-adjudicated and
AI-assisted. Probability sources differ across model families, so calibration
metrics are sanity checks. SciFact was a reference stress test, not
autoresearch external validation. Apple Silicon/MPS is the studied low-resource
hardware setting, and independent reproduction on other environments is still
needed.

Despite these limitations, the project provides a practical audit template for
low-resource medical informatics research. The combination of locked splits,
explicit configs, test-freeze notices, repeated seeds, prediction-level audits,
full pairwise controls, context-use checks, calibration diagnostics,
AI-use disclosure, and forbidden-claim matrices can make autonomous biomedical
NLP experiments more transparent and less prone to unsafe improvement claims.

## 5. Conclusion

In a fixed-budget PubMedQA autoresearch harness, an agent-generated auxiliary
objective produced a measurable no-class recovery shift but not a generally
better biomedical QA model. Lower validation BPB was an incomplete proxy for
downstream macro-F1 and minority-class behavior. Low-resource autonomous
biomedical NLP experimentation should be reported as hypothesis generation
unless repeated-seed, control, context-use, calibration, and claim-safety gates
support stronger claims.

## Main Figure and Table Plan

Main figures:

1. Claim-safety workflow, with retrospective/prospective caption.
2. Proxy-metric mismatch.
3. Full pairwise forest plot.
4. Prediction distribution and confusion matrices.
5. Combined context-use and calibration sanity figure.

Main tables:

1. Dataset splits and majority baselines.
2. Repeated-seed PubMedQA validation comparison.
3. Key pairwise validation audit.
4. Reference baselines and context-use sanity.
5. Compressed claim-safety matrix.

Supplement:

- Full 24-item claim-safety matrix.
- Full pairwise and per-class tables.
- Prospective mini-run experiment cards and summary table.
- PubMedQA audit-only test results.
- Full 24-case manual error audit.
- Retrospective alignment audit.
- SciFact stress-test details.
- Run registry, config JSONs, and AI-use prompts.

## Declaration of Generative AI and AI-Assisted Technologies

During the preparation of this work, the author used GPT-5.5 Pro and related
AI-assisted tools to assist with code review, manuscript outlining,
result-audit checklists, literature and code-source mapping, and language
editing. The author reviewed and edited all AI-assisted outputs, verified
reported metrics against project files, and takes full responsibility for the
content of the publication. AI tools were not used as authors and did not make
final scientific judgments.

## References for v1 Draft

1. International Journal of Medical Informatics aims and scope.
2. International Journal of Medical Informatics guide for authors.
3. Elsevier generative AI policies.
4. Jin Q, Dhingra B, Liu Z, Cohen W, Lu X. PubMedQA. EMNLP-IJCNLP 2019.
5. Wadden D, Lin S, Lo K, et al. Fact or Fiction: Verifying Scientific Claims. EMNLP 2020.
6. Lee J, Yoon W, Kim S, et al. BioBERT. Bioinformatics 2020.
7. Beltagy I, Lo K, Cohan A. SciBERT. EMNLP-IJCNLP 2019.
8. BiomedBERT model card.
9. MLAgentBench.
10. MLE-bench.
11. MI-CLAIM.
12. TRIPOD+AI.
13. DECIDE-AI.
