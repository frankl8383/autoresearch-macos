# IJMI Manuscript Draft v0

Date: 2026-05-06

Target: International Journal of Medical Informatics, subscription route if
available.

Working author line: Doctor Liu, MD, corresponding author.

Status: conservative v0 draft for review. This is not submission-ready. It is
written to preserve the current claim-safety boundaries and to make the study
read as a medical informatics audit rather than a PubMedQA performance paper.

## Title

Auditing Autonomous Biomedical NLP Experimentation Under Low-Resource
Constraints: A Claim-Safety and Reproducibility Study Using PubMedQA

## Highlights

- A locked PubMedQA autoresearch harness was audited on consumer hardware.
- Agent-generated gains were class-specific, not globally superior.
- Lower validation BPB was an incomplete downstream proxy for macro-F1.
- Context-use and calibration checks limited evidence-reasoning claims.
- Claim-safety gates clarified what autonomous biomedical NLP can report.

## Abstract

Autonomous experimentation agents can modify training code, run iterative
experiments, and select configurations using proxy validation metrics. In
biomedical natural language processing, this workflow creates informatics
risks: a single-run improvement may reflect seed volatility, class-prior
correction, proxy-metric mismatch, or calibration harm rather than improved
evidence understanding. This study developed and audited a claim-safety
workflow for low-resource autonomous biomedical NLP experimentation using
PubMedQA evidence question answering as a case study.

A fixed-budget small language-model autoresearch loop was adapted to a locked
PubMedQA PQA-L split on Apple Silicon. Manual, random, and agent-generated
training configurations were evaluated with repeated validation seeds,
prediction-level audits, paired bootstrap intervals, class-wise metrics,
language-model validation BPB, Brier score, expected calibration error,
context-use sanity checks, and author-adjudicated illustrative error cases.
TF-IDF logistic regression and frozen BiomedBERT were included as reference
baselines, and SciFact was used as an external reference stress test for
scientific evidence classification.

Across five validation seeds, the agent-generated delayed class-balanced
auxiliary objective improved macro-F1 relative to the BPB-selected random
primary control, primarily through no-class recovery. However, it reduced
accuracy, worsened Brier/ECE diagnostics, did not resolve the maybe class, and
its advantage over the strongest random/manual controls was small and
uncertain. TF-IDF and frozen BiomedBERT achieved higher macro-F1 than the small
autoresearch model. Question-only baselines were unexpectedly strong, limiting
claims about abstract-grounded reasoning. Lower language-model validation BPB
was therefore an incomplete proxy for downstream PubMedQA class behavior.

Low-resource autonomous biomedical NLP experimentation can generate useful
training hypotheses, but single-run or proxy-metric improvements are unsafe
evidence for biomedical claims. Claim-safe reporting requires locked
evaluation, repeated seeds, full controls, context-use checks, calibration
diagnostics, transparent AI-use disclosure, and clear separation between
hypothesis generation and validated improvement.

## Keywords

Medical informatics; biomedical natural language processing; autonomous
machine learning; PubMedQA; reproducibility; model audit; evidence question
answering; calibration.

## Summary Table

### What Was Already Known

Biomedical NLP models are sensitive to domain shift, class imbalance, and
dataset artifacts. Autonomous ML agents can run experiments and modify code,
but their claims are difficult to audit when model selection depends on proxy
metrics and single-run results.

### What This Study Added

This study converted a fixed-budget autoresearch loop into a PubMedQA
claim-safety audit. It showed that an agent-generated auxiliary objective
shifted class behavior toward no-class recovery, but this came with lower
accuracy, worse calibration diagnostics, no reliable maybe-class solution, and
no superiority over stronger reference baselines.

## 1. Introduction

Autonomous experimentation workflows are becoming increasingly practical in
machine learning. A language-model agent can inspect code, modify training
scripts, launch experiments, and select candidate configurations according to a
metric returned by the local harness. In biomedical NLP, this capability is
attractive because many researchers work under constrained hardware, limited
annotation budgets, and rapidly changing evidence corpora. However, the same
workflow can also amplify weak evidence. If an autonomous loop optimizes a
proxy metric, reports a single favorable run, or changes class behavior without
calibration checks, its output may look like biomedical progress while
remaining methodologically unsafe.

Biomedical evidence question answering is an informative setting for this
problem. PubMedQA asks models to answer yes, no, or maybe to biomedical
research questions using PubMed abstracts. The expert-labeled portion is small,
the label distribution is imbalanced, and the task is close enough to
literature triage to matter for medical informatics, while remaining outside
clinical decision support. This makes PubMedQA suitable as a low-resource
stress test for autonomous biomedical NLP experimentation. It is not, however,
a substitute for clinical workflow evaluation, and high PubMedQA scores alone
should not be interpreted as clinically meaningful reasoning.

Prior biomedical language-model work has shown that domain-specific pretraining
on PubMed and PubMed Central corpora can improve biomedical text mining
performance. BioBERT, PubMedBERT/BiomedBERT, and SciBERT therefore provide
important context and reference baselines. At the same time, autonomous ML
benchmarks such as MLAgentBench and MLE-bench show that agentic experimentation
requires careful evaluation protocols. What is missing is a small, auditable
medical-informatics case study that asks not whether an agent can produce a
leaderboard score, but what claims are safe when an agent modifies a biomedical
NLP experiment under fixed low-resource constraints.

This study addresses that gap by auditing a PubMedQA autoresearch harness under
a fixed 5-minute Apple Silicon budget. The contribution is not a new
state-of-the-art PubMedQA model. Instead, the study contributes a claim-safety
audit workflow for autonomous biomedical NLP experimentation, including locked
data and evaluation, repeated-seed comparison, full pairwise controls,
prediction-level audits, context-use checks, calibration diagnostics,
illustrative error review, AI-use disclosure, and explicit forbidden-claim
boundaries.

## 2. Methods

### 2.1 Study Design

This was an in silico medical informatics methods and audit study. The initial
manual, random, and agent-assisted search runs were performed before the
hypothesis-first protocol was formalized. The current protocol therefore
retrospectively grades the existing evidence and prospectively constrains
future runs. No numerical result was changed by the protocol upgrade. This
retrospective/prospective boundary is central to the study design and should
not be softened in the final manuscript.

### 2.2 Data Sources

The primary dataset was the expert-labeled PubMedQA PQA-L set. It was split
into 700 training examples, 150 validation examples, and 150 test examples. The
validation split contained 83 yes, 51 no, and 16 maybe examples; the test split
contained 83 yes, 50 no, and 17 maybe examples. The yes-majority baseline
therefore achieved 0.5533 accuracy and 0.2375 macro-F1 on both validation and
test. The PubMedQA test split was opened during an early audit stage and is
treated only as a post-freeze confirmatory audit split, not as an untouched
blind test.

SciFact was used as an external reference stress test for scientific evidence
classification. The current SciFact analysis used majority and frozen
BiomedBERT reference baselines only. It does not validate the autoresearch
small causal language model or the agent-generated PubMedQA auxiliary
objective.

### 2.3 Low-Resource Autoresearch Harness

The original autoresearch-macos loop was adapted into a biomedical harness in
which the training script reads locked PubMedQA-derived token streams and
prints language-model validation BPB plus PubMedQA label-scoring metrics.
Training runs were constrained to a fixed 5-minute Apple Silicon budget. The
fixed budget is a stress-test constraint for autonomous experimentation and
claim safety; it is not intended to estimate the best possible low-resource
biomedical model.

Current manuscript-facing reruns use `run_config_replicates.py` with explicit
JSON configurations under `configs/repeated_seed_controls/`. The older
`run_locked_replicates.py` wrapper has been deprecated for new evidence because
it does not load the `agent_aux_a20f5b7` configuration explicitly and could
silently run the neutral no-auxiliary default.

### 2.4 Candidate Configurations and Reference Baselines

The repeated validation audit compared seven manual, random, and agent
configurations over seeds 42, 43, 44, 45, and 46. The key agent candidate was a
delayed weak class-balanced answer-label auxiliary objective discovered during
the agent phase. The key random primary control was the BPB-selected random
configuration sharing the same five-layer backbone without the auxiliary loss.
Additional controls included random configurations selected by single-run
accuracy, Brier score, and macro-F1, plus manual baseline and warmup controls.

Traditional and biomedical encoder reference baselines were included to keep
the small autoresearch model in context. TF-IDF logistic regression represented
a cheap, transparent traditional NLP baseline. Frozen BiomedBERT represented a
non-compute-matched biomedical pretrained encoder reference using mean-pooled
embeddings and logistic regression.

### 2.5 Evaluation and Statistics

PubMedQA was evaluated by label scoring over yes, no, and maybe. For each
prompt, the model assigned normalized label scores and selected the highest
scoring label. The primary audit metrics were accuracy, macro-F1, class-wise
F1, Brier score over normalized label-score probabilities, predicted-label
distribution, language-model validation BPB, and token throughput. Paired
bootstrap intervals were used for validation prediction comparisons. Because
the validation and test splits each contained only 150 examples, all
class-wise and calibration estimates were interpreted as audit diagnostics
rather than stable clinical reliability estimates.

### 2.6 Context-Use and Calibration Sanity Checks

To limit evidence-grounding claims, TF-IDF and frozen BiomedBERT reference
baselines were evaluated under question+context, question-only, context-only,
and shuffled-context inputs. Calibration sanity checks computed Brier score,
ECE, maximum calibration error, mean confidence, entropy, and
high-confidence wrong-rate. These diagnostics were used to separate
class-behavior gains from probabilistic reliability claims.

### 2.7 Manual Error Audit and AI-Use Disclosure

Twenty-four selected PubMedQA validation cases were reviewed as illustrative
case examples. GPT-5.5 Pro assisted with case triage, and PubMed full abstracts
were checked for flagged examples. The analysis is author-adjudicated and
illustrative. It should not be called independent expert consensus unless a
second human reviewer is added. AI-assisted tools were also used to help with
code review, audit checklists, result synthesis, and language drafting; the
author reviewed all outputs and retained responsibility for the manuscript.

## 3. Results

### 3.1 Dataset Imbalance and Majority Baselines

The PubMedQA validation and test splits were dominated by yes labels. This
imbalance made accuracy an insufficient endpoint: the majority baseline reached
0.5533 accuracy but only 0.2375 macro-F1. The maybe class was particularly
underrepresented, with 16 validation and 17 test examples. These class
distributions motivated macro-F1, class-wise F1, prediction distribution, and
calibration diagnostics as audit outcomes rather than reliance on a single
score.

### 3.2 Repeated-Seed PubMedQA Audit

Across five validation seeds, the BPB-selected random primary configuration
had the lowest language-model validation BPB among the key autoresearch
controls, with mean BPB 2.1403, accuracy 0.5547, macro-F1 0.2573, and Brier
0.5651. The agent auxiliary configuration had worse BPB at 2.3770, lower
accuracy at 0.4960, and worse Brier at 0.6532, but higher macro-F1 at 0.3291.
This pattern is the central trade-off: the agent-generated intervention did not
produce a globally better model, but it changed class behavior in a way that
improved macro-F1 relative to the BPB-selected random control.

The stronger-control comparison was more cautious. Agent auxiliary exceeded
random primary by +0.0718 macro-F1 with a 95% bootstrap interval from +0.0316
to +0.1090. However, the macro-F1 difference versus the random macro-F1-best
control was only +0.0179 and the interval crossed zero. The difference versus
manual baseline was similarly small and uncertain. Therefore, the safe claim is
that the agent generated a no-class recovery hypothesis relative to the
BPB-selected random primary control, not that the agent generally outperformed
random or manual search.

### 3.3 Prediction-Level Class Behavior

Prediction-level auditing showed that the macro-F1 improvement was driven
primarily by no-class recovery. Agent auxiliary improved F1-no by +0.2925
relative to random primary, with a 95% interval from +0.2025 to +0.3716. This
came with lower yes recall and little meaningful progress on the maybe class.
The manual error audit supported the same interpretation qualitatively: several
no-labeled examples with negative, no-effect, or limited-utility conclusions
were corrected away from random yes-collapse, while clear yes-labeled examples
were sometimes overcorrected toward no or maybe.

### 3.4 Reference Baselines

Reference baselines prevented overstatement of the small autoresearch model.
On PubMedQA validation, TF-IDF logistic regression achieved 0.3771 macro-F1 and
frozen BiomedBERT achieved 0.4365 macro-F1, both above the agent auxiliary
configuration's 0.3291 macro-F1. The frozen biomedical encoder result is not a
compute-matched comparison, but it clarifies that the current contribution is
audit methodology rather than competitive PubMedQA modeling. On the audit-only
PubMedQA test split, TF-IDF achieved 0.3752 macro-F1 and frozen BiomedBERT
achieved 0.3952 macro-F1; the locked agent test aggregate was 0.3619 macro-F1,
with test outputs treated as post-freeze audit-only.

### 3.5 Proxy-Metric Mismatch

The language-model validation BPB objective was an incomplete proxy for
downstream PubMedQA class behavior. The BPB-selected random primary control had
better BPB and Brier than agent auxiliary, but substantially lower macro-F1.
Conversely, the macro-F1-favored agent auxiliary configuration had worse BPB.
This mismatch does not prove that BPB is generally invalid for biomedical NLP;
it shows that, in this low-resource PubMedQA audit, BPB was insufficient for
selecting configurations that improve minority-class macro-F1.

### 3.6 Context-Use Sanity Checks

Context-use checks limited claims about abstract-grounded evidence reasoning.
For TF-IDF logistic regression, question-only macro-F1 was 0.3925, slightly
higher than question+context macro-F1 at 0.3886. For frozen BiomedBERT,
question-only macro-F1 was 0.4441, again slightly higher than question+context
macro-F1 at 0.4365. Shuffling the context reduced macro-F1 for both reference
models, especially frozen BiomedBERT, but the strong question-only result
shows that PubMedQA behavior can reflect question artifacts or label priors in
addition to abstract use.

### 3.7 Calibration Sanity Checks

Calibration diagnostics told a different story from macro-F1. Random primary
had Brier 0.5651, ECE 0.0321, and no high-confidence wrong predictions under
the chosen threshold. Agent auxiliary had Brier 0.6532, ECE 0.1614, and a
high-confidence wrong-rate of 0.0747. Frozen BiomedBERT achieved the strongest
macro-F1 among the compared PubMedQA validation models, but was overconfident
on this small split, with ECE 0.3559 and high-confidence wrong-rate 0.3200.
These results support only a calibration sanity-check claim: class-behavior
improvement and probabilistic reliability did not move together.

### 3.8 Claim-Safety Guardrail Audit

The hypothesis-first upgrade produced a 16-item claim-safety matrix and a
12-item guardrail checklist. Allowed claims were narrow: the agent auxiliary
configuration can be described as a class-behavior intervention with no-class
recovery relative to the BPB-selected random primary control. Forbidden claims
include agent superiority over random/manual search, improved calibration,
sufficient BPB proxy validity, abstract-grounded biomedical reasoning,
SciFact validation of the autoresearch small LM, clinical usefulness,
prospective governance of the original search, blind test confirmation, and
fixed-budget best-model claims. This guardrail layer is the main methods
contribution of the paper.

## 4. Discussion

This study shows why autonomous biomedical NLP experimentation needs audit
guardrails before model-selection outputs become scientific claims. The agent
did generate a meaningful training hypothesis: a delayed class-balanced
auxiliary objective shifted predictions away from yes-collapse and improved
no-class behavior relative to the BPB-selected random primary control. However,
the same intervention reduced accuracy, worsened Brier/ECE diagnostics, failed
to solve the maybe class, and did not outperform stronger reference baselines.
The result is therefore best understood as a class-behavior intervention and
audit case, not as a superior biomedical QA model.

The proxy-metric finding is central to the informatics contribution. In the
original autoresearch loop, validation BPB is a natural metric because it
summarizes language-model fit under a fixed budget. In PubMedQA, however,
minority-class behavior and macro-F1 can move in a different direction from
BPB. If an autonomous agent or evaluator accepts lower BPB as sufficient
downstream evidence, it may select a model that preserves yes-collapse and
misses clinically relevant negative or uncertain evidence categories. This
does not mean BPB is useless; it means proxy metrics need downstream,
class-wise, and calibration checks before biomedical claims are made.

The context-use analysis further restricts interpretation. Strong question-only
performance suggests that PubMedQA predictions can be influenced by question
wording, label priors, or dataset artifacts. This is especially important for
medical informatics, where evidence-triage claims should depend on the
biomedical abstract, not merely on a question template. Future work should add
stronger context-ablation, retrieval, and evidence-rationale checks before
describing a system as abstract-grounded.

The calibration results also matter. A model that increases minority-class
recall may still be less reliable probabilistically. In this study, agent
auxiliary improved no-class recovery but worsened Brier and ECE relative to
random primary, while frozen BiomedBERT had strong macro-F1 but was
overconfident on the small validation split. For healthcare-facing workflows,
this separation between class behavior and reliability is not a technical
detail; it is a safety and governance issue.

The study has important limitations. PubMedQA PQA-L contains only 1000
expert-labeled examples, and the validation/test splits used here each contain
150 examples. The PubMedQA test split was opened during the audit and is not a
blind held-out confirmation. The original search was not prospectively governed
by the hypothesis-first protocol. The agent phase included only a small number
of original agent runs and was not a general benchmark of ML agents. The manual
case audit was author-adjudicated and should be treated as illustrative unless
independent reviewer agreement is added. SciFact was used only as a frozen
encoder external reference stress test. No patient-level data, clinician
evaluation, workflow deployment, or clinical decision-support evaluation was
performed.

Despite these limitations, the project provides a practical contribution for
low-resource medical informatics research. It shows how an autonomous
biomedical NLP experiment can be surrounded by claim-safety gates: locked
splits, explicit configs, test-freeze notices, repeated seeds, prediction-level
audits, full pairwise controls, context-use checks, calibration diagnostics,
manual illustrative review, AI-use disclosure, and forbidden-claim matrices.
These practices are especially important for single-author and consumer
hardware studies, where reproducibility and transparent claim boundaries must
carry more of the credibility burden.

## 5. Conclusion

In a fixed-budget PubMedQA autoresearch harness, an agent-generated auxiliary
objective produced a measurable class-behavior shift but not a generally better
biomedical QA model. Lower language-model validation BPB was an incomplete
proxy for downstream macro-F1 and minority-class behavior. Low-resource
autonomous biomedical NLP experimentation should therefore be reported as
hypothesis generation unless repeated-seed, control, context-use, calibration,
and claim-safety gates support stronger claims.

## Main Figures and Tables

Proposed main figures:

1. `outputs/figures/hypothesis_first_workflow/hypothesis_first_workflow.png`
2. `outputs/figures/proxy_metric_mismatch/proxy_metric_mismatch.png`
3. `outputs/figures/prediction_audit/confusion_heatmaps.png`
4. `outputs/figures/context_use_sanity/context_use_sanity.png`
5. `outputs/figures/calibration_sanity/calibration_sanity.png`

Proposed main tables:

1. `outputs/manuscript_tables/table1_dataset_splits.tsv`
2. `outputs/manuscript_tables/table2_repeated_seed_comparison.tsv`
3. `outputs/manuscript_tables/table7_full_pairwise_validation_audit.tsv`
4. `outputs/manuscript_tables/table13_context_use_sanity.tsv`
5. `outputs/manuscript_tables/table15_claim_safety_matrix.tsv`

Move to supplement:

- Full per-class audit table.
- Full reference baseline table.
- Full 24-case manual error audit.
- Retrospective alignment audit.
- Protocol guardrail checklist.
- SciFact stress-test details.
- Run registry and config JSONs.

## Declarations Draft

### Generative AI and AI-Assisted Technologies

During the preparation of this work, the author used GPT-5.5 Pro and related
AI-assisted tools to assist with code review, manuscript outlining, result
audit checklists, literature and code-source mapping, and language editing. The
author reviewed and edited all AI-assisted outputs, verified reported metrics
against project files, and takes full responsibility for the content of the
publication. AI tools were not used as authors and did not make final
scientific judgments.

### AI-Assisted Audit Workflow

AI-assisted tools were used as part of the local research workflow to generate
review prompts, audit checklists, and claim-safety summaries. All experimental
data, scripts, metrics, tables, and figures were produced by the
author-controlled codebase and manually inspected by the author.

### Conflicts of Interest

The author declares no competing interests.

### Funding

No external funding was received for this study.

### Data and Code Availability

All code, configuration files, run logs, prediction-level outputs, manuscript
tables, and audit artifacts will be made available in a public repository upon
submission or publication. PubMedQA and SciFact are public datasets distributed
by their respective maintainers. PubMedQA test results in this study are
post-freeze audit-only and were not used for post-freeze model selection.

## References for v0 Draft

1. IJMI aims and scope. https://www.sciencedirect.com/journal/international-journal-of-medical-informatics/about/aims-and-scope
2. IJMI guide for authors. https://www.sciencedirect.com/journal/international-journal-of-medical-informatics/publish/guide-for-authors
3. Elsevier generative AI policies. https://www.elsevier.com/about/policies-and-standards/generative-ai-policies-for-journals
4. Jin Q, Dhingra B, Liu Z, Cohen W, Lu X. PubMedQA. EMNLP-IJCNLP 2019. https://aclanthology.org/D19-1259/
5. Wadden D, Lin S, Lo K, et al. Fact or Fiction: Verifying Scientific Claims. EMNLP 2020. https://aclanthology.org/2020.emnlp-main.609/
6. Lee J, Yoon W, Kim S, et al. BioBERT. Bioinformatics 2020. https://academic.oup.com/bioinformatics/article/36/4/1234/5566506
7. Beltagy I, Lo K, Cohan A. SciBERT. EMNLP-IJCNLP 2019. https://aclanthology.org/D19-1371/
8. BiomedBERT model card. https://huggingface.co/microsoft/BiomedNLP-BiomedBERT-base-uncased-abstract-fulltext
9. Huang Q, Vora J, Liang P, Leskovec J. MLAgentBench. https://arxiv.org/abs/2310.03302
10. OpenAI. MLE-bench. https://arxiv.org/abs/2410.07095
11. Norgeot B, Quer G, Beaulieu-Jones BK, et al. MI-CLAIM. Nature Medicine 2020. https://www.nature.com/articles/s41591-020-1041-y
12. Collins GS, Moons KGM, Dhiman P, et al. TRIPOD+AI. BMJ 2024. https://www.bmj.com/content/385/bmj.q902
13. Vasey B, Nagendran M, Campbell B, et al. DECIDE-AI. Nature Medicine 2022. https://www.nature.com/articles/s41591-022-01772-9
14. Scikit-learn sparse text classification example. https://scikit-learn.org/stable/auto_examples/text/plot_document_classification_20newsgroups.html
