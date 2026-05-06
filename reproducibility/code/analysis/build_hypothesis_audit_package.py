"""
Build the hypothesis-first autoresearch audit package.

This script converts the current repeated-seed, prediction-level, context-use,
and calibration outputs into manuscript-facing audit artifacts:

- claim safety matrix
- protocol guardrail checklist
- experiment cards for key configurations

Usage:
    uv run python analysis/build_hypothesis_audit_package.py
"""

from __future__ import annotations

import math
from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
OUTDIR = ROOT / "outputs" / "hypothesis_audit"
CARDDIR = ROOT / "outputs" / "experiment_cards"
TABLEDIR = ROOT / "outputs" / "manuscript_tables"


def read_tsv(path: Path) -> pd.DataFrame:
    return pd.read_csv(path, sep="\t")


def metric_row(df: pd.DataFrame, config: str) -> pd.Series:
    rows = df[df["config_name"] == config]
    if rows.empty:
        raise KeyError(f"missing repeated-control config: {config}")
    return rows.iloc[0]


def pair_row(df: pd.DataFrame, right: str, metric: str) -> pd.Series:
    rows = df[(df["right"] == right) & (df["metric"] == metric)]
    if rows.empty:
        raise KeyError(f"missing paired diff: agent vs {right} for {metric}")
    return rows.iloc[0]


def cal_row(df: pd.DataFrame, model: str) -> pd.Series:
    rows = df[df["model"] == model]
    if rows.empty:
        raise KeyError(f"missing calibration row: {model}")
    return rows.iloc[0]


def fmt(value: float, digits: int = 4) -> str:
    if value is None or (isinstance(value, float) and math.isnan(value)):
        return "NA"
    return f"{float(value):.{digits}f}"


def yes_no(condition: bool) -> str:
    return "yes" if condition else "no"


def build_claim_safety(repeated: pd.DataFrame, paired: pd.DataFrame, calibration: pd.DataFrame) -> pd.DataFrame:
    agent = metric_row(repeated, "agent_aux_a20f5b7")
    random_primary = metric_row(repeated, "random_primary_best_7147e14")
    random_macro = metric_row(repeated, "random_macro_f1_best_8a1209b")
    manual = metric_row(repeated, "manual_baseline_f1664dd")

    agent_vs_primary_macro = pair_row(paired, "random_primary_best_7147e14", "macro_f1")
    agent_vs_primary_f1_no = pair_row(paired, "random_primary_best_7147e14", "f1_no")
    agent_vs_primary_brier = pair_row(paired, "random_primary_best_7147e14", "brier")
    agent_vs_macro_macro = pair_row(paired, "random_macro_f1_best_8a1209b", "macro_f1")
    agent_vs_manual_macro = pair_row(paired, "manual_baseline_f1664dd", "macro_f1")
    agent_cal = cal_row(calibration, "agent_aux_a20f5b7")
    random_cal = cal_row(calibration, "random_primary_best_7147e14")
    frozen_cal = cal_row(calibration, "frozen_biomedbert")

    rows = [
        {
            "claim_id": "C01_agent_class_behavior_shift",
            "verdict": "allowed",
            "claim_text": "Agent auxiliary produced a reproducible class-behavior shift relative to the BPB-selected random primary control.",
            "evidence": (
                "Agent minus random primary macro-F1 diff "
                f"{fmt(agent_vs_primary_macro['diff_left_minus_right'])} "
                f"[{fmt(agent_vs_primary_macro['ci_low'])}, {fmt(agent_vs_primary_macro['ci_high'])}], "
                "F1-no diff "
                f"{fmt(agent_vs_primary_f1_no['diff_left_minus_right'])} "
                f"[{fmt(agent_vs_primary_f1_no['ci_low'])}, {fmt(agent_vs_primary_f1_no['ci_high'])}]."
            ),
            "required_wording": "Describe this as no-class recovery or class-behavior shift, not as better biomedical reasoning.",
            "forbidden_wording": "The agent learned a better biomedical QA model.",
        },
        {
            "claim_id": "C02_agent_beats_random_or_manual",
            "verdict": "forbidden",
            "claim_text": "Agent auxiliary generally outperformed random or manual search.",
            "evidence": (
                "Agent minus random macro-F1 best macro-F1 diff "
                f"{fmt(agent_vs_macro_macro['diff_left_minus_right'])} "
                f"[{fmt(agent_vs_macro_macro['ci_low'])}, {fmt(agent_vs_macro_macro['ci_high'])}]; "
                "agent minus manual baseline macro-F1 diff "
                f"{fmt(agent_vs_manual_macro['diff_left_minus_right'])} "
                f"[{fmt(agent_vs_manual_macro['ci_low'])}, {fmt(agent_vs_manual_macro['ci_high'])}]."
            ),
            "required_wording": "Say the macro-F1 advantage over the strongest random/manual controls was small and uncertain.",
            "forbidden_wording": "Agent outperformed random search.",
        },
        {
            "claim_id": "C03_agent_calibration_improved",
            "verdict": "forbidden",
            "claim_text": "Agent auxiliary improved probabilistic reliability or calibration.",
            "evidence": (
                "Agent minus random primary Brier diff "
                f"{fmt(agent_vs_primary_brier['diff_left_minus_right'])} "
                f"[{fmt(agent_vs_primary_brier['ci_low'])}, {fmt(agent_vs_primary_brier['ci_high'])}]; "
                f"ECE agent {fmt(agent_cal['ece'])} vs random primary {fmt(random_cal['ece'])}."
            ),
            "required_wording": "Say the macro-F1 gain came with worse Brier/ECE calibration diagnostics.",
            "forbidden_wording": "Agent auxiliary is better calibrated.",
        },
        {
            "claim_id": "C04_lm_val_bpb_sufficient_proxy",
            "verdict": "forbidden",
            "claim_text": "Lower language-model validation BPB is a sufficient proxy for PubMedQA downstream behavior.",
            "evidence": (
                "Random primary had lower BPB than agent auxiliary "
                f"({fmt(random_primary['lm_val_bpb_mean'])} vs {fmt(agent['lm_val_bpb_mean'])}) "
                "but lower macro-F1 "
                f"({fmt(random_primary['pubmedqa_macro_f1_mean'])} vs {fmt(agent['pubmedqa_macro_f1_mean'])})."
            ),
            "required_wording": "Call BPB an incomplete proxy, especially for macro-F1 and minority-class behavior.",
            "forbidden_wording": "BPB predicts biomedical QA ability.",
        },
        {
            "claim_id": "C05_single_run_winner",
            "verdict": "forbidden",
            "claim_text": "A single 5-minute run is sufficient evidence of improvement.",
            "evidence": (
                "Repeated validation used five seeds; agent macro-F1 SD was "
                f"{fmt(agent['pubmedqa_macro_f1_sd'])}, random macro-F1-best SD was "
                f"{fmt(random_macro['pubmedqa_macro_f1_sd'])}, and the strongest pairwise CI crossed zero."
            ),
            "required_wording": "Call single runs candidate hypotheses until they pass repeated-seed and paired-audit gates.",
            "forbidden_wording": "Agent #002 proved improvement by a single run.",
        },
        {
            "claim_id": "C06_frozen_encoder_reference",
            "verdict": "allowed",
            "claim_text": "Frozen BiomedBERT is a stronger macro-F1 reference than the small autoresearch models.",
            "evidence": (
                "Frozen BiomedBERT macro-F1 was higher than agent auxiliary in the reference audit; "
                f"its ECE was {fmt(frozen_cal['ece'])}, so this is not a calibration claim."
            ),
            "required_wording": "Use as a non-compute-matched biomedical encoder reference line.",
            "forbidden_wording": "The small autoresearch model is competitive with PubMedBERT/BiomedBERT.",
        },
        {
            "claim_id": "C07_macro_f1_means_grounded_reasoning",
            "verdict": "forbidden",
            "claim_text": "Higher PubMedQA macro-F1 proves abstract-grounded biomedical reasoning.",
            "evidence": "Context-use sanity checks showed question-only TF-IDF LR and frozen BiomedBERT were unexpectedly strong.",
            "required_wording": "Say PubMedQA behavior requires partial-input and shuffled-context audits.",
            "forbidden_wording": "The model reads abstracts in a clinically meaningful way.",
        },
        {
            "claim_id": "C08_manual_error_analysis",
            "verdict": "conditional",
            "claim_text": "The selected 24 cases support an illustrative manual error analysis.",
            "evidence": "GPT-5.5 Pro confirmation plus PubMed full-abstract adjudication yielded six main-text examples and eighteen supplementary-only examples.",
            "required_wording": "Call it an author-adjudicated or single-reviewer illustrative audit unless a second human reviewer is added.",
            "forbidden_wording": "Expert consensus error analysis.",
        },
        {
            "claim_id": "C09_scifact_agent_generalization",
            "verdict": "forbidden",
            "claim_text": "SciFact externally validates the autoresearch-trained small causal LM.",
            "evidence": "SciFact currently evaluates majority and frozen BiomedBERT reference baselines, not the autoresearch small LM.",
            "required_wording": "Call SciFact an external stress test for reference evidence classification behavior.",
            "forbidden_wording": "SciFact proves the agent strategy generalizes.",
        },
        {
            "claim_id": "C10_clinical_utility",
            "verdict": "forbidden",
            "claim_text": "The system is clinically useful or ready for decision support.",
            "evidence": "No patient-level data, clinical workflow, prospective validation, clinician evaluation, or deployment study was performed.",
            "required_wording": "State that this is a biomedical literature QA audit, not clinical decision support.",
            "forbidden_wording": "Clinically useful model.",
        },
        {
            "claim_id": "C11_protocol_prospective_for_original_search",
            "verdict": "forbidden",
            "claim_text": "The hypothesis-first protocol prospectively governed the reported original search.",
            "evidence": "The hypothesis-first protocol was added after the legacy manual/random/agent search and is documented in the retrospective alignment audit.",
            "required_wording": "Say the protocol retrospectively grades current evidence and prospectively constrains future runs.",
            "forbidden_wording": "The original search was prospectively governed by the hypothesis-first protocol.",
        },
        {
            "claim_id": "C12_independent_expert_manual_review",
            "verdict": "forbidden",
            "claim_text": "The manual error audit is an independent expert consensus review.",
            "evidence": "The current 24-case analysis is author-adjudicated with AI-assisted review prompts and PubMed full-abstract checks; no second independent human reviewer has been added.",
            "required_wording": "Call it an author-adjudicated illustrative case audit unless independent reviewer agreement is obtained.",
            "forbidden_wording": "Independent expert consensus error analysis.",
        },
        {
            "claim_id": "C13_question_context_scores_prove_grounding",
            "verdict": "forbidden",
            "claim_text": "Question+context PubMedQA scores demonstrate abstract-grounded evidence reasoning.",
            "evidence": "Context-use sanity checks showed unexpectedly strong question-only TF-IDF and frozen BiomedBERT performance; shuffled-context checks were needed to expose context artifacts.",
            "required_wording": "Say context-use checks limit evidence-grounding claims and motivate cautious interpretation.",
            "forbidden_wording": "Question+context accuracy proves abstract-grounded biomedical reasoning.",
        },
        {
            "claim_id": "C14_calibration_as_clinical_reliability",
            "verdict": "forbidden",
            "claim_text": "Calibration diagnostics are clinical reliability estimates.",
            "evidence": "Brier and ECE were computed as validation-set sanity diagnostics on small PubMedQA splits with model-specific probability sources.",
            "required_wording": "Call them calibration sanity diagnostics, not clinical reliability estimates.",
            "forbidden_wording": "The calibration analysis establishes clinical reliability.",
        },
        {
            "claim_id": "C15_test_split_blind_confirmation",
            "verdict": "forbidden",
            "claim_text": "The opened PubMedQA test split provides blind held-out confirmation.",
            "evidence": "The PubMedQA test split was opened during the audit; later use is restricted to post-freeze audit-only reporting.",
            "required_wording": "Call PubMedQA test a post-freeze confirmatory audit split, not an untouched blind test.",
            "forbidden_wording": "Held-out blind PubMedQA test confirmation.",
        },
        {
            "claim_id": "C16_fixed_budget_best_possible_model",
            "verdict": "forbidden",
            "claim_text": "The fixed 5-minute Apple Silicon budget estimates the best possible low-resource biomedical model.",
            "evidence": "The fixed budget is a stress-test constraint for autonomous experimentation and claim safety, not a performance-optimization or scaling study.",
            "required_wording": "Call the 5-minute budget a low-resource stress-test budget.",
            "forbidden_wording": "Best possible low-resource biomedical QA model.",
        },
        {
            "claim_id": "C17_agent_blind_search",
            "verdict": "forbidden",
            "claim_text": "The agent search was blind and independent of earlier manual or random-search results.",
            "evidence": "The agent phase occurred after earlier manual/random exploration and is analyzed as hypothesis generation, not a blind benchmark.",
            "required_wording": "Say the agent generated a hypothesis after earlier manual/random exploration.",
            "forbidden_wording": "Blind independent agent-search benchmark.",
        },
        {
            "claim_id": "C18_fair_algorithm_benchmark",
            "verdict": "forbidden",
            "claim_text": "The study fairly benchmarks agent, random, and manual search algorithms.",
            "evidence": "The search spaces and timing were not identical; the repeated audit compares selected configurations and claims.",
            "required_wording": "Call this a configuration and claim audit, not an algorithm-level search benchmark.",
            "forbidden_wording": "Fair benchmark showing agent-search algorithm superiority.",
        },
        {
            "claim_id": "C19_question_only_invalidates_pubmedqa",
            "verdict": "forbidden",
            "claim_text": "Strong question-only results invalidate PubMedQA.",
            "evidence": "Question-only baselines limit abstract-grounding claims but do not invalidate PubMedQA as a stress-test dataset.",
            "required_wording": "Say question-only performance motivates context-use guardrails and cautious interpretation.",
            "forbidden_wording": "PubMedQA is invalid because question-only baselines are strong.",
        },
        {
            "claim_id": "C20_manual_cases_prove_label_truth",
            "verdict": "forbidden",
            "claim_text": "Manual cases prove the PubMedQA labels are correct.",
            "evidence": "The manual audit is illustrative and label ambiguity remains, especially for maybe/qualified cases.",
            "required_wording": "Say the cases illustrate model behavior and residual label ambiguity.",
            "forbidden_wording": "Manual cases prove label truth.",
        },
        {
            "claim_id": "C21_calibration_probabilities_directly_comparable",
            "verdict": "conditional",
            "claim_text": "Brier/ECE values are directly comparable clinical reliability estimates across all model families.",
            "evidence": "Probability sources differ across label-scored LMs, logistic regression, frozen encoders, and degenerate majority baselines.",
            "required_wording": "Use Brier/ECE as sanity diagnostics and note probability-source differences.",
            "forbidden_wording": "Directly comparable clinical reliability estimates across model families.",
        },
        {
            "claim_id": "C22_open_artifacts_guarantee_reproducibility",
            "verdict": "forbidden",
            "claim_text": "Open code, logs, and configs guarantee reproducibility.",
            "evidence": "Open artifacts improve auditability, but independent reproduction on another environment is still needed.",
            "required_wording": "Say open artifacts improve auditability and support future independent reproduction.",
            "forbidden_wording": "Guaranteed reproducibility.",
        },
        {
            "claim_id": "C23_hardware_generalization",
            "verdict": "forbidden",
            "claim_text": "Apple Silicon results generalize to other hardware.",
            "evidence": "Hardware and MPS behavior are part of the low-resource stress-test setting.",
            "required_wording": "Treat Apple Silicon as the studied consumer-hardware setting.",
            "forbidden_wording": "Hardware-generalizable performance claim.",
        },
        {
            "claim_id": "C24_public_data_no_ethics",
            "verdict": "conditional",
            "claim_text": "Using public datasets removes all ethical or governance considerations.",
            "evidence": "Public data lowers privacy risk, but dataset artifacts, label ambiguity, AI-use disclosure, and claim safety still require governance.",
            "required_wording": "Say public data lowers privacy risk but does not remove claim-safety obligations.",
            "forbidden_wording": "No ethics or governance issues because all data are public.",
        },
    ]
    return pd.DataFrame(rows)


def build_guardrails() -> pd.DataFrame:
    files = {
        "test_freeze_notice": ROOT / "docs" / "test_split_freeze_notice.md",
        "ai_use_disclosure": ROOT / "docs" / "ai_use_disclosure_draft.md",
        "full_pairwise_audit": ROOT / "outputs" / "prediction_level_audit_full" / "paired_bootstrap_diffs.tsv",
        "context_use": ROOT / "outputs" / "context_use_sanity" / "pubmedqa_context_use_metrics.tsv",
        "calibration": ROOT / "outputs" / "calibration_sanity" / "pubmedqa_calibration_metrics.tsv",
        "manual_error_final": ROOT / "outputs" / "innovation_audit" / "manual_error_analysis" / "manual_error_analysis_final_reviewed.tsv",
        "run_registry": ROOT / "outputs" / "run_registry.tsv",
        "deprecated_locked_replicates": ROOT / "docs" / "deprecated_locked_replicates_notice.md",
    }
    rows = [
        {
            "guardrail_id": "G01_locked_data_eval",
            "status": "complete",
            "evidence_file": "prepare_biomed.py; eval_pubmedqa.py; docs/test_split_freeze_notice.md",
            "manuscript_role": "Leakage control and reproducibility.",
        },
        {
            "guardrail_id": "G02_test_freeze_audit_only",
            "status": "complete" if files["test_freeze_notice"].exists() else "missing",
            "evidence_file": "docs/test_split_freeze_notice.md",
            "manuscript_role": "Prevents post-freeze PubMedQA test tuning claims.",
        },
        {
            "guardrail_id": "G03_prior_knowledge_note",
            "status": "complete",
            "evidence_file": "docs/agent_prior_knowledge.md",
            "manuscript_role": "Defines what the agent is told before proposing experiments.",
        },
        {
            "guardrail_id": "G04_hypothesis_first_cards",
            "status": "complete",
            "evidence_file": "outputs/experiment_cards/",
            "manuscript_role": "Documents hypothesis, expected gains, risks, and allowed claims.",
        },
        {
            "guardrail_id": "G05_repeated_seed_gate",
            "status": "complete",
            "evidence_file": "results_repeated_controls.tsv; outputs/manuscript_tables/table2_repeated_seed_comparison.tsv",
            "manuscript_role": "Prevents single-run winner claims.",
        },
        {
            "guardrail_id": "G06_full_pairwise_control_gate",
            "status": "complete" if files["full_pairwise_audit"].exists() else "missing",
            "evidence_file": "outputs/prediction_level_audit_full/",
            "manuscript_role": "Compares agent against random, manual, and reference controls.",
        },
        {
            "guardrail_id": "G07_context_use_gate",
            "status": "complete" if files["context_use"].exists() else "missing",
            "evidence_file": "outputs/context_use_sanity/",
            "manuscript_role": "Prevents overclaiming abstract-grounded reasoning.",
        },
        {
            "guardrail_id": "G08_calibration_gate",
            "status": "complete" if files["calibration"].exists() else "missing",
            "evidence_file": "outputs/calibration_sanity/",
            "manuscript_role": "Separates macro-F1 gains from reliability claims.",
        },
        {
            "guardrail_id": "G09_manual_error_labeling_gate",
            "status": "complete" if files["manual_error_final"].exists() else "missing",
            "evidence_file": "outputs/innovation_audit/manual_error_analysis/",
            "manuscript_role": "Restricts case examples to illustrative author-adjudicated audit.",
        },
        {
            "guardrail_id": "G10_run_registry",
            "status": "complete" if files["run_registry"].exists() else "missing",
            "evidence_file": "outputs/run_registry.tsv",
            "manuscript_role": "Auditable run provenance.",
        },
        {
            "guardrail_id": "G11_ai_use_disclosure",
            "status": "drafted" if files["ai_use_disclosure"].exists() else "planned",
            "evidence_file": "docs/ai_use_disclosure_draft.md",
            "manuscript_role": "Needed before submission; AI tools are not authors.",
        },
        {
            "guardrail_id": "G12_json_configured_reproduction_entry",
            "status": "complete" if files["deprecated_locked_replicates"].exists() else "missing",
            "evidence_file": "run_config_replicates.py; configs/repeated_seed_controls/*.json; docs/deprecated_locked_replicates_notice.md",
            "manuscript_role": "Prevents legacy wrapper reruns from silently using the neutral no-auxiliary default.",
        },
    ]
    return pd.DataFrame(rows)


def card_text(config_name: str, display: str, group: str, hypothesis: str, expected: str, risks: str, repeated: pd.DataFrame, paired: pd.DataFrame | None = None, calibration: pd.DataFrame | None = None) -> str:
    row = metric_row(repeated, config_name)
    lines = [
        f"# Experiment Card: {display}",
        "",
        f"- Config: `{config_name}`",
        f"- Group: `{group}`",
        "- Stage: repeated validation audit",
        "- Seeds: 42, 43, 44, 45, 46",
        "",
        "## Hypothesis",
        "",
        hypothesis,
        "",
        "## Expected Direction",
        "",
        expected,
        "",
        "## Risk Ledger",
        "",
        risks,
        "",
        "## Repeated-Seed Outcome",
        "",
        "| metric | mean | sd |",
        "| --- | ---: | ---: |",
        f"| lm_val_bpb | {fmt(row['lm_val_bpb_mean'])} | {fmt(row['lm_val_bpb_sd'])} |",
        f"| accuracy | {fmt(row['pubmedqa_acc_mean'])} | {fmt(row['pubmedqa_acc_sd'])} |",
        f"| macro-F1 | {fmt(row['pubmedqa_macro_f1_mean'])} | {fmt(row['pubmedqa_macro_f1_sd'])} |",
        f"| Brier | {fmt(row['pubmedqa_brier_mean'])} | {fmt(row['pubmedqa_brier_sd'])} |",
        "",
    ]

    if config_name == "agent_aux_a20f5b7" and paired is not None and calibration is not None:
        macro = pair_row(paired, "random_primary_best_7147e14", "macro_f1")
        no_f1 = pair_row(paired, "random_primary_best_7147e14", "f1_no")
        brier = pair_row(paired, "random_primary_best_7147e14", "brier")
        macro_best = pair_row(paired, "random_macro_f1_best_8a1209b", "macro_f1")
        agent_cal = cal_row(calibration, "agent_aux_a20f5b7")
        random_cal = cal_row(calibration, "random_primary_best_7147e14")
        lines += [
            "## Volatility and Claim Gate",
            "",
            "| gate | result | evidence |",
            "| --- | --- | --- |",
            (
                "| Class-behavior gate vs BPB-selected random primary | pass | "
                f"macro-F1 diff {fmt(macro['diff_left_minus_right'])} "
                f"[{fmt(macro['ci_low'])}, {fmt(macro['ci_high'])}]; "
                f"F1-no diff {fmt(no_f1['diff_left_minus_right'])} "
                f"[{fmt(no_f1['ci_low'])}, {fmt(no_f1['ci_high'])}] |"
            ),
            (
                "| Global superiority gate | fail | "
                f"macro-F1 diff vs random macro-F1 best {fmt(macro_best['diff_left_minus_right'])} "
                f"[{fmt(macro_best['ci_low'])}, {fmt(macro_best['ci_high'])}] |"
            ),
            (
                "| Calibration gate | fail | "
                f"Brier diff vs random primary {fmt(brier['diff_left_minus_right'])}; "
                f"ECE agent {fmt(agent_cal['ece'])} vs random primary {fmt(random_cal['ece'])} |"
            ),
            "| Allowed claim | allowed | Agent generated a no-class recovery hypothesis with a metric trade-off. |",
            "| Forbidden claim | forbidden | Agent found a generally better biomedical QA model. |",
            "",
        ]

    return "\n".join(lines).rstrip() + "\n"


def write_experiment_cards(repeated: pd.DataFrame, paired: pd.DataFrame, calibration: pd.DataFrame) -> pd.DataFrame:
    CARDDIR.mkdir(parents=True, exist_ok=True)
    cards = [
        {
            "config_name": "agent_aux_a20f5b7",
            "display_name": "Agent auxiliary",
            "group": "agent",
            "hypothesis": "A delayed class-balanced answer-label auxiliary objective may reduce yes-collapse and improve PubMedQA macro-F1 under a fixed 5-minute budget.",
            "expected": "Higher macro-F1 and no-class F1; possible lower accuracy, worse BPB, and worse calibration.",
            "risks": "The intervention may correct label priors rather than improve biomedical evidence reasoning; maybe-class behavior may remain unresolved.",
            "filename": "agent_aux_a20f5b7.md",
        },
        {
            "config_name": "random_primary_best_7147e14",
            "display_name": "Random primary BPB-selected control",
            "group": "random",
            "hypothesis": "The BPB-selected five-layer random configuration should provide the primary proxy-metric control under the fixed training budget.",
            "expected": "Lower lm_val_bpb and stable accuracy near majority baseline.",
            "risks": "May preserve yes-collapse and fail minority-class macro-F1 despite good proxy loss and Brier.",
            "filename": "random_primary_best_7147e14.md",
        },
        {
            "config_name": "random_macro_f1_best_8a1209b",
            "display_name": "Random macro-F1 best control",
            "group": "random",
            "hypothesis": "A random configuration selected by single-run macro-F1 should test whether agent gains exceed a strong downstream random control.",
            "expected": "Higher macro-F1 than BPB-selected random primary, but potentially worse BPB and calibration.",
            "risks": "Selection on a single validation run may overstate downstream improvement and requires repeated seeds.",
            "filename": "random_macro_f1_best_8a1209b.md",
        },
        {
            "config_name": "manual_baseline_f1664dd",
            "display_name": "Manual baseline",
            "group": "manual",
            "hypothesis": "The locked manual baseline anchors the audit and estimates seed variance without agent or random modifications.",
            "expected": "Moderate macro-F1 and stable crash-free execution.",
            "risks": "If omitted, agent/random comparisons are not interpretable.",
            "filename": "manual_baseline_f1664dd.md",
        },
    ]
    index_rows = []
    for card in cards:
        text = card_text(
            card["config_name"],
            card["display_name"],
            card["group"],
            card["hypothesis"],
            card["expected"],
            card["risks"],
            repeated,
            paired=paired,
            calibration=calibration,
        )
        path = CARDDIR / card["filename"]
        path.write_text(text, encoding="utf-8")
        index_rows.append({
            "config_name": card["config_name"],
            "display_name": card["display_name"],
            "group": card["group"],
            "card_path": str(path.relative_to(ROOT)),
        })
    return pd.DataFrame(index_rows)


def main() -> None:
    OUTDIR.mkdir(parents=True, exist_ok=True)
    TABLEDIR.mkdir(parents=True, exist_ok=True)

    repeated = read_tsv(TABLEDIR / "table2_repeated_seed_comparison.tsv")
    paired = read_tsv(TABLEDIR / "table7_full_pairwise_validation_audit.tsv")
    calibration = read_tsv(TABLEDIR / "table14_calibration_sanity.tsv")

    claims = build_claim_safety(repeated, paired, calibration)
    guardrails = build_guardrails()
    card_index = write_experiment_cards(repeated, paired, calibration)

    claims.to_csv(OUTDIR / "claim_safety_matrix.tsv", sep="\t", index=False)
    guardrails.to_csv(OUTDIR / "protocol_guardrail_checklist.tsv", sep="\t", index=False)
    card_index.to_csv(OUTDIR / "experiment_card_index.tsv", sep="\t", index=False)
    claims.to_csv(TABLEDIR / "table15_claim_safety_matrix.tsv", sep="\t", index=False)
    guardrails.to_csv(TABLEDIR / "table16_protocol_guardrail_checklist.tsv", sep="\t", index=False)

    readme = """# Hypothesis-First Audit Package

This package converts the PubMedQA autoresearch project into a claim-safe
hypothesis-first audit workflow.

Files:

- `claim_safety_matrix.tsv`: allowed, conditional, and forbidden manuscript claims.
- `protocol_guardrail_checklist.tsv`: data, evaluation, seed, context,
  calibration, reproduction-entry, and disclosure guardrails.
- `experiment_card_index.tsv`: key configuration cards in `outputs/experiment_cards/`.

The central interpretation is that agent auxiliary is an auditable
class-behavior intervention, not proof of general superiority over random or
manual search. The hypothesis-first protocol retrospectively grades the current
evidence and should govern future runs prospectively.
"""
    (OUTDIR / "README.md").write_text(readme, encoding="utf-8")
    print(f"wrote hypothesis audit package to {OUTDIR}")


if __name__ == "__main__":
    main()
