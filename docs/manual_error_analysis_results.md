# PubMedQA Manual Error Analysis Package

Date: 2026-05-04

## Purpose

This package converts repeated-seed PubMedQA validation predictions into a
manual biomedical error-analysis table. The goal is to make the agent
auxiliary objective interpretable at the example level:

```text
Did the agent only change aggregate macro-F1, or did it change recognizable
biomedical evidence behaviors such as no-effect conclusions, over-correction,
and seed instability?
```

The package uses validation predictions only. It does not use the PubMedQA test
split for method development or example selection.

## Outputs

```text
outputs/innovation_audit/manual_error_analysis/
  error_analysis_candidates.tsv
  manual_error_analysis_template.tsv
  manual_error_analysis_final_draft.tsv
  manual_error_analysis_gpt55pro_confirmed.tsv
  manual_error_analysis_final_reviewed.tsv
  pubmed_full_abstracts.tsv
  pubmed_full_abstracts.xml
  agent_effect_summary.tsv
  heuristic_category_summary.tsv
  README.md
```

## How the Candidate Table Was Built

Input tables:

```text
outputs/innovation_audit/example_instability/agent_vs_random_example_deltas.tsv
outputs/innovation_audit/example_instability/example_instability_by_config.tsv
~/.cache/autoresearch_biomed/processed/val.jsonl
```

The script merges prediction behavior with the PubMedQA question, context
snippet, long-answer snippet, and PMID. It then assigns preliminary heuristic
categories based on biomedical evidence language. These labels are triage
labels only and require manual review.

Script:

```bash
uv run python analysis/build_manual_error_analysis_table.py \
  --deltas outputs/innovation_audit/example_instability/agent_vs_random_example_deltas.tsv \
  --instability outputs/innovation_audit/example_instability/example_instability_by_config.tsv \
  --processed ~/.cache/autoresearch_biomed/processed/val.jsonl \
  --outdir outputs/innovation_audit/manual_error_analysis \
  --top-n 24
```

## Main Example-Level Findings

### Agent Corrected Random Yes-Collapse

The agent auxiliary configuration corrected a random-primary yes prediction on
12 no-labeled examples:

```text
agent_effect_type                    truth  n   mean_delta_correct  mean_delta_truth_prob
agent_corrected_random_yes_collapse  no     12  +0.6833             +0.2009
```

Representative examples include:

| PMID | Truth | Preliminary Category | Question |
| --- | --- | --- | --- |
| 27554179 | no | negative_or_no_effect | Is routine dissection of the station 9 lymph nodes really necessary for primary lung cancer? |
| 18435678 | no | negative_or_no_effect | Kell alloimmunization in pregnancy: associated with fetal thrombocytopenia? |
| 20304513 | no | negative_or_no_effect | Is (18)F-FDG a surrogate tracer to measure tumor hypoxia? |
| 10781708 | no | negative_or_no_effect | Thrombosis prophylaxis in hospitalised medical patients: does prophylaxis in all patients make sense? |

This supports the interpretation that the auxiliary objective partially moved
the model away from yes-majority collapse.

### Agent Over-Corrected Random Correct Predictions

The same agent auxiliary behavior also created stable errors on yes-labeled
examples:

```text
agent_effect_type                   truth  n  mean_delta_correct  mean_delta_truth_prob
agent_overcorrected_random_correct  yes    8  -0.7750             -0.2200
```

Representative examples include:

| PMID | Truth | Preliminary Category | Question |
| --- | --- | --- | --- |
| 23999452 | yes | positive_effect_or_association | Does hypoglycaemia increase the risk of cardiovascular events? |
| 23972333 | yes | positive_effect_or_association | Has the prevalence of health care services use increased over the last decade (2001-2009) in elderly people? |
| 23453079 | yes | procedure_or_surgery | Does prostate morphology affect outcomes after holmium laser enucleation? |
| 24191126 | yes | positive_effect_or_association | Is CA72-4 a useful biomarker in differential diagnosis between ovarian endometrioma and epithelial ovarian cancer? |

This supports a balanced manuscript claim: agent auxiliary changed class
behavior, but it was not a globally better strategy.

### Seed Instability

The agent auxiliary configuration introduced meaningful seed instability in
many examples:

```text
agent_effect_type            truth  n   mean_agent_flip_rate
agent_increased_instability  yes    27  0.4222
agent_increased_instability  no     13  0.4154
agent_increased_instability  maybe  6   0.4000
```

This aligns with the paper's audit framing: repeated seeds and example-level
review are necessary before making claims about autonomous biomedical
experimentation.

## Heuristic Category Summary

The most common preliminary categories in the validation error-analysis table
were:

```text
positive_effect_or_association / yes: 32
uncertain_or_qualified_conclusion / yes: 25
negative_or_no_effect / no: 15
uncertain_or_qualified_conclusion / maybe: 12
positive_effect_or_association / no: 11
```

These categories should be manually consolidated before manuscript submission.

## Recommended Manual Review Fields

The template already contains blank columns:

```text
manual_error_category
manual_error_note
include_in_manuscript
```

An AI-assisted draft annotation table has also been generated:

```text
outputs/innovation_audit/manual_error_analysis/manual_error_analysis_final_draft.tsv
outputs/manuscript_tables/table8_manual_error_taxonomy_draft.tsv
```

Important caveat:

```text
This draft is not a final human manual annotation. Every row is marked
needs_author_confirmation and should be checked by the author before manuscript
submission.
```

## GPT-5.5 Pro Confirmation Review

GPT-5.5 Pro subsequently reviewed the 24 candidate examples and gave a
Conditional Go verdict for illustrative error analysis. The review confirmed
that the cases support a conservative behavior-audit story, but not a claim of
improved biomedical reasoning or definitive expert adjudication.

Reviewed outputs:

```text
outputs/innovation_audit/manual_error_analysis/manual_error_analysis_gpt55pro_confirmed.tsv
outputs/manuscript_tables/table8_manual_error_taxonomy_reviewed.tsv
outputs/manuscript_tables/table9_manual_error_main_text_examples.tsv
outputs/manuscript_tables/table10_manual_error_revised_taxonomy.tsv
```

Confirmation summary:

```text
confirmed / main_text_example / no full abstract needed: 6
confirmed / supplementary_table_only / no full abstract needed: 5
revise / supplementary_table_only: 3
needs_full_abstract / needs_more_review: 10
```

Main-text eligible examples:

```text
18435678  corrected no: Kell alloimmunization and fetal thrombocytopenia
20304513  corrected no: FDG is not a surrogate tracer for tumor hypoxia
19459018  corrected no: high CA19-9 alone should not preclude surgery
23999452  overcorrected yes: hypoglycaemia and cardiovascular risk
24191126  overcorrected yes: CA72-4 biomarker utility
21951591  seed instability: chronic low-back pain motor performance
```

The maybe-class examples should not be used in the main text until full
abstracts are reviewed. They are better framed as `maybe_class_failure_or_label_ambiguity`
rather than as evidence of agent reasoning.

## Full-Abstract Adjudication

The examples marked `needs_full_abstract` were fetched from PubMed with NCBI
E-utilities and reviewed using complete abstracts. This resolved all previously
flagged full-abstract cases, but did not promote any maybe-class example to
main-text use.

Generated artifacts:

```text
analysis/fetch_pubmed_full_abstracts.py
analysis/apply_full_abstract_adjudication.py
outputs/innovation_audit/manual_error_analysis/pubmed_full_abstracts.tsv
outputs/innovation_audit/manual_error_analysis/pubmed_full_abstracts.xml
outputs/innovation_audit/manual_error_analysis/manual_error_analysis_final_reviewed.tsv
outputs/manuscript_tables/table11_full_abstract_adjudication.tsv
outputs/manuscript_tables/table12_manual_error_final_use_summary.tsv
```

Final use summary after full-abstract review:

```text
main_text_example: 6
supplementary_table_only: 18
needs_full_abstract: 0
```

Full-abstract review changed the status of several cases:

```text
27554179  confirmed corrected-no case, supplement only
23453079  mixed/partial yes overcorrection, supplement only
10430303  qualified yes with no clinical-significance caveat, supplement only
19504993  confirmed clear yes overcorrection, supplement only
23379759  confirmed clear yes seed-instability case, supplement only
19351635  maybe-class care-adequacy ambiguity, supplement only
20736672  revise to maybe-label ambiguity with yes-like conclusion
16538201  revise to mixed positive/maybe ambiguity
27184293  qualified safety/no-effect maybe ambiguity, supplement only
25592625  mixed no/monitoring-caution case, supplement only
15483019  qualified yes prognostic-bias instability, supplement only
```

Draft Table 8 currently summarizes 24 selected validation examples:

```text
agent_corrected_no_example / random_yes_collapse_corrected_by_agent / no: 7
agent_overcorrected_yes_example / agent_overcorrection_from_yes / yes: 8
seed_instability_maybe / seed_instability / maybe: 2
seed_instability_yes / seed_instability / yes: 5
agent_and_random_both_wrong / maybe_label_ambiguity / maybe: 2
```

Recommended manual categories:

```text
negation_or_no_effect
positive_association
qualified_or_uncertain_conclusion
statistical_significance
observational_association
intervention_comparison
diagnostic_or_biomarker
procedure_or_surgery
agent_overcorrection
seed_instability
```

Revised taxonomy recommended by GPT-5.5 Pro:

```text
agent_corrected_no_collapse_negative_or_no_effect
agent_corrected_no_collapse_limited_utility_or_independence
agent_overcorrected_clear_yes
agent_overcorrected_or_unstable_qualified_yes
seed_instability_on_clear_yes
maybe_class_failure_or_label_ambiguity
```

## Manuscript Interpretation

Strong wording:

```text
An illustrative review of selected PubMedQA validation examples suggested that
the agent-discovered auxiliary objective altered class behavior rather than
improving biomedical reasoning. It corrected several no-labeled examples with
explicit negative, no-effect, or limited-utility conclusions where the
BPB-selected random model consistently predicted yes, but it also
over-corrected clear yes-labeled positive-association examples and left maybe
or qualified cases unstable or unresolved.
```

Avoid:

```text
The agent learned better biomedical reasoning.
```

## References

1. PubMedQA paper: https://aclanthology.org/D19-1259/
2. PubMedQA code/data: https://github.com/pubmedqa/pubmedqa
3. SciFact paper: https://aclanthology.org/2020.emnlp-main.609/
4. SciFact code/data: https://github.com/allenai/scifact
5. NCBI PubMed records: https://pubmed.ncbi.nlm.nih.gov/
