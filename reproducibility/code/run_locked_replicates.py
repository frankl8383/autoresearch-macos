"""
Deprecated legacy wrapper for early locked PubMedQA seed replications.

This script is kept only to preserve historical provenance. It should not be
used for new evidence, because the current neutral training default disables
the agent auxiliary objective unless a JSON configuration explicitly enables it.

Use `run_config_replicates.py` with a pre-specified configuration JSON instead:

    uv run python run_config_replicates.py \
      --phase repeated_val \
      --split val \
      --seeds 42,43,44,45,46 \
      --configs configs/repeated_seed_controls/agent_aux_a20f5b7.json

For post-freeze PubMedQA test audit-only exports:

    uv run python run_config_replicates.py \
      --phase audit_only_test \
      --split test \
      --seeds 42,43,44 \
      --configs configs/repeated_seed_controls/agent_aux_a20f5b7.json \
      --confirm-test-audit-only
"""

from __future__ import annotations

import argparse
import math
import os
import re
import subprocess
from pathlib import Path


ROOT = Path(__file__).resolve().parent
RESULTS_FILE = ROOT / "results_locked_replicates.tsv"
AUDIT_ONLY_RESULTS_FILE = ROOT / "outputs" / "audit_only" / "results_locked_replicates_test_audit.tsv"
HEADER = (
    "phase\tsplit\tseed\tcommit\tlm_val_bpb\tpubmedqa_acc\tpubmedqa_macro_f1\t"
    "pubmedqa_brier\tmemory_gb\tparams_M\ttokens_M\tstatus\tlog\tdescription\n"
)
SEEDS = [42, 43, 44]
DEPRECATION_MESSAGE = """
run_locked_replicates.py is deprecated and will not run by default.

Reason:
  It was an early wrapper for the frozen agent #002 audit, but current
  train_biomed.py defaults AUTORESEARCH_QA_AUX_WEIGHT to 0.0. Re-running this
  legacy wrapper without an explicit JSON config can silently produce a neutral
  no-auxiliary protocol rather than the agent_aux_a20f5b7 protocol.

Use the JSON-configured runner instead:

  uv run python run_config_replicates.py \\
    --phase repeated_val \\
    --split val \\
    --seeds 42,43,44,45,46 \\
    --configs configs/repeated_seed_controls/agent_aux_a20f5b7.json

For frozen PubMedQA test exports, add:

  --phase audit_only_test --split test --confirm-test-audit-only

If you need to inspect historical behavior only, re-run with
--allow-deprecated-legacy-run and do not use the output as current manuscript
evidence.
""".strip()

METRIC_PATTERNS = {
    "val_bpb": re.compile(r"^val_bpb:\s+([0-9.]+)", re.MULTILINE),
    "pubmedqa_acc": re.compile(r"^pubmedqa_acc:\s+([0-9.]+)", re.MULTILINE),
    "pubmedqa_macro_f1": re.compile(r"^pubmedqa_macro_f1:\s+([0-9.]+)", re.MULTILINE),
    "pubmedqa_brier": re.compile(r"^pubmedqa_brier:\s+([0-9.]+)", re.MULTILINE),
    "peak_vram_mb": re.compile(r"^peak_vram_mb:\s+([0-9.]+)", re.MULTILINE),
    "num_params_M": re.compile(r"^num_params_M:\s+([0-9.]+)", re.MULTILINE),
    "total_tokens_M": re.compile(r"^total_tokens_M:\s+([0-9.]+)", re.MULTILINE),
}


def run(cmd: list[str], *, check: bool = True) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, cwd=ROOT, text=True, capture_output=True, check=check)


def short_head() -> str:
    return run(["git", "rev-parse", "--short", "HEAD"]).stdout.strip()


def require_clean_tree() -> None:
    status = run(["git", "status", "--short"]).stdout.strip()
    if status:
        raise SystemExit(f"Working tree is not clean:\n{status}")


def ensure_results_file(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if not path.exists():
        path.write_text(HEADER, encoding="utf-8")


def require_test_audit_confirmation(split: str, confirmed: bool) -> None:
    if split == "test" and not confirmed:
        raise SystemExit(
            "PubMedQA test split is frozen and may only be used for post-freeze "
            "audit-only runs. Re-run with --confirm-test-audit-only if this is "
            "intentional; test outputs will be written under outputs/audit_only/."
        )


def parse_log(path: Path) -> dict[str, float]:
    text = path.read_text(encoding="utf-8", errors="replace")
    metrics: dict[str, float] = {}
    for key, pattern in METRIC_PATTERNS.items():
        match = pattern.search(text)
        if match:
            metrics[key] = float(match.group(1))
    return metrics


def append_row(results_file: Path, phase: str, split: str, seed: int, commit: str, metrics: dict[str, float],
               status: str, log_path: Path, description: str) -> None:
    ensure_results_file(results_file)
    memory_gb = metrics.get("peak_vram_mb", 0.0) / 1024
    row = [
        phase,
        split,
        str(seed),
        commit,
        f"{metrics.get('val_bpb', math.nan):.6f}",
        f"{metrics.get('pubmedqa_acc', math.nan):.6f}",
        f"{metrics.get('pubmedqa_macro_f1', math.nan):.6f}",
        f"{metrics.get('pubmedqa_brier', math.nan):.6f}",
        f"{memory_gb:.1f}",
        f"{metrics.get('num_params_M', math.nan):.1f}",
        f"{metrics.get('total_tokens_M', math.nan):.1f}",
        status,
        str(log_path.relative_to(ROOT)),
        description,
    ]
    with results_file.open("a", encoding="utf-8") as f:
        f.write("\t".join(row) + "\n")


def train_once(phase: str, split: str, seed: int, commit: str) -> tuple[str, Path, dict[str, float]]:
    if split == "test":
        base_dir = ROOT / "outputs" / "audit_only"
        log_path = base_dir / "logs" / f"run_biomed_{phase}_{split}_seed{seed}.log"
        pred_path = base_dir / "predictions" / f"pubmedqa_{phase}_{split}_seed{seed}.tsv"
    else:
        log_path = ROOT / f"run_biomed_{phase}_{split}_seed{seed}.log"
        pred_path = ROOT / "outputs" / "predictions" / f"pubmedqa_{phase}_{split}_seed{seed}.tsv"
    log_path.parent.mkdir(parents=True, exist_ok=True)
    pred_path.parent.mkdir(parents=True, exist_ok=True)
    env = os.environ.copy()
    env["AUTORESEARCH_RUN_SEED"] = str(seed)
    env["PUBMEDQA_EVAL_SPLIT"] = split
    env["PUBMEDQA_PRED_OUT"] = str(pred_path)
    with log_path.open("w", encoding="utf-8") as log:
        proc = subprocess.run(
            ["uv", "run", "train_biomed.py"],
            cwd=ROOT,
            env=env,
            stdout=log,
            stderr=subprocess.STDOUT,
            text=True,
        )
    metrics = parse_log(log_path)
    status = "ok" if proc.returncode == 0 and "val_bpb" in metrics else "crash"
    return status, log_path, metrics


def main() -> None:
    parser = argparse.ArgumentParser(description="Run locked PubMedQA seed replicates")
    parser.add_argument("--phase", required=True, help="label for the replicate phase")
    parser.add_argument("--split", choices=["val", "test"], required=True)
    parser.add_argument("--seeds", default=",".join(map(str, SEEDS)), help="comma-separated seed list")
    parser.add_argument(
        "--confirm-test-audit-only",
        action="store_true",
        help="Required for frozen PubMedQA test split audit-only runs.",
    )
    parser.add_argument(
        "--allow-deprecated-legacy-run",
        action="store_true",
        help="Historical provenance only; use run_config_replicates.py for manuscript evidence.",
    )
    args = parser.parse_args()

    if not args.allow_deprecated_legacy_run:
        raise SystemExit(DEPRECATION_MESSAGE)

    require_test_audit_confirmation(args.split, args.confirm_test_audit_only)
    require_clean_tree()
    results_file = AUDIT_ONLY_RESULTS_FILE if args.split == "test" else RESULTS_FILE
    ensure_results_file(results_file)
    commit = short_head()
    seeds = [int(seed) for seed in args.seeds.split(",") if seed.strip()]
    description = "frozen agent #002 protocol with delayed weak class-balanced answer-label auxiliary loss"

    print(f"replicate_commit={commit}")
    print(f"phase={args.phase} split={args.split} seeds={seeds}")
    print(f"results_file={results_file.relative_to(ROOT)}")

    for seed in seeds:
        print(f"[{args.phase} {args.split} seed={seed}] training...")
        status, log_path, metrics = train_once(args.phase, args.split, seed, commit)
        append_row(results_file, args.phase, args.split, seed, commit, metrics, status, log_path, description)
        print(
            f"[{args.phase} {args.split} seed={seed}] {status} "
            f"val_bpb={metrics.get('val_bpb', math.nan):.6f} "
            f"acc={metrics.get('pubmedqa_acc', math.nan):.6f} "
            f"macro_f1={metrics.get('pubmedqa_macro_f1', math.nan):.6f} "
            f"brier={metrics.get('pubmedqa_brier', math.nan):.6f} "
            f"log={log_path.name}",
            flush=True,
        )


if __name__ == "__main__":
    main()
