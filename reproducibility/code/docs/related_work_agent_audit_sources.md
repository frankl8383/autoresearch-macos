# Related Work and Code Sources for the Hypothesis-First Audit Upgrade

Date: 2026-05-05

## Purpose

This document records the external papers and codebases that informed the
hypothesis-first audit upgrade. It is not a full literature review. It is a
targeted source map for the manuscript Methods and Discussion sections.

## Autonomous ML Agents and Research Automation

| Source | What It Contributes | How It Informs This Project |
| --- | --- | --- |
| MLAgentBench | Fixed-task ML-agent evaluation, logs, tasks, baselines | Supports treating the agent as an experimental actor that needs transparent logs and controls. |
| MLE-bench | Machine-learning engineering benchmark with hidden/evaluation separation | Supports test-freeze, leakage guardrails, and no post-test method selection. |
| The AI Scientist | Automated scientific ideation, code execution, paper-like output | Supports separating agent-generated hypotheses from validated scientific claims. |
| Agent Laboratory | Agentic research workflow with literature, experimentation, and report stages | Supports builder/auditor style workflow and explicit research notes. |
| Karpathy autoresearch/nanochat | Original fixed-budget small-LM autoresearch inspiration | Supplies the local loop, but this project adds biomedical data locks and claim-safety gates. |

Relevant links:

- MLAgentBench paper: https://arxiv.org/abs/2310.03302
- MLAgentBench code: https://github.com/snap-stanford/MLAgentBench
- MLE-bench code: https://github.com/openai/mle-bench
- The AI Scientist code: https://github.com/SakanaAI/AI-Scientist
- Agent Laboratory code: https://github.com/SamuelSchmidgall/AgentLaboratory
- Karpathy autoresearch: https://github.com/karpathy/autoresearch
- Karpathy nanochat: https://github.com/karpathy/nanochat

## Biomedical NLP and Evidence QA

| Source | What It Contributes | How It Informs This Project |
| --- | --- | --- |
| PubMedQA | Yes/no/maybe biomedical research question answering over PubMed abstracts | Main task and imbalanced evidence-QA endpoint. |
| SciFact | Scientific claim verification against evidence abstracts | External stress-test reference for evidence classification. |
| BioBERT | Biomedical-domain pretraining improves biomedical text mining | Justifies biomedical pretrained reference context. |
| SciBERT | Scientific-domain pretraining improves scientific NLP | Supports domain-shift framing. |
| PubMedBERT/BiomedBERT | Biomedical-domain encoder pretrained from scratch on PubMed/PMC | Justifies frozen BiomedBERT reference baseline. |

Relevant links:

- PubMedQA: https://aclanthology.org/D19-1259/
- SciFact: https://aclanthology.org/2020.emnlp-main.609/
- BioBERT: https://pmc.ncbi.nlm.nih.gov/articles/PMC7703786/
- SciBERT: https://aclanthology.org/D19-1371/
- BiomedBERT/PubMedBERT model card: https://huggingface.co/microsoft/BiomedNLP-BiomedBERT-base-uncased-abstract-fulltext

## Experimental Rigor, Artifacts, and Calibration

| Source | What It Contributes | How It Informs This Project |
| --- | --- | --- |
| Reporting score distributions / seed variance literature | Different random seeds can change conclusions | Supports repeated seeds and single-run volatility gate. |
| Statistical significance testing in NLP | Pairwise tests and confidence intervals are needed | Supports paired bootstrap comparisons. |
| Annotation-artifact and HANS analyses | Models can exploit partial-input artifacts | Supports question-only, context-only, and shuffled-context audits. |
| Neural-network calibration literature | Accuracy and confidence reliability can diverge | Supports Brier/ECE/high-confidence wrong-rate checks. |

Relevant links:

- Annotation artifacts in NLI: https://aclanthology.org/N18-2017/
- HANS: https://aclanthology.org/P19-1334/
- Guo et al. calibration: https://proceedings.mlr.press/v70/guo17a.html
- scikit-learn calibration documentation: https://scikit-learn.org/stable/modules/calibration.html

## Reporting Implications

For IJMI/JBI-style submission, these sources support the following framing:

```text
The novelty is not that a small 5-minute model beats biomedical encoders. It
does not. The novelty is a claim-safe audit protocol for low-resource
autonomous biomedical NLP experimentation, with explicit prior knowledge,
hypothesis cards, repeated-seed gates, proxy-metric mismatch analysis,
prediction-level class audit, context-use sanity checks, and calibration
diagnostics.
```
