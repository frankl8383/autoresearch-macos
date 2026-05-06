# IJMI Manuscript Draft v3

Date: 2026-05-06

Status: submission-oriented IJMI v3 manuscript draft based on the v2 cleanup
package. This version is written as a claim-safety and reproducibility audit
paper, not as a PubMedQA performance paper, clinical decision-support paper, or
agent-superiority benchmark.

## Title

A Claim-Safety and Reproducibility Audit of Low-Resource Autonomous Biomedical
NLP: A PubMedQA Case Study

## Highlights

- A fixed-budget PubMedQA autoresearch harness was audited under claim-safety gates.
- An agent-derived auxiliary objective shifted no-class behavior, not global performance.
- Language-model BPB was an incomplete proxy for minority-class PubMedQA behavior.
- Context-use, calibration, and pre-specified mini-run checks constrained stronger claims.

## Summary

**Background:** Autonomous experimentation agents can modify training code and
select candidate models using proxy metrics. In biomedical NLP, this can create
unsafe claims when single-run effects, class-prior shifts, or proxy-metric
gains are interpreted as evidence understanding or biomedical improvement.

**Objective:** To formalize and audit a claim-safety and reproducibility
workflow for low-resource autonomous biomedical NLP using PubMedQA evidence
question answering as a non-clinical case study.

**Methods:** A fixed-budget Apple Silicon autoresearch harness was adapted to a
locked PubMedQA PQA-L split. Manual, random, and agent-derived configurations
were evaluated with repeated validation seeds, class-wise metrics, paired
bootstrap intervals, language-model validation bits-per-byte, Brier/ECE sanity
diagnostics, context-use checks, TF-IDF and frozen BiomedBERT reference
baselines, and single-author, author-adjudicated illustrative case review. The
hypothesis-first protocol retrospectively graded the original evidence and was
operationally demonstrated in a validation-only pre-specified auxiliary-weight
mini-run. PubMedQA test results were treated only as post-freeze audit
artifacts.

**Results:** The agent-derived delayed class-balanced auxiliary objective
increased macro-F1 relative to the BPB-selected random primary control, mainly
through no-class recovery, defined as increased no-class F1 and predicted
no-label behavior. However, it reduced accuracy, worsened Brier/ECE
diagnostics, did not resolve the maybe class, and showed small uncertain
differences versus the strongest random/manual controls. TF-IDF and frozen
BiomedBERT achieved higher PubMedQA macro-F1 than the small autoresearch model.
Question-only baselines were unexpectedly strong. The mini-run completed all 10
validation runs and was consistent with the pre-specified trade-off pattern
without producing a globally better model.

**Conclusions:** In this case study, one agent-derived candidate objective
yielded a plausible but claim-limited training hypothesis, not validated
biomedical improvement. Low-resource autonomous biomedical NLP experiments
should be reported as hypothesis generation unless repeated-seed, control,
proxy-metric, context-use, calibration, and claim-safety gates support stronger
claims.

## Keywords

Medical informatics; biomedical natural language processing; autonomous machine
learning; PubMedQA; reproducibility; model audit; evidence question answering;
calibration.

## 1. Introduction

Biomedical NLP systems are often shaped by iterative experimentation: code is
modified, candidate configurations are selected, and downstream claims are
written around the metrics that appear to improve. As language-model agents
begin to participate in this loop, the informatics risk is no longer limited to
whether a score increases. The more important question is whether the resulting
scientific claim is safe: whether proxy metrics, single-run effects, class
imbalance, calibration, context artifacts, and test-set use have been audited
before biomedical improvement is reported. This problem is adjacent to
healthcare AI transparency concerns emphasized by medical AI reporting
frameworks and journal policies, even when no clinical deployment is attempted
[1-3,11-14].

PubMedQA is a useful non-clinical stress-test for this question. It asks models
to answer yes, no, or maybe to biomedical research questions using PubMed
abstracts and includes a small expert-labeled subset that is imbalanced and has
a rare maybe class [4]. These properties make it suitable for evaluating how
autonomous experimentation behaves under low-resource constraints. They also
make overinterpretation easy. A model can improve a macro-F1 score by changing
class priors rather than by improving abstract-grounded evidence reasoning, and
a language-model proxy metric may not select the configuration that behaves
best on minority labels.

The broader literature gives two relevant warnings. First, biomedical and
scientific language models such as BioBERT, SciBERT, and PubMedBERT/BiomedBERT
show that domain-specific text modeling can matter substantially for biomedical
NLP [6-8]. Cheap traditional baselines and frozen biomedical encoders therefore
remain necessary controls before a small autoresearch model is interpreted as
useful. Second, autonomous ML benchmarks such as MLAgentBench and MLE-bench
show growing interest in agents that conduct machine-learning experiments, but
they also underscore the need for explicit tasks, reproducible evaluation, and
careful claims about agent success [9,10]. A single biomedical case audit is
not an algorithm-level benchmark of agents versus random search.

This study formalizes and audits a low-resource PubMedQA autoresearch harness
as a medical informatics claim-safety case study. It does not propose a
state-of-the-art PubMedQA model or evaluate clinical decision support. Its
contribution is a reproducibility workflow for deciding which claims are safe
after autonomous biomedical NLP experimentation: locked data and evaluation,
repeated-seed comparisons, full pairwise controls, prediction-level audits,
context-use checks, calibration diagnostics, author-adjudicated case review,
AI-use disclosure, and explicit boundaries around forbidden claims.

## 2. Methods

### 2.1 Study Design and Claim-Safety Boundary

This was an in silico medical informatics methods and audit study. It did not
involve patient-level data, clinician interaction, healthcare deployment, or
clinical decision-support evaluation. The object of evaluation was the
autonomous experimentation workflow and the safety of claims made from its
outputs, not a deployable biomedical QA system.

The initial manual, random, and agent-assisted search runs were performed
before the hypothesis-first protocol was formalized. The protocol therefore
retrospectively grades the existing evidence and prospectively constrains
future runs. No numeric result was changed by this protocol upgrade. Future
runs must create experiment cards before execution and specify expected
benefits, expected harms, and pass/fail gates before model selection.

### 2.2 Data Sources and Split Governance

The primary dataset was PubMedQA PQA-L [4]. It was split into 700 training,
150 validation, and 150 test examples. The validation split contained 83 yes,
51 no, and 16 maybe examples; the test split contained 83 yes, 50 no, and 17
maybe examples. The yes-majority baseline achieved 0.5533 accuracy and 0.2375
macro-F1 on both validation and test. The PubMedQA test split was opened during
an early audit stage; it is therefore treated only as a post-freeze audit split,
not as an untouched blind test.

SciFact was used as a reference stress test for related scientific
evidence-classification behavior [5]. The current SciFact analysis included
majority, TF-IDF logistic regression, and frozen BiomedBERT baselines. It does
not test the autoresearch-trained small language model and does not validate
the PubMedQA agent intervention.

### 2.3 Autoresearch Harness and Comparators

The autoresearch loop was adapted into a biomedical harness that reads locked
PubMedQA-derived token streams and reports language-model validation
bits-per-byte (BPB) plus PubMedQA label-scoring metrics. Runs used a fixed
5-minute Apple Silicon budget. This budget is a low-resource stress-test
constraint rather than an estimate of the best possible biomedical model.

Seven manual, random, and agent configurations were evaluated across seeds
42-46. The key agent-derived candidate was a delayed weak class-balanced
answer-label auxiliary objective. The primary random control was the
BPB-selected five-layer backbone without the auxiliary objective. Additional
controls included random accuracy-best, random Brier-best, random macro-F1-best,
manual baseline, and manual warmup configurations. Current manuscript-facing
reproduction uses explicit JSON configurations through `run_config_replicates.py`.
The older locked-replicate wrapper is retained only as historical provenance
because it does not explicitly load the current agent auxiliary configuration.

### 2.4 Metrics and Audit Procedures

PubMedQA was evaluated by label scoring over yes, no, and maybe. Metrics
included BPB on the locked language-model validation stream, accuracy,
macro-F1, class-wise F1, predicted-label distribution, Brier score, expected
calibration error (ECE), and paired bootstrap confidence intervals. Brier and
ECE were interpreted as calibration sanity diagnostics rather than clinical
reliability estimates because probability sources differ across model families.

TF-IDF logistic regression and frozen BiomedBERT embeddings with logistic
regression were included as reference baselines, not as compute-matched
competitors. Context-use checks compared question+context, question-only,
context-only, and shuffled-context inputs for the reference baselines.
Twenty-four PubMedQA validation cases were reviewed as single-author,
author-adjudicated illustrative examples after AI-assisted triage and PubMed
full-abstract review. These cases illustrate prediction behavior and label
ambiguity; they are not independent expert consensus.

### 2.5 Pre-Specified Mini-Run and Provenance

After the protocol was formalized, one validation-only pre-specified mini-run
was performed to demonstrate operational feasibility. Before execution, two
experiment cards and explicit JSON configurations were written for the
random-primary backbone with delayed class-balanced auxiliary weights of 0.02
and 0.10. Each setting was evaluated on PubMedQA validation seeds 42-46 only.
No PubMedQA test command was used. The protocol, configuration files, and
experiment cards preceded the run outputs according to local file timestamps
and run-registry order; this was not externally registered.

### 2.6 AI-Assisted Workflow Disclosure

GPT-5.5 Pro by OpenAI and OpenAI Codex were used in the local research workflow
to assist with code review, analysis planning, audit checklist development,
manuscript outlining, literature and code-source mapping, local package
assembly, and language editing. All experimental runs, metric generation, code
execution, case-use decisions, and final claim decisions were controlled and
verified by the human author.

## 3. Results

### 3.1 Claim-Safety Framework Outputs

The audit upgrade produced a 24-item claim-safety matrix, a 12-item guardrail
checklist, and a run registry. The rebuilt registry contained 85 data rows,
including 10 validation-only prospective mini-run rows with `opened_test=false`
and `selection_stage=prospective_validation_demo`. The claim matrix restricted
the main performance statement to no-class recovery or class-behavior shift
relative to the BPB-selected random primary control in the locked PubMedQA
validation audit. It forbids agent-superiority claims, clinical utility claims,
blind-test confirmation claims, sufficient-BPB-proxy claims, grounded-reasoning
claims, and independent expert-review claims unless additional evidence is
added.

### 3.2 Repeated-Seed PubMedQA Validation Audit

Across five validation seeds, the BPB-selected random primary configuration had
the best BPB among the key autoresearch controls (mean 2.1403), with accuracy
0.5547, macro-F1 0.2573, and Brier 0.5651. The agent auxiliary configuration
had worse BPB (2.3770), lower accuracy (0.4960), and worse Brier (0.6532), but
higher macro-F1 (0.3291). This was a metric trade-off rather than global
improvement.

Paired bootstrap analysis clarified the claim boundary. Agent auxiliary
exceeded random primary by +0.0718 macro-F1 (95% CI +0.0316 to +0.1090), largely
through F1-no improvement (+0.2925, 95% CI +0.2025 to +0.3716). However, the
same comparison showed lower accuracy (-0.0587, 95% CI -0.1187 to +0.0013) and
worse Brier (+0.0881, 95% CI +0.0488 to +0.1286, where positive is worse for
agent auxiliary). The agent's macro-F1 difference versus random macro-F1-best
was small and uncertain (+0.0179, 95% CI -0.0207 to +0.0549), as was its
difference versus the manual baseline (+0.0186, 95% CI -0.0187 to +0.0563).

### 3.3 Prediction-Level Class Behavior

Prediction-level auditing showed that the agent-derived objective changed label
behavior. Random primary predicted yes for 97.6% of validation predictions and
had F1-no 0.0622. Agent auxiliary reduced the predicted yes fraction to 66.8%,
increased the predicted no fraction to 30.1%, and reached F1-no 0.3548. This
improved macro-F1 relative to the BPB-selected random primary control but also
reduced yes recall and left the maybe class nearly unresolved (F1-maybe
0.0167). The author-adjudicated cases were consistent with this interpretation:
some no-labeled examples with negative, no-effect, or limited-utility
conclusions were corrected away from yes-collapse, while clear yes-labeled
examples were sometimes overcorrected toward no or maybe.

### 3.4 Reference Baselines and SciFact Stress Test

Reference baselines prevented overstatement of the small autoresearch model. On
PubMedQA validation, TF-IDF logistic regression achieved macro-F1 0.3771 and
frozen BiomedBERT achieved macro-F1 0.4365, both above the agent auxiliary
configuration. Frozen BiomedBERT also achieved higher no-class F1 (0.5357) than
agent auxiliary (0.3548). These results place the autoresearch model as an
object of audit rather than as a competitive biomedical QA system.

On SciFact dev, majority achieved macro-F1 0.1929. TF-IDF logistic regression
achieved macro-F1 0.4264 and frozen BiomedBERT achieved macro-F1 0.4381. This
supports the use of external reference stress testing for audit vocabulary in a
related evidence-classification task, while not testing or validating the
PubMedQA autoresearch model.

### 3.5 Proxy-Metric Mismatch, Context Use, and Calibration

Language-model validation BPB was an incomplete proxy for PubMedQA class
behavior. The random primary control had better BPB and Brier than agent
auxiliary but lower macro-F1. Conversely, the macro-F1-favored agent auxiliary
had worse BPB. This does not show that BPB is generally invalid; it shows that
in this low-resource PubMedQA audit, BPB was insufficient for selecting
configurations that improve minority-class macro-F1.

Context-use checks further limited abstract-grounding claims. For TF-IDF,
question-only macro-F1 was 0.3925, slightly higher than question+context
macro-F1 at 0.3886. For frozen BiomedBERT, question-only macro-F1 was 0.4441,
again slightly higher than question+context macro-F1 at 0.4365. Shuffled context
reduced performance, but strong question-only baselines show that PubMedQA
behavior can reflect question artifacts or label priors in addition to abstract
use.

Calibration diagnostics told a different story from macro-F1. Random primary
had Brier 0.5651 and ECE 0.0321. Agent auxiliary had Brier 0.6532 and ECE
0.1614, indicating worse calibration diagnostics despite no-class recovery.
Frozen BiomedBERT had the strongest PubMedQA macro-F1 but appeared
overconfident on this small validation split (ECE 0.3559 and high-confidence
wrong-rate 0.3200). These diagnostics should not be interpreted as clinical
reliability estimates.

### 3.6 Pre-Specified Validation-Only Mini-Run

The pre-specified mini-run completed all 10 planned validation runs. Auxiliary
weight 0.02 had mean BPB 2.0018, accuracy 0.4613, macro-F1 0.3202, Brier
0.6437, and F1-no 0.3913 across five seeds. Auxiliary weight 0.10 had BPB
2.2813, accuracy 0.4640, macro-F1 0.3154, Brier 0.6671, and F1-no 0.2948. The
mini-run demonstrated that the protocol could be used locally to specify
expected benefits, harms, and validation-only gates before execution. It did
not produce a globally better model and did not use PubMedQA test metrics.

## 4. Discussion

This case study illustrates why autonomous biomedical NLP experimentation
needs audit guardrails before model-selection outputs become biomedical
claims. The agent-derived auxiliary objective yielded a plausible training
hypothesis: delayed class-balanced supervision shifted predictions away from
yes-collapse and increased no-class recovery relative to the BPB-selected
random primary control. This finding is informative only within a narrow claim
boundary. It came with lower accuracy, worse Brier/ECE diagnostics, almost no
maybe-class recovery, and no advantage over TF-IDF or frozen BiomedBERT
reference baselines. The result is therefore best interpreted as a
class-behavior intervention and audit case, not as a superior biomedical QA
model.

The most important methodological finding is the proxy-metric mismatch. BPB is
natural for language-model training and useful for monitoring the token stream
objective, but it was insufficient for selecting a configuration with better
minority-class macro-F1 in this low-resource PubMedQA audit. If an autonomous
workflow accepts lower proxy loss as sufficient downstream evidence, it may
prefer configurations that preserve majority-label behavior and miss no or
maybe categories. The practical implication is not to discard BPB, but to place
it behind downstream class-wise, paired, and calibration gates before any
biomedical improvement claim is made.

The context-use and calibration checks further constrain interpretation. Strong
question-only performance indicates that PubMedQA behavior can be influenced by
question wording or label priors; this limits abstract-grounded reasoning
claims without invalidating PubMedQA as a stress-test dataset. Calibration
diagnostics showed another trade-off: the agent auxiliary improved no-class F1
relative to random primary, but worsened Brier and ECE. For future
healthcare-facing adaptations of similar workflows, this separation between
minority-class recovery and probabilistic reliability would be a governance
concern, not a minor reporting detail.

The study also highlights the difference between agent-generated hypotheses and
agent-proven improvements. The agent phase was small, occurred after earlier
manual/random exploration, and did not share an identical search space with
random search. It should therefore not be read as a fair algorithm-level
benchmark of agent versus random or manual search. Its value was to produce a
mechanistically interpretable candidate objective whose effects could then be
audited with repeated seeds, pairwise comparisons, reference baselines,
prediction artifacts, and a pre-specified validation-only mini-run.

This study has several limitations. PQA-L is small, with 150 validation and 150
test examples; the maybe class has very limited support. The PubMedQA test
split was opened during the audit and is not a blind held-out confirmation.
The original search was not prospectively governed by the hypothesis-first
protocol, although the later auxiliary-weight mini-run demonstrated
pre-specified validation-only use. The manual case review was single-author,
author-adjudicated, and AI-assisted. Probability sources differ across
label-scored LMs, logistic regression, frozen encoders, and majority baselines,
so calibration metrics are sanity diagnostics only. SciFact was a reference
stress test, not a test of autoresearch-model generalization. Apple
Silicon/MPS is the studied low-resource hardware setting, and independent
reproduction on other environments remains needed.

Despite these limitations, the project provides a preliminary audit template
for low-resource medical informatics experimentation. Locked splits, explicit
configuration files, run registries, test-freeze notices, repeated seeds,
prediction-level outputs, full pairwise controls, context-use checks,
calibration diagnostics, AI-use disclosure, and forbidden-claim matrices can
make autonomous biomedical NLP experiments more transparent and less prone to
unsafe improvement claims.

## 5. Conclusions

This study set out to audit the claims made from a fixed-budget PubMedQA
autoresearch harness. One agent-derived auxiliary objective produced measurable
no-class recovery relative to the BPB-selected random primary control, but not
a generally better biomedical QA model. Lower validation BPB was an incomplete
proxy for downstream macro-F1 and minority-class behavior. Low-resource
autonomous biomedical NLP should therefore be reported as hypothesis
generation unless repeated-seed, control, proxy-metric, context-use,
calibration, and claim-safety gates support stronger claims.

## Main Tables

**Table 1. Dataset splits and majority baselines.** Source:
`outputs/ijmi_submission_tables/table1_dataset_splits_compact.tsv`.

**Table 2. Repeated-seed PubMedQA validation audit.** Source:
`outputs/ijmi_submission_tables/table2_repeated_seed_validation_compact.tsv`.

**Table 3. Key paired validation audit.** Source:
`outputs/ijmi_submission_tables/table3_key_pairwise_validation_audit.tsv`.
This compact table includes agent auxiliary versus random primary, random
macro-F1-best, manual baseline, TF-IDF LR, and frozen BiomedBERT for macro-F1,
F1-no, accuracy, and Brier. The full pairwise table remains supplementary.

**Table 4. Reference baselines, context-use checks, and calibration sanity.**
Source:
`outputs/ijmi_submission_tables/table4_reference_context_calibration_compact.tsv`.

**Table 5. Compressed claim-safety matrix.** Source:
`outputs/ijmi_submission_tables/table5_compressed_claim_safety_matrix.tsv`.
The full 24-item matrix remains supplementary.

## Main Figures

**Figure 1. Claim-safety audit workflow.** Source:
`outputs/figures/hypothesis_first_workflow/hypothesis_first_workflow.png`.
Caption should state that the workflow retrospectively grades the original
search and was operationally demonstrated in a validation-only pre-specified
mini-run.

**Figure 2. Proxy-metric mismatch.** Source:
`outputs/figures/proxy_metric_mismatch/proxy_metric_mismatch.png`. Caption
should state that this is a descriptive case-study audit, not evidence that BPB
is generally invalid.

**Figure 3. Full pairwise forest plot.** Source:
`outputs/figures/full_pairwise_forest/full_pairwise_forest.png`. Caption should
state that positive Brier differences are worse for agent auxiliary.

**Figure 4. Prediction-level class behavior.** Sources:
`outputs/figures/ijmi_main/figure4_prediction_distribution_confusion.png`
with PDF and SVG exports in the same directory. Caption should define the
shift as prediction-label behavior relative to the random primary control, not
evidence of improved biomedical reasoning.

**Figure 5. Context-use and calibration sanity diagnostics.** Sources:
`outputs/figures/ijmi_main/figure5_context_calibration_sanity.png` with PDF
and SVG exports in the same directory. Caption should state that question-only
performance limits abstract-grounding claims and that Brier/ECE are validation
sanity diagnostics only.

## Supplementary Material Plan

Supplementary material should include the full 24-item claim matrix, full
pairwise validation audit, full per-class audit, run registry, prospective
experiment cards, prospective mini-run table, PubMedQA audit-only test results,
24-case illustrative review, full abstract adjudication, SciFact stress-test
details, calibration reliability bins, configuration JSON files, analysis
scripts, test-freeze notice, deprecated-runner notice, AI-use prompts, and the
IJMI-facing transparency appendix.

## Declarations

**Declaration of generative AI and AI-assisted technologies in the writing
process:** During the preparation of this work, the author used GPT-5.5 Pro by
OpenAI and OpenAI Codex to assist with code review, analysis planning, audit
checklist development, manuscript outlining, literature and code-source
mapping, local package assembly, and language editing. The author reviewed and
edited all AI-assisted outputs, executed the code, verified reported metrics
against project files, checked cited sources, and takes full responsibility for
the content of the publication. AI tools were not used as authors and did not
make final scientific judgments.

**Author contribution:** The sole author was responsible for conceptualization,
methodology, software, validation, formal analysis, investigation, data
curation, visualization, writing-original draft, writing-review and editing,
project administration, and final approval of the manuscript.

**Conflict of interest:** The author declares no competing interests.

**Funding:** This research received no specific grant from any funding agency
in the public, commercial, or not-for-profit sectors.

**Ethics statement:** This study used public benchmark datasets and did not
involve new human participants, patient-level records, identifiable private
information, clinician interaction, or clinical deployment. No institutional
ethics approval was sought for this in silico methods audit. Public data use
lowers privacy risk but does not remove dataset-artifact, AI-use, and
claim-safety governance obligations.

**Data availability:** This study reused public PubMedQA PQA-L and SciFact
data from their original sources. The manuscript reproducibility package at
[https://github.com/frankl8383/autoresearch-macos/tree/ijmi-submission-v1](https://github.com/frankl8383/autoresearch-macos/tree/ijmi-submission-v1),
GitHub release tag
[ijmi-v1.0.0-20260506](https://github.com/frankl8383/autoresearch-macos/releases/tag/ijmi-v1.0.0-20260506),
contains
processed split metadata, the run registry, per-run prediction files, metric
tables, paired bootstrap summaries, figure source data, configuration files,
experiment cards, test-freeze documentation, and AI-use/protocol audit
documents. Large local caches, virtual environments, and downloaded model
weight caches are not included because they can be regenerated from the
documented scripts and public sources.

**Code availability:** The code used for data preparation, training,
repeated-seed audits, baseline evaluation, prediction-level analysis,
context-use checks, calibration diagnostics, prospective mini-run replication,
figure generation, and manuscript table generation is available at
[https://github.com/frankl8383/autoresearch-macos/tree/ijmi-submission-v1](https://github.com/frankl8383/autoresearch-macos/tree/ijmi-submission-v1),
GitHub release tag
[ijmi-v1.0.0-20260506](https://github.com/frankl8383/autoresearch-macos/releases/tag/ijmi-v1.0.0-20260506).

## References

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
