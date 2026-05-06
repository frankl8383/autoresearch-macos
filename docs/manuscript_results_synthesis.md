# Manuscript Results Synthesis

Date: 2026-05-04

## Purpose

This document consolidates the current PubMedQA autoresearch audit,
traditional baselines, frozen BiomedBERT reference baseline, and SciFact
external stress testing into a manuscript-ready result narrative.

The paper should still be framed as:

```text
A reproducibility and proxy-metric audit of low-resource autonomous biomedical
language-model experimentation, not a biomedical QA performance paper.
```

## Sources and Implementation References

- PubMedQA task and benchmark context:
  https://aclanthology.org/D19-1259/
- PubMedQA official repository:
  https://github.com/pubmedqa/pubmedqa
- SciFact paper:
  https://aclanthology.org/2020.emnlp-main.609/
- SciFact official repository and data format:
  https://github.com/allenai/scifact
- BiomedBERT/PubMedBERT model card:
  https://huggingface.co/microsoft/BiomedNLP-BiomedBERT-base-uncased-abstract-fulltext
- scikit-learn text classification and classifier tooling:
  https://scikit-learn.org/stable/auto_examples/text/plot_document_classification_20newsgroups.html
- Partial-input / annotation-artifact motivation:
  https://aclanthology.org/N18-2017/
- Heuristic failure-set motivation:
  https://aclanthology.org/P19-1334/
- Neural-network calibration motivation:
  https://proceedings.mlr.press/v70/guo17a.html
- Calibration curve and probability-calibration implementation reference:
  https://scikit-learn.org/stable/modules/calibration.html
- Autonomous ML-agent benchmarking references:
  https://arxiv.org/abs/2310.03302 and https://github.com/openai/mle-bench
- Agentic research-workflow code references:
  https://github.com/SakanaAI/AI-Scientist and
  https://github.com/SamuelSchmidgall/AgentLaboratory

Local skills used:

```text
bio-router
scientific-critical-thinking
nature-figure
```

The validation design follows the main anti-leakage principle: model/objective
selection uses training/validation data, and any opened PubMedQA test results
are treated as confirmatory/audit-only.

## New Outputs

Reference-baseline audit:

```text
outputs/reference_baseline_audit/
  metrics_long.tsv
  metrics_wide.tsv
  confusion_summary.tsv
  prediction_distribution.tsv
  paired_bootstrap_diffs.tsv
  audit_metadata.tsv
```

Manuscript table package:

```text
outputs/manuscript_tables/
  table1_dataset_splits.tsv
  table2_repeated_seed_comparison.tsv
  table3_pubmedqa_reference_baselines.tsv
  table4_pubmedqa_per_class_audit.tsv
  table5_scifact_external_validation.tsv
  table6_key_paired_bootstrap_differences.tsv
  table7_full_pairwise_validation_audit.tsv
  table8_manual_error_taxonomy_draft.tsv
  table8_manual_error_taxonomy_reviewed.tsv
  table9_manual_error_main_text_examples.tsv
  table10_manual_error_revised_taxonomy.tsv
  table11_full_abstract_adjudication.tsv
  table12_manual_error_final_use_summary.tsv
  table13_context_use_sanity.tsv
  table14_calibration_sanity.tsv
  table15_claim_safety_matrix.tsv
  table16_protocol_guardrail_checklist.tsv
  table17_retrospective_alignment_audit.tsv
  README.md
```

Full pairwise PubMedQA validation audit:

```text
outputs/prediction_level_audit_full/
  metrics_long.tsv
  metrics_wide.tsv
  paired_bootstrap_diffs.tsv
  audit_metadata.tsv
```

Context-use sanity audit:

```text
outputs/context_use_sanity/
  pubmedqa_context_use_metrics.tsv
  pubmedqa_context_use_predictions.tsv
  pubmedqa_context_use_summary.tsv
outputs/figures/context_use_sanity/context_use_sanity.png
```

Calibration sanity audit:

```text
outputs/calibration_sanity/
  pubmedqa_calibration_metrics.tsv
  pubmedqa_calibration_predictions.tsv
  pubmedqa_reliability_bins.tsv
outputs/figures/calibration_sanity/calibration_sanity.png
```

Hypothesis-first audit upgrade:

```text
docs/agent_prior_knowledge.md
docs/hypothesis_first_autoresearch_protocol.md
docs/related_work_agent_audit_sources.md
outputs/hypothesis_audit/
outputs/experiment_cards/
outputs/figures/hypothesis_first_workflow/hypothesis_first_workflow.png
outputs/hypothesis_audit/retrospective_alignment_audit.tsv
```

## Dataset Summary

PubMedQA PQA-L remains the main task:

| split | n | yes | no | maybe | majority accuracy | majority macro-F1 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| train | 700 | 386 | 237 | 77 | 0.5514 | 0.2370 |
| val | 150 | 83 | 51 | 16 | 0.5533 | 0.2375 |
| test | 150 | 83 | 50 | 17 | 0.5533 | 0.2375 |

SciFact is now included as an external cited-document claim-verification
stress test. The official test labels are not public, so only official
train/dev are used:

| split | n | SUPPORT | CONTRADICT | NOT_ENOUGH_INFO | majority accuracy | majority macro-F1 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| train | 919 | 370 | 194 | 355 | 0.4026 | 0.1914 |
| dev | 339 | 138 | 71 | 130 | 0.4071 | 0.1929 |

One duplicated SciFact claim-document pair in the dev cited-doc list was
deduplicated during preparation.

## PubMedQA Repeated-Seed Result

Across five validation seeds, the agent auxiliary objective has the highest
point-estimate macro-F1 among the repeated autoresearch/control configurations,
but not the best accuracy, Brier score, or language-model validation BPB:

| model | accuracy | macro-F1 | Brier |
| --- | ---: | ---: | ---: |
| Random primary | 0.5547 | 0.2573 | 0.5651 |
| Agent auxiliary | 0.4960 | 0.3291 | 0.6532 |

Paired bootstrap differences for agent auxiliary minus random primary:

| metric | difference | 95% CI |
| --- | ---: | ---: |
| accuracy | -0.0587 | -0.1187 to +0.0013 |
| macro-F1 | +0.0718 | +0.0316 to +0.1090 |
| Brier | +0.0881 | +0.0488 to +0.1286 |
| F1 no | +0.2925 | +0.2025 to +0.3716 |
| F1 maybe | +0.0167 | 0.0000 to +0.0500 |

Interpretation:

```text
Agent auxiliary improves macro-F1 relative to the BPB-selected random primary
control primarily by increasing no-class behavior, but it has lower
point-estimate accuracy, worsens Brier score relative to random primary, and
does not meaningfully solve the maybe class.
```

This supports the negative/methodological framing. It does not support a broad
claim that the agent is better than random search.

The expanded full pairwise validation audit is the safer interpretation because
it compares agent auxiliary against all key random, manual, and reference
controls:

| comparison | accuracy diff | macro-F1 diff | Brier diff | F1-no diff | interpretation |
| --- | ---: | ---: | ---: | ---: | --- |
| agent - random primary | -0.0587 | +0.0718 | +0.0881 | +0.2925 | clear no-class recovery, worse Brier |
| agent - random macro-F1 best | -0.0293 | +0.0179 | +0.0304 | +0.0899 | macro-F1 CI crosses zero |
| agent - manual baseline | -0.0093 | +0.0186 | +0.0176 | +0.0881 | macro-F1 CI crosses zero |
| agent - manual warmup | -0.0173 | +0.0192 | +0.0122 | +0.0817 | macro-F1 CI crosses zero |
| agent - TF-IDF LR | -0.0107 | -0.0481 | -0.0122 | -0.0597 | TF-IDF remains stronger in macro-F1 |
| agent - frozen BiomedBERT | -0.0307 | -0.1075 | -0.1568 | -0.1810 | frozen encoder remains stronger in macro-F1 |

The central result is therefore not "agent beats random/manual"; it is that the
agent-generated auxiliary objective produced a reproducible no-class behavior
shift, while its macro-F1 advantage over the strongest random/manual controls
was small and statistically uncertain.

## Hypothesis-First Audit Guardrails

The project now formalizes the autonomous experiment loop as a hypothesis-first
audit workflow. Future agent runs must read an agent prior-knowledge note,
write an experiment card before editing `train_biomed.py`, and pass volatility,
proxy-metric, context-use, calibration, and claim-safety gates before any
manuscript claim is allowed.

Generated guardrail outputs:

```text
outputs/hypothesis_audit/claim_safety_matrix.tsv
outputs/hypothesis_audit/protocol_guardrail_checklist.tsv
outputs/experiment_cards/agent_aux_a20f5b7.md
```

Key claim-safety outcomes:

| claim | verdict | implication |
| --- | --- | --- |
| Agent auxiliary produced a class-behavior shift | allowed | Describe as no-class recovery, not better reasoning |
| Agent generally beat random/manual search | forbidden | Strongest random/manual pairwise intervals are uncertain |
| Agent improved calibration | forbidden | Brier and ECE are worse than random primary |
| `lm_val_bpb` is a sufficient downstream proxy | forbidden | BPB winner and macro-F1 winner disagree |
| Manual error analysis is expert consensus | forbidden unless second reviewer added | Current status is author-adjudicated illustrative audit |
| Original search was prospectively governed by hypothesis-first protocol | forbidden | Protocol is retrospective grading plus prospective guardrail |
| Opened PubMedQA test is a blind held-out confirmation | forbidden | Test is post-freeze audit-only |
| Calibration diagnostics establish clinical reliability | forbidden | Brier/ECE are sanity diagnostics only |
| Fixed 5-minute budget estimates the best low-resource model | forbidden | Budget is a stress-test constraint |

This upgrade turns the negative/mixed result into a clearer methods
contribution: an autonomous biomedical ML workflow needs prior knowledge,
experiment cards, repeated-seed gates, prediction-level audits, and
claim-safety rules before it can support a scientific statement.

Important limitation:

```text
The hypothesis-first protocol was formalized after the original PubMedQA
single-run search. It is applied retrospectively to grade the current evidence
and prospectively to constrain future agent runs. It does not change the
reported metrics.
```

Reproducibility note:

```text
New manuscript-facing reruns should use run_config_replicates.py with explicit
JSON configs. The old run_locked_replicates.py wrapper is deprecated because it
does not load the agent_aux_a20f5b7 configuration explicitly.
```

## PubMedQA Reference Baselines

Validation reference metrics:

| model | accuracy | macro-F1 | Brier | F1 yes | F1 no | F1 maybe |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Majority | 0.5533 | 0.2375 | 0.8933 | 0.7124 | 0.0000 | 0.0000 |
| Random primary | 0.5547 | 0.2573 | 0.5651 | 0.7096 | 0.0622 | 0.0000 |
| Agent auxiliary | 0.4960 | 0.3291 | 0.6532 | 0.6158 | 0.3548 | 0.0167 |
| TF-IDF LR | 0.5067 | 0.3771 | 0.6653 | 0.6118 | 0.4144 | 0.1053 |
| Frozen BiomedBERT | 0.5267 | 0.4365 | 0.8100 | 0.5974 | 0.5357 | 0.1765 |

Confirmatory/audit-only PubMedQA test reference metrics:

| model | accuracy | macro-F1 | Brier | F1 yes | F1 no | F1 maybe |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Majority | 0.5533 | 0.2375 | 0.8933 | 0.7124 | 0.0000 | 0.0000 |
| TF-IDF LR | 0.5400 | 0.3752 | 0.6652 | 0.6391 | 0.4865 | 0.0000 |
| Frozen BiomedBERT | 0.4667 | 0.3952 | 0.8830 | 0.5590 | 0.4565 | 0.1702 |
| Agent auxiliary locked test | 0.4667 | 0.3619 | 0.6452 | NA | NA | NA |

Interpretation:

```text
Frozen BiomedBERT is the strongest PubMedQA macro-F1 reference among the
current baselines, but even it does not exceed the majority baseline in
accuracy. This reinforces that accuracy and macro-F1 tell different stories in
this low-resource, imbalanced setup.
```

## Context-Use Sanity Check

Because PubMedQA examples include both a question and an abstract context, we
added a validation-only partial-input audit inspired by partial-input and
hypothesis-only artifact checks in NLP. For TF-IDF LR and frozen BiomedBERT, we
trained/evaluated question+context, question-only, and context-only variants.
We also trained the question+context model and evaluated it after replacing
each validation context with another validation context.

Key validation macro-F1 results:

| model | question + context | question only | context only | shuffled context |
| --- | ---: | ---: | ---: | ---: |
| TF-IDF LR | 0.3886 | 0.3925 | 0.3546 | 0.3002 |
| Frozen BiomedBERT | 0.4365 | 0.4441 | 0.4290 | 0.2895 |

Interpretation:

```text
Question-only baselines performed as well as, or slightly better than,
question+context baselines. This suggests that PubMedQA validation contains
question-wording or label-prior signal and that high macro-F1 should not be
interpreted as proof of abstract-grounded evidence reasoning. However,
shuffling contexts substantially reduced macro-F1, especially for frozen
BiomedBERT, indicating that question-context alignment still carries useful
signal.
```

## Calibration Sanity Check

Because the agent auxiliary objective improved macro-F1 while worsening Brier
score, we added a validation-only top-label calibration audit. This follows the
standard calibration framing that predicted confidence should match empirical
accuracy, but it must be interpreted cautiously here because the autoresearch
models use normalized decoder label-score probabilities rather than calibrated
classifier probabilities.

Key validation calibration metrics:

| model | accuracy | Brier | ECE | mean confidence | high-confidence wrong rate |
| --- | ---: | ---: | ---: | ---: | ---: |
| Majority | 0.5533 | 0.8933 | 0.4467 | 1.0000 | 0.4467 |
| Random primary | 0.5547 | 0.5651 | 0.0321 | 0.5736 | 0.0000 |
| Agent auxiliary | 0.4960 | 0.6532 | 0.1614 | 0.6510 | 0.0747 |
| TF-IDF LR | 0.5067 | 0.6653 | 0.1719 | 0.3347 | 0.0000 |
| Frozen BiomedBERT | 0.5267 | 0.8100 | 0.3559 | 0.8756 | 0.3200 |

Interpretation:

```text
The random primary and random Brier-best controls have the lowest Brier/ECE
values, largely because their top-label confidences are moderate and close to
majority-class accuracy. Agent auxiliary improves no-class behavior and
macro-F1 relative to random primary, but it is less reliable by Brier, ECE, and
high-confidence error rate. Frozen BiomedBERT has the strongest macro-F1
reference performance but is overconfident on this small validation split.
Thus, macro-F1 and calibration describe different failure modes.
```

## SciFact External Stress Test

SciFact dev external stress-test metrics:

| model | accuracy | macro-F1 | Brier | F1 SUPPORT | F1 CONTRADICT | F1 NOT_ENOUGH_INFO |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Majority | 0.4071 | 0.1929 | 1.1858 | 0.5786 | 0.0000 | 0.0000 |
| Frozen BiomedBERT | 0.4867 | 0.4381 | 0.8519 | 0.4328 | 0.1486 | 0.7328 |

Frozen BiomedBERT minus majority paired bootstrap differences:

| metric | difference | 95% CI |
| --- | ---: | ---: |
| accuracy | +0.0796 | +0.0000 to +0.1593 |
| macro-F1 | +0.2452 | +0.1964 to +0.2938 |
| Brier | -0.3339 | -0.4797 to -0.1837 |
| F1 CONTRADICT | +0.1486 | +0.0730 to +0.2302 |
| F1 NOT_ENOUGH_INFO | +0.7328 | +0.6693 to +0.7904 |

Interpretation:

```text
The SciFact external stress test supports the broader methodological point:
minority/non-majority class behavior must be audited explicitly. However,
CONTRADICT remains weak, so this should be presented as an external stress
test rather than a solved claim-verification system.
```

## Current Manuscript Claims That Are Supported

Supported:

```text
1. A locked PubMedQA autoresearch harness can be audited with repeated seeds,
   random controls, traditional baselines, prediction-level metrics, and an
   external SciFact stress test.

2. The agent-discovered auxiliary objective changes class behavior and improves
   PubMedQA validation macro-F1 over the BPB-selected random primary model,
   mostly by increasing no-class predictions. Its macro-F1 advantage over the
   strongest macro-F1 random/manual controls is small and uncertain.

3. The same auxiliary objective does not improve accuracy or Brier score and
   does not solve maybe-class recognition.

4. Frozen BiomedBERT provides a stronger biomedical encoder reference baseline
   for macro-F1, but still does not beat majority accuracy on PubMedQA.

5. SciFact external stress testing shows that a biomedical encoder reference
   can improve macro-F1 and Brier over majority, while still struggling with
   the contradiction class.

6. `lm_val_bpb` is an incomplete proxy for downstream biomedical evidence QA
   behavior, especially when macro-F1 and minority-class behavior are important.

7. A GPT-5.5 Pro-confirmed illustrative review of 24 selected validation
   examples supports a cautious class-behavior story: some clear no examples
   were corrected away from yes-collapse, clear yes examples were sometimes
   over-corrected, and maybe/qualified cases remain unresolved or require full
   abstract review.

8. PubMed full-abstract review resolved the previously flagged full-abstract
   cases. The final illustrative error-analysis package contains six main-text
   candidates and eighteen supplementary-only cases; the maybe-class examples
   remain supplementary label-ambiguity/failure cases.

9. Context-use sanity checks showed that question-only TF-IDF LR and frozen
   BiomedBERT were unexpectedly strong, while shuffled-context evaluation
   reduced macro-F1. This supports the need to describe PubMedQA results as
   evidence-behavior audits rather than direct proof of abstract-grounded
   biomedical reasoning.

10. Calibration sanity checks showed that agent auxiliary's no-class recovery
    came with worse Brier, ECE, and high-confidence error behavior than random
    primary. Frozen BiomedBERT achieved stronger macro-F1 but was overconfident
    on the small PubMedQA validation split.

11. Hypothesis-first guardrails now define which manuscript claims are allowed,
    conditional, or forbidden. The allowed contribution is a class-behavior and
    proxy-metric audit protocol, not a claim of agent superiority.
```

Not supported:

```text
1. The agent is generally better than random search.
2. The small 5-minute model is clinically useful.
3. PubMedQA test should be used for further method selection.
4. The current system reaches biomedical QA SOTA.
5. SciFact generalization has been demonstrated for the autoresearch-trained
   small causal LM.
6. The selected error-analysis examples prove improved biomedical reasoning.
7. The 24-case review is definitive multi-reviewer expert adjudication.
8. High PubMedQA macro-F1 necessarily means the model used abstract evidence.
9. Higher macro-F1 implies better calibrated or clinically reliable
   probabilities.
10. Agent-generated hypotheses are scientific findings before repeated-seed
    and claim-safety gates.
```

## Recommended Results Section Structure

1. Dataset and split audit.
2. Repeated-seed search/control results.
3. Prediction-level PubMedQA validation audit.
4. Traditional and frozen biomedical encoder reference baselines.
5. Confirmatory PubMedQA test audit.
6. Context-use and calibration sanity checks.
7. Hypothesis-first claim-safety audit.
8. SciFact external stress-test reference.
9. Proxy-metric limitation: `lm_val_bpb` versus downstream class behavior.

## Recommended One-Sentence Main Result

```text
In a locked 5-minute Apple Silicon PubMedQA autoresearch harness, the
agent-discovered auxiliary objective improved validation macro-F1 relative to
the BPB-selected random control by shifting predictions toward the no class,
but it had lower point-estimate accuracy and worse Brier/ECE calibration
diagnostics, and its advantage over the strongest macro-F1 random/manual
controls was small and
uncertain; reference baselines and SciFact external stress testing further
showed that minority-class behavior, not aggregate loss alone, is the central
audit target for low-resource biomedical autonomous experimentation; the
hypothesis-first guardrail package converts these mixed results into explicit
allowed and forbidden manuscript claims.
```
