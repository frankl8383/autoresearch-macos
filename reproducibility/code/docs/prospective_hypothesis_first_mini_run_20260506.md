# Prospective Hypothesis-First Mini-Run Protocol

Date: 2026-05-06

Status: pre-run protocol. This document was written before executing the
prospective mini-run.

## Purpose

This mini-run demonstrates that the hypothesis-first audit protocol can be used
prospectively, rather than only as retrospective evidence grading. It does not
alter the main PubMedQA test-freeze status and must not be used to tune on the
PubMedQA test split.

## Research Question

Given the existing agent auxiliary finding, can a prospectively pre-specified
auxiliary-weight ablation show the expected macro-F1 / no-class recovery /
calibration trade-off on the locked PubMedQA validation split?

## Configurations

Both configurations use the random primary five-layer backbone and differ only
in delayed class-balanced auxiliary weight:

- `configs/prospective_hypothesis_first/aux_weight_0p02_20260506.json`
- `configs/prospective_hypothesis_first/aux_weight_0p10_20260506.json`

Fixed values:

- seeds: 42, 43, 44, 45, 46
- split: validation only
- phase label: `prospective_aux_weight_20260506`
- no PubMedQA test use
- no architecture, tokenizer, prompt, split, or evaluator changes

## Pre-Specified Hypotheses

### H1: Weak Auxiliary Weight 0.02

Expected benefit: may preserve part of the agent auxiliary's no-class recovery
while reducing the accuracy and calibration harm seen with weight 0.05.

Expected harm: the effect may be too weak to meaningfully improve macro-F1 or
no-class F1 relative to random primary.

### H2: Strong Auxiliary Weight 0.10

Expected benefit: may increase no-class recovery more strongly than weight
0.05.

Expected harm: may overcorrect yes examples, lower accuracy, worsen Brier/ECE,
and still fail the maybe class.

## Pass/Fail Gates

Protocol feasibility passes if:

- both configurations complete five validation seeds;
- prediction TSVs are written for every run;
- no PubMedQA test command is executed;
- results are summarized in `outputs/prospective_mini_run/`;
- the manuscript treats the runs as a prospective protocol demonstration, not
  as new confirmatory test evidence.

Class-behavior evidence is interpreted cautiously:

- macro-F1 or no-class F1 improvements must be reported with accuracy and
  Brier trade-offs;
- stronger macro-F1 alone cannot support a biomedical reasoning claim;
- any result is exploratory unless compared with existing random/manual/agent
  controls and reference baselines.

## Allowed Wording

The prospective mini-run demonstrates the feasibility of pre-specifying
expected benefits, expected harms, and validation-only gates before running an
autonomous biomedical NLP experiment.

## Forbidden Wording

- The prospective mini-run validates the agent strategy.
- The prospective mini-run uses PubMedQA test confirmation.
- The best auxiliary weight is the best low-resource biomedical model.
- Weight changes prove biomedical evidence reasoning.
