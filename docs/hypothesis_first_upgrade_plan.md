# Hypothesis-First Upgrade Plan

Date: 2026-05-05

## Goal

Upgrade the project from a collection of PubMedQA autoresearch results into a
submission-ready biomedical informatics audit protocol.

The guiding idea is:

```text
Agent-generated hypotheses are not agent-proven improvements.
```

Implementation status: completed for the current retrospective PubMedQA audit
package. Future agent experiments should use this protocol prospectively.

## Detailed Plan

### Step 1: Add Agent Prior Knowledge

Create a short document that every future agent run must read before proposing
an experiment. It covers PubMedQA imbalance, `lm_val_bpb` proxy limits,
question-only artifacts, calibration caveats, test-freeze rules, and claim
boundaries.

Output:

```text
docs/agent_prior_knowledge.md
```

### Step 2: Convert Autoresearch to Hypothesis-First Protocol

Add a protocol that requires an experiment card before each run and separates
builder and auditor roles.

Output:

```text
docs/hypothesis_first_autoresearch_protocol.md
```

### Step 3: Formalize Volatility and Claim Gates

Create a script that reads the current repeated-seed, pairwise, and calibration
tables and produces:

- allowed claims;
- forbidden claims;
- conditional claims;
- guardrail checklist;
- experiment cards.

Output:

```text
analysis/build_hypothesis_audit_package.py
outputs/hypothesis_audit/
outputs/experiment_cards/
```

### Step 4: Update the Agent-Facing Program

Revise `program_biomed.md` so future agent runs must follow the new prior
knowledge, experiment-card, repeated-seed, calibration, and claim-safety rules.

Output:

```text
program_biomed.md
```

### Step 5: Update Manuscript Framing

Add a Methods/Results framing around:

- hypothesis-first autonomous experimentation;
- claim safety;
- guardrail checklist;
- why agent auxiliary is class-behavior intervention, not global superiority.

Outputs:

```text
docs/manuscript_methods_results_draft.md
docs/manuscript_results_synthesis.md
docs/current_review_package_manifest.md
```

## IJMI-Oriented Contribution After Upgrade

```text
We present a claim-safe audit workflow for low-resource autonomous biomedical
NLP experimentation. The workflow combines prior knowledge, locked data and
evaluation, hypothesis cards, repeated-seed gates, pairwise control audits,
context-use checks, calibration diagnostics, and claim-safety rules. Applying
it to PubMedQA showed that an agent-generated auxiliary objective shifted
class behavior but did not establish global superiority.
```

## What This Upgrade Does Not Claim

- It does not claim the agent outperformed random search.
- It does not claim the model is clinically useful.
- It does not claim PubMedQA macro-F1 proves abstract-grounded reasoning.
- It does not claim SciFact validates the autoresearch small LM.
- It does not turn single-author illustrative review into expert consensus.
