# IJMI Data and Code Availability Package

Date: 2026-05-06

Purpose: prepare an IJMI-facing data/code availability and FAIR release plan
for the PubMedQA autoresearch claim-safety audit. This document follows the
same conservative boundary as the manuscript: the work is a non-clinical
methods audit, not a clinical decision-support system or PubMedQA performance
claim.

## Ready-to-Paste Data Availability

This study reused public PubMedQA PQA-L and SciFact data from their original
sources. The manuscript reproducibility package at
https://github.com/frankl8383/autoresearch-macos/tree/ijmi-submission-v2,
GitHub release tag
https://github.com/frankl8383/autoresearch-macos/releases/tag/ijmi-v2.0.0-20260507,
contains processed split metadata, the run registry, per-run prediction files,
metric tables, paired bootstrap summaries, figure source data, configuration
files, experiment cards, test-freeze documentation, and AI-use/protocol audit
documents. Large local caches, virtual environments, and downloaded model
weight caches are not included because they can be regenerated from the
documented scripts and public sources.

## Ready-to-Paste Code Availability

The code used for data preparation, training, repeated-seed audits, baseline
evaluation, prediction-level analysis, context-use checks, calibration
diagnostics, prospective mini-run replication, figure generation, and
manuscript table generation is available at
https://github.com/frankl8383/autoresearch-macos/tree/ijmi-submission-v2,
GitHub release tag
https://github.com/frankl8383/autoresearch-macos/releases/tag/ijmi-v2.0.0-20260507.

## Public Source Datasets to Cite

| Dataset | Role in this manuscript | Access route to cite |
| --- | --- | --- |
| PubMedQA PQA-L | Primary non-clinical biomedical evidence-QA case study | PubMedQA paper and project source |
| SciFact | External reference stress test for related scientific evidence classification | SciFact paper and public dataset source |
| BiomedBERT model weights | Frozen biomedical encoder reference baseline | Hugging Face model card / original PubMedBERT-BiomedBERT paper |

## Generated/Processed Artifacts to Include in Release

| Artifact family | Suggested release location | Why it matters |
| --- | --- | --- |
| `results_biomed.tsv`, `results_repeated_controls.tsv`, `results_locked_replicates.tsv` | Repository release root or `outputs/` | Search trace and repeated-seed evidence |
| `outputs/run_registry.tsv` | `outputs/` | Provenance, opened-test status, selection stage, prediction/log paths |
| `outputs/predictions/` | `outputs/predictions/` | Prediction-level audit, paired bootstrap, per-class analysis |
| `outputs/manuscript_tables/` | `outputs/manuscript_tables/` | Full supplement table source |
| `outputs/ijmi_submission_tables/` | `outputs/ijmi_submission_tables/` | Main-text compact table source |
| `outputs/figures/` | `outputs/figures/` | Figure source exports, including SVG/PDF/PNG |
| `configs/repeated_seed_controls/` | `configs/` | Exact repeated-seed config reproduction |
| `configs/prospective_hypothesis_first/` | `configs/` | Pre-specified mini-run configs |
| `outputs/experiment_cards/` | `outputs/experiment_cards/` | Hypothesis-first protocol evidence |
| `docs/test_split_freeze_notice.md` | `docs/` | Test-freeze governance |
| `docs/deprecated_locked_replicates_notice.md` | `docs/` | Deprecated-runner caveat |
| `docs/ijmi_transparency_appendix_20260506.md` | `docs/` | IJMI ML transparency appendix draft |
| `docs/gpt55pro_*prompt*.md` and AI-use disclosure docs | `docs/` | AI-assisted audit provenance |

## Files to Exclude from Release

| Excluded item | Reason |
| --- | --- |
| Python virtual environments | Reproducible from dependency files; too large and platform-specific |
| Local Hugging Face/model-weight caches | Publicly redownloadable; large cache files are not manuscript source data |
| Local raw cache directories containing duplicated public dataset downloads | Public sources should be cited; processed split metadata should be released instead |
| Temporary logs unrelated to reported runs | Avoid confusing reviewers with non-evidence artifacts |
| macOS metadata files such as `.DS_Store` | Not scientific data |

## Repository Actions Before Submission

1. Create a clean public or private-for-review repository release containing
   the artifact families listed above.
2. Add a top-level `README.md` with manuscript title, non-clinical scope,
   hardware/software notes, and exact reproduction entry points.
3. Add a `MANIFEST.tsv` or extend `outputs/run_registry.tsv` so reviewers can
   map each table and figure to source files.
4. Add a licence for code and a separate data-use note for reused PubMedQA and
   SciFact sources.
5. If possible, archive the release with Zenodo, OSF, Figshare, or an
   institutional repository to obtain a DOI.
6. If a DOI is later minted through Zenodo, OSF, Figshare, or an institutional
   repository, replace the GitHub-only release reference with the DOI before
   submission.

## FAIR Metadata Checklist

- Title of release matches the manuscript title or short title.
- Creator is the sole author, with affiliation and ORCID if available.
- Release has a version tag, date, licence, and persistent identifier if
  available. The current planned release has a GitHub tag but no DOI yet.
- README explains directory structure, file formats, key columns, seed values,
  split governance, and the test-freeze rule.
- Figure source data are present for all main and supplementary figures.
- Config JSON files are linked to run-registry rows.
- Prediction files are linked to metrics and bootstrap summaries.
- Reused public datasets are cited and not redistributed in a way that
  conflicts with their source terms.
- Local Apple Silicon/MPS hardware dependence is stated.

## Missing Information / Risk Flags

- A GitHub release tag is specified; no DOI has been assigned yet.
- Confirm whether the submission repository will be public immediately or
  private-for-review with a reviewer access link.
- Add licence information for code and generated outputs.
- Add exact package/environment lockfile notes if the final release differs
  from the current local workspace.
- Confirm whether downloaded public dataset caches are excluded and whether
  processed split files are sufficient for reviewers to reproduce tables.

## 中文核对

- 投稿前必须把仓库 URL、release tag 或 DOI 填进去，不能保留占位符。
- 不建议只写“数据可向通讯作者索取”；这篇文章的说服力来自公开预测文件、run registry、配置和图表源数据。
- 大模型缓存、虚拟环境、重复下载的公开数据缓存不需要放进 release，但要让读者能按脚本重新生成。
- PubMedQA test 已打开这一点仍需保留为 audit-only，不要在数据声明或 README 里写成 blind test。
