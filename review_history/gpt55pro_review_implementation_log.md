# GPT-5.5 Pro Review Implementation Log

Date: 2026-05-05

This note records the changes made after the Conditional Go review. The goal is
to strengthen the project as a biomedical informatics audit and reproducibility
study, not to reframe it as a model-performance paper.

## Implemented

1. Neutralized the agent auxiliary default in `train_biomed.py`.
   `AUTORESEARCH_QA_AUX_WEIGHT` now defaults to `0.0`; the agent auxiliary
   configuration must enable it explicitly.

2. Added PubMedQA test split guardrails.
   `run_config_replicates.py` and `run_locked_replicates.py` now require
   `--confirm-test-audit-only` for `--split test`, and write future test outputs
   under `outputs/audit_only/`.

3. Added a unified run registry.
   `analysis/build_run_registry.py` generates `outputs/run_registry.tsv` with
   75 current runs across search, repeated validation audit, locked validation
   replication, and post-freeze confirmatory audit phases.

4. Drafted an AI-assisted manual error-analysis table.
   `analysis/draft_manual_error_annotations.py` generates
   `outputs/innovation_audit/manual_error_analysis/manual_error_analysis_final_draft.tsv`
   and `outputs/manuscript_tables/table8_manual_error_taxonomy_draft.tsv`.
   These are marked as draft annotations requiring author confirmation.

5. Added a full pairwise PubMedQA validation audit.
   `analysis/full_pairwise_validation_audit.py` compares agent auxiliary
   against random primary, random macro-F1 best, random Brier best, random
   accuracy best, manual baseline, manual warmup, TF-IDF LR, frozen
   BiomedBERT, and majority. The outputs are stored under
   `outputs/prediction_level_audit_full/`, with the manuscript table at
   `outputs/manuscript_tables/table7_full_pairwise_validation_audit.tsv`.

6. Corrected the SciFact protocol.
   `baselines/frozen_biomedbert.py` now selects SciFact classifier
   hyperparameters on a stratified inner split from SciFact train; official
   SciFact dev is used only as an external stress-test split.

7. Stabilized the frozen encoder baseline.
   Frozen BiomedBERT now uses z-scored mean-pooled embeddings with saga logistic
   regression and finite-probability checks. PubMedQA and SciFact metrics,
   prediction files, reference baseline audits, and manuscript tables were
   regenerated.

8. Applied GPT-5.5 Pro's case-by-case manual error-analysis confirmation.
   `analysis/apply_gpt55_manual_error_confirmation.py` generated
   `outputs/innovation_audit/manual_error_analysis/manual_error_analysis_gpt55pro_confirmed.tsv`,
   `outputs/manuscript_tables/table8_manual_error_taxonomy_reviewed.tsv`,
   `outputs/manuscript_tables/table9_manual_error_main_text_examples.tsv`, and
   `outputs/manuscript_tables/table10_manual_error_revised_taxonomy.tsv`.
   The review confirmed 6 main-text candidates, 5 supplementary-only examples,
   3 revised supplementary examples, and 10 examples requiring full abstract
   review.

9. Completed PubMed full-abstract adjudication for all flagged examples.
   `analysis/fetch_pubmed_full_abstracts.py` fetched the 11 relevant PubMed
   records with NCBI E-utilities, and
   `analysis/apply_full_abstract_adjudication.py` generated
   `outputs/innovation_audit/manual_error_analysis/manual_error_analysis_final_reviewed.tsv`,
   `outputs/manuscript_tables/table11_full_abstract_adjudication.tsv`, and
   `outputs/manuscript_tables/table12_manual_error_final_use_summary.tsv`.
   Final use status: 6 main-text examples and 18 supplementary-only examples.

10. Added PubMedQA context-use sanity checks.
    `analysis/context_use_sanity_check.py` runs validation-only question+context,
    question-only, context-only, and shuffled-context audits for TF-IDF LR and
    frozen BiomedBERT. `analysis/plot_context_use_sanity.py` generates the
    figure package in `outputs/figures/context_use_sanity/`. The audit showed
    strong question-only performance and a large shuffled-context drop,
    supporting cautious wording about abstract-grounded reasoning.

11. Added PubMedQA calibration sanity checks.
    `analysis/calibration_sanity_check.py` computes validation-only Brier, ECE,
    maximum calibration error, mean confidence, entropy, and high-confidence
    wrong-rate for majority, repeated autoresearch controls, TF-IDF LR, and
    frozen BiomedBERT. `analysis/plot_calibration_sanity.py` generates the
    figure package in `outputs/figures/calibration_sanity/`, with the
    manuscript table at
    `outputs/manuscript_tables/table14_calibration_sanity.tsv`. The audit
    showed that agent auxiliary's no-class recovery came with worse Brier/ECE
    than random primary, while frozen BiomedBERT was overconfident on the small
    PubMedQA validation split.

12. Added a hypothesis-first agent audit protocol.
    `docs/agent_prior_knowledge.md` defines the minimum task, metric,
    leakage, artifact, and claim-boundary knowledge that an agent must receive
    before proposing a PubMedQA experiment. `docs/hypothesis_first_autoresearch_protocol.md`
    defines builder/auditor roles, experiment cards, volatility gates,
    proxy-metric gates, calibration gates, context-use gates, and claim-safety
    levels. `program_biomed.md` now points future agent runs to these
    guardrails.

13. Added claim-safety and guardrail outputs.
    `analysis/build_hypothesis_audit_package.py` generates
    `outputs/hypothesis_audit/claim_safety_matrix.tsv`,
    `outputs/hypothesis_audit/protocol_guardrail_checklist.tsv`, and four key
    experiment cards under `outputs/experiment_cards/`. The manuscript tables
    are `outputs/manuscript_tables/table15_claim_safety_matrix.tsv` and
    `outputs/manuscript_tables/table16_protocol_guardrail_checklist.tsv`.

14. Added a hypothesis-first workflow figure.
    `analysis/plot_hypothesis_first_workflow.py` generates
    `outputs/figures/hypothesis_first_workflow/hypothesis_first_workflow.png`
    plus PDF/SVG exports for manuscript Methods use.

15. Drafted AI-use disclosure text for single-author submission.
    `docs/ai_use_disclosure_draft.md` records how AI tools were used and makes
    clear that AI tools are not authors. The guardrail checklist now marks
    AI-use disclosure as drafted.

16. Added a retrospective alignment audit.
    `analysis/build_retrospective_alignment_audit.py` generates
    `outputs/hypothesis_audit/retrospective_alignment_audit.tsv` and
    `outputs/manuscript_tables/table17_retrospective_alignment_audit.tsv`.
    This table states that the hypothesis-first protocol does not change
    existing numerical results; it reclassifies current outputs by evidence
    level and should be used prospectively for future runs.

17. Deprecated the legacy locked-replicate wrapper for new manuscript evidence.
    `run_locked_replicates.py` now exits by default with a migration notice
    because it does not load explicit JSON configurations and could silently
    run the neutral no-auxiliary default after `train_biomed.py` was
    neutralized. Current repeated-seed and post-freeze audit-only evidence
    should use `run_config_replicates.py` plus
    `configs/repeated_seed_controls/*.json`. The rationale is documented in
    `docs/deprecated_locked_replicates_notice.md`.

18. Expanded the claim-safety matrix for IJMI-style review.
    `analysis/build_hypothesis_audit_package.py` now adds forbidden claims
    C11-C16 covering retrospective/prospective protocol boundaries,
    independent expert-review overclaiming, context-grounding overclaiming,
    calibration-as-clinical-reliability overclaiming, opened-test blind
    confirmation, and fixed-budget best-model claims. The guardrail checklist
    now includes a JSON-configured reproduction-entry guardrail.

19. Added the follow-up forbidden and conditional claims requested after IJMI
    v0 review. The claim-safety matrix now includes C17-C24 covering non-blind
    agent search, non-fair algorithm benchmarking, question-only artifact
    interpretation, manual-case label-truth overclaims, cross-model
    calibration comparability, reproducibility overclaims, hardware
    generalization, and public-data ethics/governance wording.

20. Added a SciFact TF-IDF reference stress-test baseline.
    `baselines/tfidf_scifact.py` tunes TF-IDF logistic regression on an inner
    train split and reports official SciFact dev once. The reference-baseline
    audit now includes `tfidf_scifact_selected`; SciFact dev macro-F1 was
    0.4264 for TF-IDF LR, compared with 0.4381 for frozen BiomedBERT and
    0.1929 for majority.

21. Drafted an IJMI v1 manuscript.
    `docs/ijmi_manuscript_v1_20260506.md` used an earlier evidence-triage
    title, moved the audit framework forward, weakened overclaims, and
    incorporated SciFact TF-IDF as an external reference stress-test baseline.

22. Completed a true prospective hypothesis-first mini-run.
    Before execution, two experiment cards and JSON configs were written under
    `outputs/experiment_cards/` and `configs/prospective_hypothesis_first/`
    for the random-primary backbone with delayed auxiliary weights 0.02 and
    0.10. The validation-only run used PubMedQA seeds 42-46 and did not use
    PubMedQA test metrics. All 10 runs completed successfully. The summary is
    stored in `outputs/prospective_mini_run/` and
    `outputs/manuscript_tables/table18_prospective_mini_run.tsv`, and the
    manuscript-facing interpretation is documented in
    `docs/prospective_hypothesis_first_mini_run_results_20260506.md`.

23. Drafted an IJMI v2 candidate manuscript after the second GPT-5.5 Pro
    review. `docs/ijmi_manuscript_v2_20260506.md` downgrades the title from
    "evidence-triage experiments" to "biomedical NLP experimentation", replaces
    stronger abstract wording with "one agent-derived candidate objective",
    treats the mini-run as pre-specified rather than externally registered, and adds
    submission-facing declarations.

24. Added mini-run provenance and transparency appendices.
    `docs/prospective_mini_run_provenance_20260506.md` records local file
    timestamp and run-registry evidence while explicitly stating that the
    mini-run was not externally registered.

25. Replaced reference placeholders with Vancouver-style citation drafts.
    `docs/references_vancouver_20260506.md` and the v2 manuscript reference
    section now include PubMedQA, SciFact, BioBERT, SciBERT, PubMedBERT,
    MLAgentBench, MLE-bench, MI-CLAIM, CLAIM, TRIPOD+AI, DECIDE-AI, IJMI guide,
    and Elsevier AI-use policy references.

26. Added a full-control paired bootstrap forest plot.
    `analysis/plot_full_pairwise_forest.py` generates
    `outputs/figures/full_pairwise_forest/full_pairwise_forest.{png,pdf,svg}`
    using agent auxiliary versus random primary, random macro-F1 best, manual
    baseline, TF-IDF LR, and frozen BiomedBERT across macro-F1, F1-no,
    accuracy, and Brier. The Brier panel explicitly states that positive
    differences are worse for the agent.

27. Applied IJMI v2 submission cleanup after the latest GPT-5.5 Pro review.
    `docs/ijmi_manuscript_v2_20260506.md` now uses the safer title
    "A Claim-Safety and Reproducibility Audit of Low-Resource Autonomous
    Biomedical NLP Experimentation: A PubMedQA Evidence-QA Case Study",
    describes the work as a non-clinical case study, specifies the manual cases
    as single-author and author-adjudicated, names GPT-5.5 Pro by OpenAI and
    OpenAI Codex explicitly in the AI-use disclosure, and replaces external
    registration language with local pre-specified mini-run provenance.

28. Rebuilt the unified run registry after the prospective mini-run.
    `outputs/run_registry.tsv` now contains 85 data rows, including the 10
    `prospective_aux_weight_20260506` validation-only runs with
    `opened_test=false`, prediction TSV paths, log paths, and
    `selection_stage=prospective_validation_demo`.

29. Drafted the IJMI v3 manuscript.
    `docs/ijmi_manuscript_v3_20260506.md` converts the v2 cleanup package into
    a submission-oriented manuscript with structured summary, IMRAD main text,
    main table and figure plan, declarations, data/code availability language,
    and Vancouver-style references. The draft keeps the claim boundary around
    claim-safety and reproducibility audit, not PubMedQA SOTA, clinical
    decision support, or agent superiority.
    `docs/ijmi_transparency_appendix_20260506.md` drafts the IJMI-facing
    transparency, ML checklist, ethics, AI-use, data, code, funding, conflict,
    and single-author contribution statements.

30. Built IJMI main-text table and figure package.
    `analysis/build_ijmi_main_tables.py` generates five compact main-text
    tables under `outputs/ijmi_submission_tables/` so the manuscript does not
    point reviewers to oversized audit tables. `analysis/plot_ijmi_main_figures.py`
    generates combined Figure 4 and Figure 5 under
    `outputs/figures/ijmi_main/` with PNG, PDF, and SVG exports. Figure 5 was
    visually checked and relaid out to avoid overlapping model labels and
    calibration footnotes.

31. Applied a Nature-style figure polish pass to the core IJMI figures.
    `analysis/plot_proxy_metric_mismatch.py` now filters to the original
    `repeated_val` control audit when plotting proxy mismatch, preventing the
    later prospective mini-run from changing the descriptive correlation and
    rank-inversion result. The regenerated Figure 2 uses lower-saturation
    method-family colors, less intrusive seed points, a shorter title, and a
    direct rank-inversion note. `analysis/plot_full_pairwise_forest.py` now
    uses shorter comparator labels, restrained colors, shorter axis labels, and
    a cleaner Brier-direction note. Both figures were regenerated as PNG, PDF,
    and SVG and visually checked.

32. Applied Nature-polishing and Nature-data cleanup to the IJMI manuscript.
    `docs/ijmi_manuscript_v3_20260506.md` now has a shorter title, compressed
    highlights, tightened abstract and conclusion wording, and a more explicit
    data/code availability statement that lists split metadata, run registry,
    per-run predictions, metric tables, figure source data, JSON configs,
    experiment cards, test-freeze documentation, and AI-use/protocol audit
    documents. `docs/ijmi_transparency_appendix_20260506.md` was updated with
    the same title and availability wording. A new
    `docs/ijmi_data_code_availability_package_20260506.md` records the release
    inventory, files to exclude, repository actions, FAIR checklist, and
    remaining URL/DOI placeholders for submission.

## Current Key Metrics After Regeneration

PubMedQA validation frozen BiomedBERT:

```text
accuracy: 0.5267
macro-F1: 0.4365
Brier: 0.8100
```

PubMedQA audit-only test frozen BiomedBERT:

```text
accuracy: 0.4667
macro-F1: 0.3952
Brier: 0.8830
```

SciFact dev stress-test frozen BiomedBERT:

```text
accuracy: 0.4867
macro-F1: 0.4381
Brier: 0.8519
```

Full pairwise PubMedQA validation audit:

```text
Agent aux - random primary macro-F1:       +0.0718 (95% CI +0.0316 to +0.1090)
Agent aux - random macro-F1 best macro-F1: +0.0179 (95% CI -0.0207 to +0.0549)
Agent aux - manual baseline macro-F1:      +0.0186 (95% CI -0.0187 to +0.0563)
Agent aux - manual warmup macro-F1:        +0.0192 (95% CI -0.0182 to +0.0564)
Agent aux - frozen BiomedBERT macro-F1:    -0.1075 (95% CI -0.1938 to -0.0235)
```

Interpretation: agent auxiliary should be described as a no-class behavior
intervention. It does not justify a broad claim that the agent outperformed
random or manual search.

Prospective validation-only mini-run:

```text
Aux weight 0.02: BPB 2.0018, accuracy 0.4613, macro-F1 0.3202, Brier 0.6437, F1-no 0.3913
Aux weight 0.10: BPB 2.2813, accuracy 0.4640, macro-F1 0.3154, Brier 0.6671, F1-no 0.2948
```

Interpretation: the prospective mini-run supports protocol feasibility and
reproduces the class-behavior/calibration trade-off. It does not validate a
globally better model.

## Remaining Review Items

1. Keep PubMedQA test as post-freeze audit-only; no new model selection may use
   PubMedQA test metrics.
2. Rewrite manuscript claims around audit, seed instability, proxy-metric
   mismatch, and class-behavior trade-offs.
3. Add a second independent reviewer if the manuscript will use the phrase
   `expert-reviewed`; otherwise describe the analysis as a single-reviewer or
   author-adjudicated illustrative audit.
4. Adapt the AI-use disclosure to the final target journal's required wording
   before submission.
