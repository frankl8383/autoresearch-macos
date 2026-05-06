# IJMI-Facing Transparency and ML Checklist Appendix

Date: 2026-05-06

This appendix is drafted for an IJMI-style AI/ML/NLP submission. It is a
submission-preparation checklist, not a separate result.

## Study Identity

Manuscript title:

```text
A Claim-Safety and Reproducibility Audit of Low-Resource Autonomous
Biomedical NLP: A PubMedQA Case Study
```

Study type:

```text
In silico medical informatics methods and audit study.
```

Non-clinical scope:

```text
No clinical decision-support system, patient-level data, clinician interaction,
workflow deployment, or user study was evaluated.
```

## Data

Primary dataset:

```text
PubMedQA PQA-L expert-labeled subset.
```

Primary split:

```text
train: 700 examples
validation: 150 examples
test: 150 examples
```

Important test status:

```text
PubMedQA test was opened during an early audit stage. It is treated only as a
post-freeze audit split and not as blind held-out confirmation.
```

External reference stress test:

```text
SciFact dev was used for majority, TF-IDF logistic regression, and frozen
BiomedBERT reference baselines. It does not validate the autoresearch-trained
small language model or agent intervention.
```

## Model and Baseline Families

Autoresearch model:

```text
Small causal language-model training under a fixed 5-minute Apple Silicon
budget.
```

Reference baselines:

```text
Majority baseline
TF-IDF logistic regression
Frozen BiomedBERT embedding + logistic regression
```

Non-compute-matched warning:

```text
TF-IDF and frozen BiomedBERT are included as reference baselines, not as
compute-matched competitors to the 5-minute autoresearch loop.
```

## Training and Evaluation Protocol

Main repeated-seed audit:

```text
Seven manual/random/agent configurations were evaluated on PubMedQA validation
seeds 42-46.
```

Prospective mini-run:

```text
Two pre-specified auxiliary-weight configurations, 0.02 and 0.10, were
evaluated on PubMedQA validation seeds 42-46 after experiment cards and JSON
configs were authored. PubMedQA test metrics were not used.
```

Metrics:

```text
language-model validation BPB
accuracy
macro-F1
class-wise F1
predicted label distribution
Brier score
expected calibration error
paired bootstrap confidence intervals
context-use sanity metrics
```

Calibration caveat:

```text
Brier/ECE values are sanity diagnostics. They are not clinical reliability
estimates, and probability sources differ across label-scored LMs, logistic
regression, frozen encoders, and majority baselines.
```

## Reproducibility Artifacts

Core scripts:

```text
prepare_biomed.py
eval_pubmedqa.py
train_biomed.py
prepare_scifact.py
run_config_replicates.py
analysis/
baselines/
```

Configuration directories:

```text
configs/repeated_seed_controls/
configs/prospective_hypothesis_first/
```

Core result files:

```text
results_biomed.tsv
results_repeated_controls.tsv
results_locked_replicates.tsv
outputs/run_registry.tsv
outputs/manuscript_tables/
outputs/predictions/
```

Deprecated wrapper:

```text
run_locked_replicates.py is deprecated for new manuscript evidence because
current reproduction should use explicit JSON configurations through
run_config_replicates.py.
```

## Hardware and Software Scope

Hardware:

```text
Apple Silicon / MPS is the studied low-resource hardware setting.
```

Generalization limitation:

```text
The study does not claim hardware-generalizable performance. Independent
reproduction on other environments is still needed.
```

## Bias, Leakage, and Claim-Safety Controls

Leakage control:

```text
PubMedQA test is post-freeze audit-only. New model-selection decisions use
validation or external reference data only.
```

Proxy-metric control:

```text
BPB is treated as a language-model proxy metric and audited against downstream
accuracy, macro-F1, class-wise F1, and calibration diagnostics.
```

Context-use control:

```text
TF-IDF and frozen BiomedBERT were evaluated with question+context,
question-only, context-only, and shuffled-context inputs.
```

Manual audit status:

```text
The 24-case review is single-author and author-adjudicated after AI-assisted
triage and PubMed full-abstract review. It is illustrative and not independent
expert consensus.
```

## Ethics and Governance

Ethics statement:

```text
This study used public benchmark datasets and did not involve new human
participants, patient-level records, identifiable private information,
clinician interaction, or clinical deployment. No institutional ethics approval
was sought for this in silico methods audit. Public data use lowers privacy
risk but does not remove dataset-artifact, AI-use, and claim-safety governance
obligations.
```

## Generative AI Disclosure

Writing-process disclosure:

```text
During the preparation of this work, the author used GPT-5.5 Pro by OpenAI and
OpenAI Codex to assist with code review, analysis planning, audit checklist
development, manuscript outlining, literature/source mapping, local package
assembly, and language editing. After using these tools, the author reviewed
and edited all outputs, executed the code, verified reported metrics against
project files, checked cited sources, and takes full responsibility for the
content of the manuscript. AI tools were not listed as authors and did not make
final scientific judgments.
```

Methods disclosure:

```text
GPT-5.5 Pro by OpenAI and OpenAI Codex were also used as part of the local
research workflow to generate review prompts, audit checklists, code-review
suggestions, and manuscript-structure suggestions. All experimental runs,
metric generation, code execution, case-use decisions, and final claim
decisions were controlled and verified by the human author.
```

## Author and Conflict Declarations

Author contribution:

```text
The sole author was responsible for conceptualization, methodology, software,
validation, formal analysis, investigation, data curation, visualization,
writing-original draft, writing-review and editing, project administration, and
final approval of the manuscript.
```

Conflict of interest:

```text
The author declares no competing interests.
```

Funding:

```text
This research received no specific grant from any funding agency in the public,
commercial, or not-for-profit sectors.
```

## Data and Code Availability

Data availability:

```text
This study reused public PubMedQA PQA-L and SciFact data from their original
sources. The manuscript reproducibility package at
https://github.com/frankl8383/autoresearch-macos/tree/ijmi-submission-v1,
GitHub release tag
https://github.com/frankl8383/autoresearch-macos/releases/tag/ijmi-v1.0.0-20260506,
contains processed split metadata, the run registry, per-run prediction files,
metric tables, paired bootstrap summaries, figure source data, configuration
files, experiment cards, test-freeze documentation, and AI-use/protocol audit
documents. Large local caches, virtual environments, and downloaded model
weight caches are not included because they can be regenerated from the
documented scripts and public sources.
```

Code availability:

```text
The code used for data preparation, training, repeated-seed audits, baseline
evaluation, prediction-level analysis, context-use checks, calibration
diagnostics, prospective mini-run replication, figure generation, and
manuscript table generation is available at
https://github.com/frankl8383/autoresearch-macos/tree/ijmi-submission-v1,
GitHub release tag
https://github.com/frankl8383/autoresearch-macos/releases/tag/ijmi-v1.0.0-20260506.
```
