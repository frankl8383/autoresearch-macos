"""
Build a manual biomedical error-analysis table from PubMedQA validation audits.

The script uses existing repeated-seed predictions only. It does not use the
PubMedQA test split. Heuristic labels are intended for triage and must be
manually reviewed before being used as final manuscript annotations.

Usage:
    uv run python analysis/build_manual_error_analysis_table.py \
      --deltas outputs/innovation_audit/example_instability/agent_vs_random_example_deltas.tsv \
      --instability outputs/innovation_audit/example_instability/example_instability_by_config.tsv \
      --processed ~/.cache/autoresearch_biomed/processed/val.jsonl \
      --outdir outputs/innovation_audit/manual_error_analysis \
      --top-n 24
"""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

import pandas as pd


KEYWORDS = {
    "negative_or_no_effect": [
        r"\bno significant\b",
        r"\bnot significant\b",
        r"\bnot associated\b",
        r"\bno association\b",
        r"\bdid not\b",
        r"\bdoes not\b",
        r"\bnot a good\b",
        r"\bnot useful\b",
        r"\bno evidence\b",
        r"\bnot at risk\b",
        r"\blower than\b",
    ],
    "positive_effect_or_association": [
        r"\bsignificantly\b",
        r"\bassociated with\b",
        r"\bincreased risk\b",
        r"\breduced\b",
        r"\bimproved\b",
        r"\bbenefit\b",
        r"\buseful\b",
        r"\bcapable\b",
        r"\bimportant\b",
    ],
    "uncertain_or_qualified_conclusion": [
        r"\bmay\b",
        r"\bmight\b",
        r"\bsuggest",
        r"\bpotential\b",
        r"\bhowever\b",
        r"\balthough\b",
        r"\bpartial",
        r"\blimited\b",
        r"\bnot universal\b",
    ],
    "statistical_reasoning": [
        r"\bp[ -]?value\b",
        r"\bp\s*[<=>]",
        r"\bconfidence interval\b",
        r"\bci\b",
        r"\bodds ratio\b",
        r"\bhazard ratio\b",
        r"\bmultivariate\b",
        r"\bregression\b",
        r"\bsignificant\b",
    ],
    "intervention_or_comparative_effect": [
        r"\brandomi[sz]ed\b",
        r"\btrial\b",
        r"\btreatment\b",
        r"\btherapy\b",
        r"\bintervention\b",
        r"\bcompared\b",
        r"\bversus\b",
        r"\bvs\.\b",
        r"\bcontrol\b",
    ],
    "diagnostic_or_biomarker": [
        r"\bdiagnos",
        r"\bbiomarker\b",
        r"\bmarker\b",
        r"\bsensitivity\b",
        r"\bspecificity\b",
        r"\btracer\b",
        r"\bfdg\b",
        r"\bca[0-9-]+\b",
    ],
    "observational_risk_or_association": [
        r"\brisk\b",
        r"\bassociation\b",
        r"\bcohort\b",
        r"\bcase-control\b",
        r"\bprevalence\b",
        r"\bcorrelat",
        r"\bfactors?\b",
    ],
    "procedure_or_surgery": [
        r"\bsurgery\b",
        r"\bsurgical\b",
        r"\bresection\b",
        r"\btransurethral\b",
        r"\blaparoscop",
        r"\benucleation\b",
        r"\bvalve replacement\b",
        r"\bdissection\b",
    ],
    "temporal_trend_or_health_services": [
        r"\btrend\b",
        r"\bover the last decade\b",
        r"\bfrom 2001 to 2009\b",
        r"\bhealth care services\b",
        r"\butili[sz]ation\b",
    ],
}


EFFECT_ORDER = [
    "agent_corrected_random_yes_collapse",
    "agent_overcorrected_random_correct",
    "agent_increased_instability",
    "agent_changed_mode_mixed_effect",
    "agent_and_random_both_correct",
    "agent_and_random_both_wrong",
    "agent_no_major_change",
]


def keyword_hits(text: str) -> list[str]:
    text = text.lower()
    hits = []
    for category, patterns in KEYWORDS.items():
        if any(re.search(pattern, text) for pattern in patterns):
            hits.append(category)
    return hits


def read_jsonl(path: Path) -> list[dict[str, object]]:
    with path.open("r", encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def load_pubmedqa_metadata(path: Path) -> pd.DataFrame:
    rows = []
    for row in read_jsonl(path):
        context = str(row.get("context", "")).replace("\n", " ")
        long_answer = str(row.get("long_answer", "")).replace("\n", " ")
        rows.append({
            "pmid": str(row["pmid"]),
            "question": row.get("question", ""),
            "context_snippet": context[:420],
            "long_answer_snippet": long_answer[:280],
            "year": row.get("year", ""),
        })
    return pd.DataFrame(rows)


def primary_category(row: pd.Series) -> str:
    text = " ".join([
        str(row.get("question", "")),
        str(row.get("context_snippet", "")),
        str(row.get("long_answer_snippet", "")),
    ])
    hits = keyword_hits(text)
    if not hits:
        return "general_evidence_interpretation"
    if row["truth"] == "no" and "negative_or_no_effect" in hits:
        return "negative_or_no_effect"
    if row["truth"] == "yes" and "positive_effect_or_association" in hits:
        return "positive_effect_or_association"
    if row["truth"] == "maybe" and "uncertain_or_qualified_conclusion" in hits:
        return "uncertain_or_qualified_conclusion"
    return hits[0]


def effect_type(row: pd.Series) -> str:
    random_mode = row["random_primary_best_7147e14_mode_prediction"]
    agent_mode = row["agent_aux_a20f5b7_mode_prediction"]
    truth = row["truth"]
    delta_correct = float(row["delta_correct_rate_agent_minus_random"])
    delta_flip = float(row["delta_flip_rate_agent_minus_random"])
    random_correct = float(row["random_primary_best_7147e14_correct_rate"])
    agent_correct = float(row["agent_aux_a20f5b7_correct_rate"])

    if random_mode == "yes" and truth != "yes" and delta_correct >= 0.6:
        return "agent_corrected_random_yes_collapse"
    if random_correct >= 0.8 and agent_correct <= 0.2 and agent_mode != truth:
        return "agent_overcorrected_random_correct"
    if delta_flip >= 0.4:
        return "agent_increased_instability"
    if bool(row["mode_prediction_changed"]):
        return "agent_changed_mode_mixed_effect"
    if agent_correct >= 0.8 and random_correct >= 0.8:
        return "agent_and_random_both_correct"
    if agent_correct <= 0.2 and random_correct <= 0.2:
        return "agent_and_random_both_wrong"
    return "agent_no_major_change"


def selection_reason(row: pd.Series) -> str:
    effect = row["agent_effect_type"]
    if effect == "agent_corrected_random_yes_collapse":
        return "Agent auxiliary corrected a random-primary yes prediction on a non-yes example."
    if effect == "agent_overcorrected_random_correct":
        return "Agent auxiliary changed a random-primary correct answer into a stable error."
    if effect == "agent_increased_instability":
        return "Agent auxiliary introduced substantial seed-to-seed prediction instability."
    if row["truth"] == "maybe":
        return "Maybe-class example; important for minority-class error analysis."
    return "Mode prediction changed or truth probability shifted strongly between configurations."


def add_annotations(deltas: pd.DataFrame, instability: pd.DataFrame, metadata: pd.DataFrame) -> pd.DataFrame:
    out = deltas.copy()
    missing_meta_cols = [col for col in ["question", "context_snippet", "long_answer_snippet", "year"] if col not in out.columns]
    if missing_meta_cols:
        out = out.merge(metadata, on="pmid", how="left")
    out["pubmed_url"] = out["pmid"].map(lambda pmid: f"https://pubmed.ncbi.nlm.nih.gov/{pmid}/")
    out["heuristic_categories"] = out.apply(
        lambda row: ",".join(keyword_hits(" ".join([
            str(row.get("question", "")),
            str(row.get("context_snippet", "")),
            str(row.get("long_answer_snippet", "")),
        ]))) or "general_evidence_interpretation",
        axis=1,
    )
    out["primary_heuristic_category"] = out.apply(primary_category, axis=1)
    out["agent_effect_type"] = out.apply(effect_type, axis=1)
    out["selection_reason"] = out.apply(selection_reason, axis=1)
    out["abs_delta_correct"] = out["delta_correct_rate_agent_minus_random"].abs()
    out["abs_delta_truth_prob"] = out["delta_truth_prob_agent_minus_random"].abs()

    instability_summary = instability.groupby("pmid").agg(
        max_flip_rate_any_config=("flip_rate", "max"),
        max_entropy_any_config=("prediction_entropy", "max"),
        most_unstable_config=("config_name", lambda x: x.iloc[0]),
    ).reset_index()
    out = out.merge(instability_summary, on="pmid", how="left")
    return out


def choose_template_rows(candidates: pd.DataFrame, top_n: int) -> pd.DataFrame:
    selected_parts = []
    quotas = [
        ("agent_corrected_random_yes_collapse", max(4, top_n // 4)),
        ("agent_overcorrected_random_correct", max(4, top_n // 4)),
        ("agent_increased_instability", max(4, top_n // 6)),
    ]
    used = set()
    for effect, quota in quotas:
        part = candidates[candidates["agent_effect_type"] == effect].sort_values(
            ["abs_delta_correct", "abs_delta_truth_prob", "max_flip_rate_any_config"],
            ascending=[False, False, False],
        ).head(quota)
        selected_parts.append(part)
        used.update(part["pmid"].astype(str))

    maybe_part = candidates[
        (candidates["truth"] == "maybe") & ~candidates["pmid"].astype(str).isin(used)
    ].sort_values(["max_flip_rate_any_config", "abs_delta_truth_prob"], ascending=False).head(4)
    selected_parts.append(maybe_part)
    used.update(maybe_part["pmid"].astype(str))

    remaining = candidates[~candidates["pmid"].astype(str).isin(used)].sort_values(
        ["abs_delta_correct", "abs_delta_truth_prob", "max_flip_rate_any_config"],
        ascending=[False, False, False],
    )
    template = pd.concat(selected_parts + [remaining], ignore_index=True).drop_duplicates("pmid").head(top_n)
    template = template.copy()
    template["manual_error_category"] = ""
    template["manual_error_note"] = ""
    template["include_in_manuscript"] = ""
    return template


def summarize(candidates: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    effect_summary = candidates.groupby(["agent_effect_type", "truth"]).agg(
        n=("pmid", "count"),
        mean_delta_correct=("delta_correct_rate_agent_minus_random", "mean"),
        mean_delta_truth_prob=("delta_truth_prob_agent_minus_random", "mean"),
        mean_agent_flip_rate=("agent_aux_a20f5b7_flip_rate", "mean"),
        mean_random_flip_rate=("random_primary_best_7147e14_flip_rate", "mean"),
    ).reset_index()
    effect_summary["effect_order"] = effect_summary["agent_effect_type"].map(
        {name: i for i, name in enumerate(EFFECT_ORDER)}
    ).fillna(999)
    effect_summary = effect_summary.sort_values(["effect_order", "truth"]).drop(columns=["effect_order"])

    category_summary = candidates.groupby(["primary_heuristic_category", "truth"]).agg(
        n=("pmid", "count"),
        mean_abs_delta_correct=("abs_delta_correct", "mean"),
        mean_max_flip_rate=("max_flip_rate_any_config", "mean"),
    ).reset_index().sort_values(["n", "primary_heuristic_category"], ascending=[False, True])
    return effect_summary, category_summary


def write_manifest(outdir: Path) -> None:
    lines = [
        "# Manual PubMedQA Error Analysis Package",
        "",
        "Generated by `analysis/build_manual_error_analysis_table.py`.",
        "",
        "## Purpose",
        "",
        "This package converts repeated-seed prediction audits into a candidate table",
        "for manual biomedical error analysis. Heuristic categories are triage labels,",
        "not final annotations.",
        "",
        "## Files",
        "",
        "- `error_analysis_candidates.tsv`: all PubMedQA validation examples with heuristic labels.",
        "- `manual_error_analysis_template.tsv`: prioritized examples for manual review.",
        "- `agent_effect_summary.tsv`: summary by model-behavior effect type.",
        "- `heuristic_category_summary.tsv`: summary by preliminary biomedical error category.",
        "",
        "## Recommended Manual Categories",
        "",
        "- `negation_or_no_effect`",
        "- `statistical_significance`",
        "- `observational_association`",
        "- `intervention_or_comparative_effect`",
        "- `diagnostic_or_biomarker`",
        "- `procedure_or_surgery`",
        "- `uncertain_or_qualified_conclusion`",
        "- `agent_overcorrection`",
        "- `seed_instability`",
    ]
    (outdir / "README.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description="Build manual error-analysis table")
    parser.add_argument("--deltas", default="outputs/innovation_audit/example_instability/agent_vs_random_example_deltas.tsv")
    parser.add_argument("--instability", default="outputs/innovation_audit/example_instability/example_instability_by_config.tsv")
    parser.add_argument(
        "--processed",
        default=str(Path.home() / ".cache" / "autoresearch_biomed" / "processed" / "val.jsonl"),
    )
    parser.add_argument("--outdir", default="outputs/innovation_audit/manual_error_analysis")
    parser.add_argument("--top-n", type=int, default=24)
    args = parser.parse_args()

    outdir = Path(args.outdir)
    outdir.mkdir(parents=True, exist_ok=True)
    deltas = pd.read_csv(args.deltas, sep="\t", dtype={"pmid": str})
    instability = pd.read_csv(args.instability, sep="\t", dtype={"pmid": str})
    metadata = load_pubmedqa_metadata(Path(args.processed))
    candidates = add_annotations(deltas, instability, metadata)
    template = choose_template_rows(candidates, args.top_n)
    effect_summary, category_summary = summarize(candidates)

    candidates.to_csv(outdir / "error_analysis_candidates.tsv", sep="\t", index=False)
    template.to_csv(outdir / "manual_error_analysis_template.tsv", sep="\t", index=False)
    effect_summary.to_csv(outdir / "agent_effect_summary.tsv", sep="\t", index=False)
    category_summary.to_csv(outdir / "heuristic_category_summary.tsv", sep="\t", index=False)
    write_manifest(outdir)

    print(f"wrote manual error-analysis package to {outdir}")


if __name__ == "__main__":
    main()
