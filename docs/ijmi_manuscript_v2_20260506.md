# IJMI Manuscript Draft v2

Date: 2026-05-06

Status: IJMI-style v2 candidate after GPT-5.5 Pro v2 review. This version
further downgrades workflow-overclaim wording, clarifies the pre-specified
prospective mini-run, adds submission-facing declaration language, and keeps
PubMedQA test results as audit-only.

## Title

A Claim-Safety and Reproducibility Audit of Low-Resource Autonomous
Biomedical NLP Experimentation: A PubMedQA Evidence-QA Case Study

## Highlights

- We retrospectively formalized a low-resource biomedical NLP claim-safety audit.
- An agent-generated auxiliary objective shifted class behavior, not global performance.
- Lower validation BPB was an incomplete proxy for PubMedQA macro-F1.
- Question-only and calibration checks limited evidence-reasoning claims.
- Claim-safety gates constrained reporting of agent-generated hypotheses.

## Abstract

Autonomous experimentation agents can modify training code and select candidate
models using proxy metrics. In biomedical NLP, this can create unsafe claims
when single-run effects, class-prior shifts, or proxy-metric gains are
interpreted as evidence understanding or biomedical improvement. We
retrospectively formalized and audited a claim-safety and reproducibility
workflow for low-resource autonomous biomedical NLP experimentation using
PubMedQA evidence question answering as a non-clinical case study.

A fixed-budget Apple Silicon autoresearch harness was adapted to a locked
PubMedQA PQA-L split. Manual, random, and agent-generated configurations were
evaluated with repeated validation seeds, class-wise metrics, paired bootstrap
intervals, language-model validation BPB, Brier/ECE sanity diagnostics,
context-use checks, TF-IDF and frozen BiomedBERT reference baselines, and
single-author, author-adjudicated illustrative case review. The
hypothesis-first protocol was
retrospectively applied to the original evidence and operationally demonstrated
in a validation-only pre-specified auxiliary-weight mini-run. PubMedQA test
results were treated only as post-freeze audit artifacts.

Across five validation seeds, the agent-generated delayed class-balanced
auxiliary objective increased macro-F1 relative to the BPB-selected random
primary control, mainly through no-class recovery, defined as increased
no-class F1 and predicted no-label behavior. However, it reduced accuracy,
worsened Brier/ECE diagnostics, did not resolve the maybe class, and
showed small uncertain differences versus the strongest random/manual controls.
TF-IDF and frozen BiomedBERT achieved higher PubMedQA macro-F1 than the small
autoresearch model. Question-only baselines were unexpectedly strong, limiting
abstract-grounding claims. The prospective mini-run completed all 10 validation
runs and was consistent with the pre-specified class-behavior/calibration
trade-off pattern without producing a globally better model.

In this case study, one agent-derived candidate objective yielded a plausible
but claim-limited training hypothesis, not validated biomedical improvement.
Low-resource autonomous biomedical NLP experiments should be reported as
hypothesis generation unless repeated-seed, control, proxy-metric, context-use,
calibration, and claim-safety gates support stronger claims.

## Keywords

Medical informatics; biomedical natural language processing; autonomous
machine learning; PubMedQA; reproducibility; model audit; evidence question
answering; calibration.

## 1. Introduction

Future biomedical evidence-screening and literature-triage tools may be shaped by
iterative NLP experimentation. When experimental iteration is delegated to
autonomous code-modifying agents, the informatics risk is not only whether a
model score improves, but whether the resulting scientific claim is safe:
whether proxy metrics, single-run effects, class imbalance, calibration, and
context artifacts have been audited before biomedical improvement is reported.
This question matters even when no clinical deployment is attempted, because
unsafe experimental claims can influence downstream tool design, literature
screening assumptions, and trust in automated biomedical NLP workflows.

PubMedQA provides a useful stress-test setting. It asks models to answer yes,
no, or maybe to biomedical research questions using PubMed abstracts. The
expert-labeled subset is small and imbalanced, with a rare maybe class. These
features make it suitable for stress-testing claim-safety controls under
low-resource constraints. PubMedQA is not, however, a clinical workflow
evaluation, and high PubMedQA scores alone should not be interpreted as
clinical decision-support performance or abstract-grounded biomedical
reasoning.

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

After the protocol was formalized, one pre-specified validation-only mini-run
was performed to demonstrate feasibility. Before execution, two experiment
cards and explicit JSON configurations were written for the random-primary
backbone with delayed class-balanced auxiliary weights of 0.02 and 0.10. Each
setting was evaluated on PubMedQA validation seeds 42-46 only; PubMedQA test
metrics were not used. The protocol, configuration files, and experiment cards
preceded the run outputs according to local file timestamps and run-registry
order; this was not externally registered.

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

Twenty-four selected PubMedQA validation cases were single-author,
author-adjudicated illustrative case examples after AI-assisted triage and
PubMed full-abstract review. They are not independent expert consensus unless
a second human reviewer is added.

GPT-5.5 Pro by OpenAI and OpenAI Codex were used as part of the local research
workflow to generate review prompts, audit checklists, code-review suggestions,
manuscript-structure suggestions, and language-editing alternatives. All
experimental runs, metric generation, code execution, case-use decisions, and
final claim decisions were controlled and verified by the human author.

## 3. Results

### 3.1 Audit Framework Outputs

The hypothesis-first upgrade produced a 24-item claim-safety matrix and a
12-item guardrail checklist. The matrix restricted the main performance claim
to no-class recovery or class-behavior shift relative to the BPB-selected
random primary control in the locked PubMedQA validation audit. Forbidden
claims include agent superiority over random/manual search, improved
calibration, sufficient BPB proxy validity, abstract-grounded reasoning,
SciFact validation of the autoresearch model, clinical usefulness, prospective
governance of the original search, blind test confirmation, fixed-budget
best-model claims, hardware generalization, and guaranteed reproducibility from
open artifacts alone.

### 3.2 Repeated-Seed PubMedQA Validation Audit

Across five validation seeds, the BPB-selected random primary configuration
had the best language-model validation BPB among the key autoresearch controls
(mean 2.1403), with accuracy 0.5547, macro-F1 0.2573, and Brier 0.5651. The
agent auxiliary configuration had worse BPB (2.3770), lower accuracy (0.4960),
and worse Brier (0.6532), but higher macro-F1 (0.3291). This is a trade-off,
not global improvement.

Agent auxiliary exceeded random primary by +0.0718 macro-F1 (95% bootstrap CI
+0.0316 to +0.1090), largely through no-class recovery, defined here as
higher no-class F1 and increased no-class predictions. However, its macro-F1
advantage over the random macro-F1-best control was only +0.0179 and the
interval crossed zero. The difference versus manual baseline was similarly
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
achieved macro-F1 0.4264 and frozen BiomedBERT achieved 0.4381. This shows
that the same audit vocabulary can be applied to a related
evidence-classification reference task, while not validating the autoresearch
small language model.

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
Frozen BiomedBERT had the strongest PubMedQA macro-F1 but appeared
overconfident on this small validation split. These results are sanity
diagnostics, not clinical reliability estimates.

### 3.7 Pre-Specified Hypothesis-First Mini-Run

The validation-only pre-specified mini-run completed all 10 planned runs. The
auxiliary-weight 0.02 setting had mean BPB 2.0018, accuracy 0.4613,
macro-F1 0.3202, Brier 0.6437, and F1-no 0.3913 across five seeds. The
auxiliary-weight 0.10 setting had worse BPB (2.2813), similar accuracy
(0.4640), macro-F1 0.3154, Brier 0.6671, and F1-no 0.2948. These results
demonstrate that the protocol was operationally usable in a local,
non-externally-registered validation-only demonstration for pre-specifying
expected benefits, harms, and gates before execution. They were also
consistent with the main audit finding:
auxiliary class balancing can shift no-class behavior while preserving or
worsening accuracy and calibration trade-offs.

## 4. Discussion

This study illustrates why autonomous biomedical NLP experimentation needs audit
guardrails before model-selection outputs become scientific claims. The agent
yielded a plausible training hypothesis: a delayed class-balanced auxiliary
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
configuration that preserves yes-collapse and misses minority labels that would
matter in downstream literature-triage use cases. Proxy metrics need downstream,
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

Despite these limitations, the project provides a preliminary case-study-derived audit
template for low-resource medical informatics research. The combination of
locked splits, explicit configs, test-freeze notices, repeated seeds,
prediction-level audits, full pairwise controls, context-use checks,
calibration diagnostics, AI-use disclosure, and forbidden-claim matrices can
make autonomous biomedical NLP experiments more transparent and less prone to
unsafe improvement claims.

## 5. Conclusion

In a fixed-budget PubMedQA autoresearch harness, an agent-generated auxiliary
objective produced a measurable no-class recovery shift relative to the
BPB-selected random primary control, but not a generally better biomedical QA
model. Lower validation BPB was an incomplete proxy for downstream macro-F1
and minority-class behavior. Low-resource autonomous biomedical NLP
experimentation should be reported as hypothesis generation unless
repeated-seed, control, context-use, calibration, and claim-safety gates
support stronger claims.

## Main Figure and Table Plan

Main figures:

1. Claim-safety audit workflow, with retrospective/pre-specified caption.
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

During the preparation of this work, the author used GPT-5.5 Pro by OpenAI and
OpenAI Codex to assist with code review, analysis planning, audit checklist
development, manuscript outlining, literature and code-source mapping, local
package assembly, and language editing. The author reviewed and edited all
AI-assisted outputs, executed the code, verified reported metrics against
project files, checked cited sources, and takes full responsibility for the
content of the publication. AI tools were not used as authors and did not make
final scientific judgments.

## Additional Declarations Draft

Author contribution: The sole author was responsible for conceptualization,
methodology, software, validation, formal analysis, investigation, data
curation, visualization, writing-original draft, writing-review and editing,
project administration, and final approval of the manuscript.

Conflict of interest: The author declares no competing interests.

Funding: This research received no specific grant from any funding agency in
the public, commercial, or not-for-profit sectors.

Ethics statement: This study used public benchmark datasets and did not involve
new human participants, patient-level records, identifiable private
information, clinician interaction, or clinical deployment. No institutional
ethics approval was sought for this in silico methods audit. Public data use
lowers privacy risk but does not remove the need for dataset-artifact, AI-use,
and claim-safety governance.

Data availability: PubMedQA and SciFact are publicly available from their
original sources. Processed split metadata, prediction files, metric tables,
configuration files, and analysis scripts are available at [repository URL],
release [tag/DOI to be filled before submission]. Large local caches, virtual
environments, and downloaded model-weight caches are not included.

Code availability: The code used for data preparation, training,
repeated-seed audits, baseline evaluation, prediction-level analysis,
context-use checks, calibration diagnostics, prospective mini-run replication,
and manuscript table generation is available at [repository URL], release
[tag/DOI to be filled before submission].

## References for v2 Draft

1. International Journal of Medical Informatics. Guide for authors [Internet].
   Elsevier; 2026 [cited 2026 May 6]. Available from:
   https://www.sciencedirect.com/journal/international-journal-of-medical-informatics/publish/guide-for-authors

2. International Journal of Medical Informatics. Aims and scope [Internet].
   Elsevier; 2026 [cited 2026 May 6]. Available from:
   https://www.sciencedirect.com/journal/international-journal-of-medical-informatics/about/aims-and-scope

3. Elsevier. Generative AI policies for journals [Internet]. Elsevier; 2026
   [cited 2026 May 6]. Available from:
   https://www.elsevier.com/about/policies-and-standards/generative-ai-policies-for-journals

4. Jin Q, Dhingra B, Liu Z, Cohen W, Lu X. PubMedQA: A dataset for biomedical
   research question answering. In: Proceedings of the 2019 Conference on
   Empirical Methods in Natural Language Processing and the 9th International
   Joint Conference on Natural Language Processing. Hong Kong, China:
   Association for Computational Linguistics; 2019. p. 2567-77.
   doi:10.18653/v1/D19-1259.

5. Wadden D, Lin S, Lo K, Wang LL, van Zuylen M, Cohan A, et al. Fact or
   fiction: Verifying scientific claims. In: Proceedings of the 2020 Conference
   on Empirical Methods in Natural Language Processing. Online: Association
   for Computational Linguistics; 2020. p. 7534-50.
   doi:10.18653/v1/2020.emnlp-main.609.

6. Lee J, Yoon W, Kim S, Kim D, Kim S, So CH, et al. BioBERT: a pre-trained
   biomedical language representation model for biomedical text mining.
   Bioinformatics. 2020;36(4):1234-40. doi:10.1093/bioinformatics/btz682.

7. Beltagy I, Lo K, Cohan A. SciBERT: A pretrained language model for
   scientific text. In: Proceedings of the 2019 Conference on Empirical Methods
   in Natural Language Processing and the 9th International Joint Conference on
   Natural Language Processing. Hong Kong, China: Association for Computational
   Linguistics; 2019. p. 3615-20. doi:10.18653/v1/D19-1371.

8. Gu Y, Tinn R, Cheng H, Lucas M, Usuyama N, Liu X, et al.
   Domain-specific language model pretraining for biomedical natural language
   processing. ACM Trans Comput Healthc. 2021;3(1):1-23. doi:10.1145/3458754.

9. Huang Q, Vora J, Liang P, Leskovec J. MLAgentBench: Evaluating language
   agents on machine learning experimentation. In: Proceedings of the 41st
   International Conference on Machine Learning. Proceedings of Machine
   Learning Research. 2024;235:20271-309.

10. Chan JS, Chowdhury N, Jaffe O, Aung J, Sherburn D, Mays E, et al.
    MLE-bench: Evaluating machine learning agents on machine learning
    engineering. arXiv:2410.07095 [Preprint]. 2024.

11. Norgeot B, Quer G, Beaulieu-Jones BK, Torkamani A, Dias R, Gianfrancesco M,
    et al. Minimum information about clinical artificial intelligence modeling:
    the MI-CLAIM checklist. Nat Med. 2020;26(9):1320-4.
    doi:10.1038/s41591-020-1041-y.

12. Mongan J, Moy L, Kahn CE Jr. Checklist for artificial intelligence in
    medical imaging (CLAIM): A guide for authors and reviewers. Radiol Artif
    Intell. 2020;2(2):e200029. doi:10.1148/ryai.2020200029.

13. Collins GS, Dhiman P, Navarro CLA, Ma J, Hooft L, Reitsma JB, et al.
    TRIPOD+AI statement: Updated guidance for reporting clinical prediction
    models that use regression or machine learning methods. BMJ.
    2024;385:e078378. doi:10.1136/bmj-2023-078378.

14. Vasey B, Nagendran M, Campbell B, Clifton DA, Collins GS, Denaxas S, et al.
    Reporting guideline for the early-stage clinical evaluation of decision
    support systems driven by artificial intelligence: DECIDE-AI. Nat Med.
    2022;28(5):924-33. doi:10.1038/s41591-022-01772-9.
