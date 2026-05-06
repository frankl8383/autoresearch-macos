# Prompt for GPT-5.5 Pro Confirmation Review

You are reviewing a biomedical informatics / biomedical NLP project package.
Please perform a strict senior-methodologist review. The project is not intended
to claim state-of-the-art biomedical QA performance or clinical utility.

## Project Framing

The intended paper is:

```text
Auditing low-resource autonomous experimentation for biomedical evidence
question answering: proxy-metric mismatch, seed instability, and class-behavior
trade-offs in PubMedQA.
```

The contribution should be evaluated as a reproducibility, audit, and negative
finding study, not as a model-performance paper.

## Current Claim Under Review

We built a locked PubMedQA autoresearch harness for 5-minute Apple Silicon runs.
Manual, random, and agent-discovered configurations were compared under
repeated seeds. The agent discovered a delayed class-balanced auxiliary answer
objective. Repeated validation showed that this intervention improved macro-F1
relative to the BPB-selected random primary configuration, mainly by increasing
no-class recovery, but had lower point-estimate accuracy and worsened Brier
score. A full
pairwise validation audit now shows that its macro-F1 advantage over the
strongest macro-F1 random/manual controls is small and uncertain. Traditional
TF-IDF and frozen BiomedBERT reference baselines remained stronger than the
small autoresearch models on macro-F1. The main conclusion is that single-run
wins and language-model validation loss (`lm_val_bpb`) are insufficient evidence
of downstream biomedical evidence QA improvement.

## Recent Fixes After Your Conditional-Go Review

Please specifically audit these recent changes:

1. `train_biomed.py`
   - `QA_AUX_WEIGHT` default is now neutral (`0.0`).
   - Agent auxiliary runs must explicitly enable it through config.

2. `run_config_replicates.py` and `run_locked_replicates.py`
   - PubMedQA test split now requires `--confirm-test-audit-only`.
   - Future test outputs are routed under `outputs/audit_only/`.
   - PubMedQA test should be treated as post-freeze audit-only, not blind held-out
     validation.

3. `baselines/frozen_biomedbert.py`
   - Frozen BiomedBERT uses mean-pooled embeddings with z-scored saga logistic
     regression.
   - Non-converged LR candidates are skipped.
   - PubMedQA hyperparameters are selected on PubMedQA validation.
   - SciFact hyperparameters are selected on an inner split from SciFact train;
     official SciFact dev is used only as an external stress-test split.

4. `analysis/build_run_registry.py`
   - Generates `outputs/run_registry.tsv`.

5. `analysis/draft_manual_error_annotations.py`
   - Generates AI-assisted manual error-analysis draft files.
   - These are not final human annotations and are marked
     `needs_author_confirmation`.
   - Please review all 24 PubMedQA validation examples in
     `docs/manual_error_analysis_gpt55pro_review.md` and
     `outputs/innovation_audit/manual_error_analysis/manual_error_analysis_final_draft.tsv`.

6. `analysis/full_pairwise_validation_audit.py`
   - Generates `outputs/prediction_level_audit_full/`.
   - Manuscript output:
     `outputs/manuscript_tables/table7_full_pairwise_validation_audit.tsv`.
   - Please check whether this resolves the concern that agent auxiliary was
     previously compared mainly with the BPB-selected random primary control.

7. Manuscript tables, reference baseline audit tables, and figures were
   regenerated after the frozen BiomedBERT protocol change.

## Current Key Metrics

PubMedQA validation reference table:

```text
Majority:            accuracy 0.5533, macro-F1 0.2375, Brier 0.8933
Random primary:      accuracy 0.5547, macro-F1 0.2573, Brier 0.5651
Agent auxiliary:     accuracy 0.4960, macro-F1 0.3291, Brier 0.6532
TF-IDF LR:           accuracy 0.5067, macro-F1 0.3771, Brier 0.6653
Frozen BiomedBERT:   accuracy 0.5267, macro-F1 0.4365, Brier 0.8100
```

Full pairwise PubMedQA validation audit, agent auxiliary minus comparator:

```text
vs random primary:       macro-F1 +0.0718, F1-no +0.2925, Brier +0.0881
vs random macro-F1 best: macro-F1 +0.0179, F1-no +0.0899, Brier +0.0304
vs manual baseline:      macro-F1 +0.0186, F1-no +0.0881, Brier +0.0176
vs manual warmup:        macro-F1 +0.0192, F1-no +0.0817, Brier +0.0122
vs TF-IDF LR:            macro-F1 -0.0481, F1-no -0.0597, Brier -0.0122
vs Frozen BiomedBERT:    macro-F1 -0.1075, F1-no -0.1810, Brier -0.1568
```

Important interpretation: positive Brier difference is worse for the agent.
The full pairwise audit supports a cautious claim: agent auxiliary shifted
no-class behavior, but it did not clearly outperform the strongest
random/manual controls in macro-F1.

PubMedQA audit-only test reference table:

```text
Majority:            accuracy 0.5533, macro-F1 0.2375, Brier 0.8933
TF-IDF LR:           accuracy 0.5400, macro-F1 0.3752, Brier 0.6652
Frozen BiomedBERT:   accuracy 0.4667, macro-F1 0.3952, Brier 0.8830
Agent locked test:   accuracy 0.4667, macro-F1 0.3619, Brier 0.6452
```

SciFact external stress-test reference:

```text
Majority:            accuracy 0.4071, macro-F1 0.1929, Brier 1.1858
Frozen BiomedBERT:   accuracy 0.4867, macro-F1 0.4381, Brier 0.8519
```

## Files to Inspect First

Please begin with:

```text
docs/gpt55pro_review_implementation_log.md
docs/manuscript_methods_results_draft.md
docs/manuscript_results_synthesis.md
docs/scifact_biomedbert_external_validation.md
docs/test_split_freeze_notice.md
outputs/manuscript_tables/
outputs/prediction_level_audit_full/
outputs/reference_baseline_audit/
outputs/innovation_audit/manual_error_analysis/
docs/manual_error_analysis_gpt55pro_review.md
outputs/run_registry.tsv
git_diff.patch
```

## Questions for You

Please answer in a strict Go / Conditional Go / No-Go style:

1. Does the current package now satisfy the main conditions from your previous
   Conditional-Go review?
2. Are the PubMedQA test-freeze guardrails adequate, or is there still a serious
   leakage concern?
3. Is the SciFact analysis now correctly framed as an external stress test
   rather than external validation of the agent?
4. Is the frozen BiomedBERT baseline method acceptable after the z-scored saga
   LR change and non-converged-candidate skipping?
5. Are the manuscript claims still overreaching anywhere?
6. What exact manual error-analysis confirmation steps are still needed?
   Please inspect the 24 cases and classify each as `confirmed`, `revise`,
   `exclude`, or `needs_full_abstract`. For each case, briefly state whether the
   current draft category is defensible:
   - `agent_corrected_no_example`
   - `agent_overcorrected_yes_example`
   - `seed_instability_yes`
   - `seed_instability_maybe`
   - `agent_and_random_both_wrong` / `maybe_label_ambiguity`
7. What is the most realistic target venue now: workshop, JMIR Formative
   Research, BMC Medical Informatics and Decision Making, JAMIA Open, JBI, or
   another venue?
8. What are the 3 highest-impact next steps before drafting the final paper?

Please be conservative. If a claim is not supported, say so directly and suggest
the safest replacement wording.
