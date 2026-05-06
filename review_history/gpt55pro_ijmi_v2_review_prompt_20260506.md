# GPT-5.5 Pro Review Prompt: IJMI v2 Package

Date: 2026-05-06

Please review the attached zip package as a strict senior reviewer for a
medical informatics journal, with special attention to the International
Journal of Medical Informatics (IJMI), subscription-route / 0-APC submission,
single-author submission, and AI-use disclosure requirements.

## Start Here

Please first read:

1. `docs/ijmi_manuscript_v2_20260506.md`
   - This is the current IJMI-facing v2 candidate manuscript after GPT-5.5 Pro
     review, SciFact TF-IDF baseline integration, claim-safety matrix
     expansion, prospective mini-run integration, and post-review claim
     downgrading.

2. `docs/gpt55pro_review_implementation_log.md`
   - This records which prior review recommendations were implemented.

3. `docs/prospective_hypothesis_first_mini_run_20260506.md`
   - This is the prospective mini-run protocol written before execution.

4. `docs/prospective_hypothesis_first_mini_run_results_20260506.md`
   - This summarizes the validation-only prospective mini-run results.

5. `outputs/manuscript_tables/table18_prospective_mini_run.tsv`
   - This is the manuscript-facing summary table for the mini-run.

6. `docs/ijmi_v2_review_package_manifest_20260506.md`
   - This describes the package contents.

7. `docs/prospective_mini_run_provenance_20260506.md`
   - This documents local timestamp/run-registry provenance for the
     pre-specified mini-run and states that it was not externally registered.

8. `docs/ijmi_transparency_appendix_20260506.md`
   - This is the IJMI-facing transparency, ML checklist, AI-use, ethics, data,
     code, and declaration appendix draft.

9. `docs/ijmi_v2_submission_cleanup_plan_20260506.md`
   - This documents the latest cleanup after the prior v2 review, including
     run-registry rebuilding and AI-use wording tightening.

10. `outputs/figures/full_pairwise_forest/full_pairwise_forest.png`
   - This is the revised full-control forest plot intended to avoid
     cherry-picking concerns.

11. `docs/references_vancouver_20260506.md`
    - This is the current reference draft replacing earlier placeholder
      references.

## Current Intended Framing

This project should be reviewed as:

> A medical informatics claim-safety and reproducibility audit of low-resource
> autonomous biomedical NLP experimentation for evidence-question-answering
> claims.

It should not be reviewed or rewritten as:

- a PubMedQA state-of-the-art model paper;
- a clinical decision-support paper;
- a paper claiming that an agent outperformed random search;
- a paper claiming improved biomedical reasoning;
- a blind held-out test evaluation;
- a deployment or user-study paper.

## Project Summary

The project adapts an `autoresearch-macos`-style small language-model
experiment loop to PubMedQA evidence question answering under a fixed 5-minute
Apple Silicon budget. The study compares manual, random, and agent-generated
configurations, then audits repeated-seed behavior, prediction-level class
behavior, proxy-metric mismatch, context-use artifacts, calibration diagnostics,
traditional baselines, frozen BiomedBERT baselines, SciFact reference stress
testing, manual illustrative case review, and claim-safety guardrails.

The core claim is narrow:

> An agent-generated delayed class-balanced auxiliary objective shifted
> PubMedQA validation class behavior relative to the BPB-selected random
> primary control, especially through no-class recovery. This did not produce a
> globally better model, did not outperform strong reference baselines, worsened
> accuracy/calibration trade-offs, and should be interpreted as hypothesis
> generation rather than validated biomedical improvement.

## Key Current Results to Check

Repeated PubMedQA validation audit:

- Random primary: BPB 2.1403, accuracy 0.5547, macro-F1 0.2573, Brier 0.5651.
- Agent auxiliary: BPB 2.3770, accuracy 0.4960, macro-F1 0.3291, Brier 0.6532.
- Agent auxiliary improves macro-F1 over random primary by +0.0718
  (95% bootstrap CI +0.0316 to +0.1090), largely through no-class recovery.
- Agent auxiliary advantage over random macro-F1 best and manual baseline is
  small and uncertain.
- TF-IDF LR and frozen BiomedBERT achieve higher PubMedQA validation macro-F1
  than the small autoresearch model.

Context-use sanity:

- TF-IDF question-only macro-F1 is slightly higher than question+context.
- Frozen BiomedBERT question-only macro-F1 is slightly higher than
  question+context.
- This limits claims about abstract-grounded reasoning.

Calibration sanity:

- Agent auxiliary macro-F1 improvement relative to random primary comes with
  worse Brier/ECE diagnostics.
- Calibration metrics are sanity diagnostics, not clinical reliability
  estimates, because probability sources differ across model families.

Prospective mini-run:

- After protocol formalization, two experiment cards and explicit JSON configs
  were written before execution.
- PubMedQA validation-only seeds 42-46 were run for auxiliary weights 0.02 and
  0.10. PubMedQA test was not used.
- All 10 runs completed successfully.
- Aux weight 0.02: BPB 2.0018, accuracy 0.4613, macro-F1 0.3202, Brier 0.6437,
  F1-no 0.3913.
- Aux weight 0.10: BPB 2.2813, accuracy 0.4640, macro-F1 0.3154, Brier 0.6671,
  F1-no 0.2948.
- The intended interpretation is protocol feasibility and reproduction of the
  class-behavior/calibration trade-off, not model superiority.

Known limitations:

- PQA-L is small; validation/test splits have 150 examples each.
- PubMedQA test was opened earlier and is now audit-only, not blind held-out.
- The original search was not governed prospectively by the hypothesis-first
  protocol; the mini-run is the first prospective demonstration.
- Original agent runs were few and were not a fair algorithm-level benchmark.
- Manual case audit is author-adjudicated and AI-assisted, not independent
  expert consensus.
- The user wants single-author submission and prefers 0 APC / subscription
  route.

## Review Tasks

Please answer in a strict but constructive style.

### 1. Go / Conditional Go / No-Go

Give a verdict for:

- IJMI direct submission via subscription route / 0 APC;
- Methods of Information in Medicine;
- Journal of Biomedical Informatics subscription route;
- workshop / short paper route.

Use one of: Go, Conditional Go, No-Go. Explain the main reason for each.

### 2. IJMI Fit

Assess whether the current draft now reads like a medical informatics
claim-safety / reproducibility audit paper, or whether it still reads like a
small ML toy experiment. Be specific about title, abstract, introduction,
methods, results order, and discussion.

### 3. Prospective Mini-Run Assessment

Does the validation-only prospective mini-run sufficiently mitigate the
"retrospective protocol" weakness for IJMI review? If not, what exact wording or
additional minimal evidence would be needed?

Please decide whether the mini-run should appear in:

- main Methods and Results;
- supplement only;
- both, with a short main-text paragraph and full supplement.

### 4. Claim-Safety Audit

Identify every sentence or claim in the current draft that is still too strong.
For each, provide:

- the problematic wording;
- why it is unsafe;
- a safer replacement.

Pay special attention to:

- "agent generated useful hypothesis";
- "no-class recovery";
- "evidence triage";
- "context use";
- "calibration";
- "manual error audit";
- "prospective protocol";
- "external stress test";
- "test split".

### 5. Single-Author and AI-Use Risk

The author wants the paper to list only one human author, with the same person
as first author and corresponding author. The author also wants 0 APC if
possible.

Assess whether single-author submission is plausible for IJMI and how to
defend it. Evaluate whether the AI-use disclosure is adequate for Elsevier
style requirements. Suggest exact wording for:

- AI-use disclosure;
- author contribution statement;
- conflict of interest;
- funding;
- ethics statement;
- data availability;
- code availability.

### 6. Tables and Figures

Propose the final main-text and supplementary display set. Keep IJMI space in
mind. Say which tables/figures should be moved out of the main text.

Please specifically assess:

- claim-safety workflow figure;
- proxy-metric mismatch figure;
- pairwise forest plot;
- prediction distribution/confusion matrix;
- context-use sanity figure;
- calibration sanity figure;
- table18 prospective mini-run.

### 7. Manuscript v2 Instructions

Give a concrete editing plan for turning the current draft into a submission
candidate v2. Please provide:

- revised title;
- revised abstract;
- section order;
- paragraph-level changes;
- what to delete;
- what to move to supplement;
- what must be added before submission.

### 8. Minimal Remaining Work

Do not propose large new model training, large PubMedQA/PQA-A/PQA-U expansion,
or clinical deployment. The author prefers low-cost, fast, single-author work.

List only minimal remaining work under:

- must do before IJMI submission;
- strongly recommended;
- optional;
- do not do.

### 9. Final Recommendation

End with a clear recommendation:

- Should the author now prepare IJMI submission, or first send to GPT/human
  review again after v2 editing?
- If IJMI is too risky, what is the best no-APC fallback route?
- What is the single most important change that would reduce desk-reject risk?

Please be strict. Do not help overpackage the work as agent superiority,
clinical utility, or biomedical reasoning. The safe target is claim-safety,
reproducibility, and negative-finding audit methodology.
