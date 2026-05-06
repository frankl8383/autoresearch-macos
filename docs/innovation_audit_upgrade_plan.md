# Innovation Upgrade Plan for the PubMedQA Autoresearch Study

Date: 2026-05-04

## Revised Innovation Positioning

The strongest publishable contribution is no longer "an agent trains a better
PubMedQA model." The stronger and more defensible contribution is:

```text
An auditable low-resource biomedical autonomous experimentation framework that
measures proxy-metric mismatch, seed instability, intervention traceability,
and minority-class behavior in biomedical evidence question answering.
```

This framing connects the project to autonomous ML experimentation benchmarks
while keeping the biomedical novelty clear: the unit of analysis is not only
model score, but whether autonomous training decisions remain reliable under
biomedical evidence QA constraints.

## External Reference Anchors

1. MLAgentBench evaluates language agents on end-to-end ML experimentation
   tasks and uses hidden evaluation files in benchmark folders.
2. MLE-bench evaluates AI agents on real-world machine-learning engineering
   tasks.
3. CORE-Bench frames scientific agents around computational reproducibility,
   including tasks from medicine.
4. The AI Scientist line of work motivates autonomous scientific loops, but
   also makes auditability and reproducibility important.
5. PubMedQA and SciFact provide biomedical/scientific evidence tasks where
   accuracy can hide minority-class behavior.
6. scikit-learn calibration guidance supports reporting probabilistic scores
   such as Brier score while noting that Brier alone does not isolate
   calibration.

## Implemented Audit Modules

### 1. Proxy-Metric Mismatch Audit

Goal:

```text
Quantify when language-model validation BPB ranks configurations differently
from downstream PubMedQA metrics.
```

Outputs:

```text
outputs/innovation_audit/proxy_metric_mismatch/
  proxy_metric_rank_table.tsv
  proxy_metric_mismatch_summary.tsv
  proxy_metric_pareto_conflicts.tsv
  README.md
```

Key result:

```text
For macro-F1, seed-level Spearman between lm_val_bpb and macro-F1 was +0.389,
opposite the expected direction if lower BPB were a sufficient proxy. The
BPB-selected random primary configuration ranked 6th of 7 by macro-F1, while
the agent auxiliary configuration ranked 1st by macro-F1 but 5th by BPB.
```

Manuscript use:

```text
This becomes a named method contribution: Proxy-Metric Mismatch Audit.
```

### 2. Per-Example Instability Audit

Goal:

```text
Identify PubMedQA examples whose predictions change across seeds or whose
behavior changes between agent auxiliary and random primary configurations.
```

Outputs:

```text
outputs/innovation_audit/example_instability/
  example_instability_by_config.tsv
  agent_vs_random_example_deltas.tsv
  high_instability_examples.tsv
  agent_random_shift_examples.tsv
  README.md
```

Key result:

```text
The audit identifies examples where agent auxiliary consistently corrected
random primary yes-only errors on no-labeled questions, and examples where it
over-corrected yes-labeled questions into no/maybe predictions. These examples
are candidates for biomedical error analysis.
```

Manuscript use:

```text
This supports a Results subsection on seed instability and qualitative
biomedical error analysis.
```

### 3. Agent Trace Taxonomy

Goal:

```text
Make each search step auditable by intervention family, search group, status,
metric deltas, and proxy/downstream conflict.
```

Outputs:

```text
outputs/innovation_audit/agent_trace_taxonomy/
  experiment_trace_taxonomy.tsv
  trace_group_summary.tsv
  trace_family_summary.tsv
  README.md
```

Key result:

```text
The agent attempted four auxiliary-objective interventions; the best single-run
macro-F1 came from this family, but repeated-seed analysis showed metric-specific
benefit rather than global improvement. Random hyperparameter search had many
proxy/downstream conflicts, reinforcing the need for trace-level audit.
```

Manuscript use:

```text
This supports a Methods subsection on agent traceability and a Results table
summarizing intervention classes.
```

## Remaining Work to Maximize Novelty

### Immediate

1. Add a compact "audit framework" workflow figure:

```text
search trace -> repeated seeds -> proxy mismatch -> per-example instability
             -> reference baselines -> external stress test
```

2. Manually annotate 10-20 high-priority PubMedQA examples from:

```text
outputs/innovation_audit/manual_error_analysis/manual_error_analysis_template.tsv
```

Suggested error categories:

```text
negation_or_no_effect
statistical_significance
observational_association
intervention_comparison
ambiguous_or_maybe_evidence
overcorrection_from_yes_to_no
```

Automated triage has now been generated in:

```text
outputs/innovation_audit/manual_error_analysis/
  manual_error_analysis_template.tsv
  manual_error_analysis_final_draft.tsv
  agent_effect_summary.tsv
  heuristic_category_summary.tsv
```

Key triage findings:

```text
agent_corrected_random_yes_collapse / no: 12 examples,
mean delta correct rate +0.6833.

agent_overcorrected_random_correct / yes: 8 examples,
mean delta correct rate -0.7750.

agent_increased_instability: 46 examples across yes/no/maybe,
mean agent flip rate around 0.40.
```

The current `manual_error_analysis_final_draft.tsv` is AI-assisted and marked
`needs_author_confirmation`; it should not be described as final human manual
error analysis until the author checks the selected examples.

3. Convert the three audit modules into a short Methods subsection:

```text
Audit framework for autonomous biomedical experimentation.
```

### Optional Higher-Impact Extension

1. Apply only the audit framework, not new training, to SciFact predictions.
2. Add one external task table showing that class-wise audit remains necessary
   beyond PubMedQA.
3. Keep PubMedQA test untouched for any further method selection.

## Suggested Manuscript Claim

Strong:

```text
We propose and instantiate a low-resource audit framework for autonomous
biomedical ML experimentation, showing that a language-model proxy metric can
select configurations with inferior downstream minority-class behavior.
```

Avoid:

```text
The agent discovered a superior biomedical QA model.
```

## Script Commands

```bash
uv run python analysis/audit_proxy_metric_mismatch.py \
  --results results_repeated_controls.tsv \
  --outdir outputs/innovation_audit/proxy_metric_mismatch

uv run python analysis/audit_example_instability.py \
  --results results_repeated_controls.tsv \
  --processed ~/.cache/autoresearch_biomed/processed/val.jsonl \
  --outdir outputs/innovation_audit/example_instability

uv run python analysis/audit_agent_trace_taxonomy.py \
  --results results_biomed.tsv \
  --outdir outputs/innovation_audit/agent_trace_taxonomy
```

## References and Code Repositories

1. MLAgentBench: https://arxiv.org/abs/2310.03302
2. MLAgentBench code: https://github.com/snap-stanford/MLAgentBench
3. MLE-bench code: https://github.com/openai/mle-bench
4. CORE-Bench: https://arxiv.org/abs/2409.11363
5. The AI Scientist: https://arxiv.org/abs/2408.06292
6. PubMedQA paper: https://aclanthology.org/D19-1259/
7. PubMedQA code/data: https://github.com/pubmedqa/pubmedqa
8. SciFact code/data: https://github.com/allenai/scifact
9. scikit-learn probability calibration: https://scikit-learn.org/stable/modules/calibration.html
