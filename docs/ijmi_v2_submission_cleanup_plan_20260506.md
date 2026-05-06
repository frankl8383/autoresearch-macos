# IJMI v2 Submission Cleanup Plan

Date: 2026-05-06

This plan implements the latest GPT-5.5 Pro review while preserving the
current scientific framing: claim-safety and reproducibility audit, not
PubMedQA SOTA, clinical decision support, or agent-superiority evidence.

## Objectives

1. Fix package-internal provenance consistency by rebuilding
   `outputs/run_registry.tsv` so that the 10 validation-only prospective
   mini-run rows are indexed.
2. Replace remaining external-registration language with safer wording:
   `pre-specified`, `local provenance`, and `not externally registered`.
3. Tighten the IJMI manuscript draft around non-clinical scope, single-author
   author-adjudicated case review, exact AI-tool disclosure, and repository
   availability placeholders.
4. Keep the main evidence on validation repeated-seed audit, full pairwise
   controls, proxy-metric mismatch, context-use sanity, calibration sanity, and
   claim-safety gates.
5. Leave PubMedQA test results as post-freeze audit-only artifacts.

## Implementation Checklist

- [x] Update `docs/ijmi_manuscript_v2_20260506.md`.
- [x] Update prospective mini-run protocol, results, and provenance documents.
- [x] Update IJMI transparency appendix and GPT-5.5 Pro review prompt.
- [x] Rebuild `outputs/run_registry.tsv`.
- [x] Verify prospective mini-run rows, word counts, risky wording, and Python
      script syntax.
- [x] Repack the IJMI v2 review package for another GPT-5.5 Pro audit.

## Remaining Limitations to Keep Explicit

- Single-author, AI-assisted audit.
- No independent second human reviewer yet.
- Original protocol was retrospective; only the mini-run was pre-specified.
- PubMedQA test was opened and is audit-only.
- SciFact is a reference stress test, not agent external validation.
- Apple Silicon/MPS is the studied low-resource hardware setting, not a
  hardware-generalizable result.
