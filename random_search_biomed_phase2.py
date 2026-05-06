"""
Centered random-search runner for the PubMedQA autoresearch control group.

This second-stage runner searches locally around the best 5-layer pilot model.
It is intentionally boring and auditable: each configuration is committed
before training, run for the locked 5-minute budget, logged to
results_biomed.tsv, and then either kept or reverted by the primary metric.

Usage:
    uv run random_search_biomed_phase2.py --count 20
    uv run random_search_biomed_phase2.py --start 21 --count 5
"""

from __future__ import annotations

import argparse
import json
import math
import random
import re
import subprocess
import sys
from collections import OrderedDict
from pathlib import Path


RANDOM_SEED = 20260503 + 2
ROOT = Path(__file__).resolve().parent
TRAIN_FILE = ROOT / "train_biomed.py"
RESULTS_FILE = ROOT / "results_biomed.tsv"

HEADER = (
    "commit\tval_bpb\tpubmedqa_acc\tpubmedqa_macro_f1\tpubmedqa_brier\t"
    "memory_gb\tparams_M\ttokens_M\tstatus\tdescription\n"
)

SEARCH_SPACE = OrderedDict(
    [
        ("ASPECT_RATIO", ["64", "80"]),
        ("WARMUP_RATIO", ["0.08", "0.10", "0.12", "0.15"]),
        ("WARMDOWN_RATIO", ["0.45", "0.50", "0.55", "0.60"]),
        ("FINAL_LR_FRAC", ["0.0", "0.02", "0.05"]),
        ("EMBEDDING_LR", ["0.65", "0.75", "0.85"]),
        ("UNEMBEDDING_LR", ["0.002", "0.003", "0.004"]),
        ("MATRIX_LR", ["0.045", "0.05", "0.055"]),
        ("WEIGHT_DECAY", ["0.05", "0.1", "0.15"]),
        ("TOTAL_BATCH_SIZE", ["2**16"]),
        ("DEPTH", ["5", "6"]),
    ]
)

METRIC_PATTERNS = {
    "val_bpb": re.compile(r"^val_bpb:\s+([0-9.]+)", re.MULTILINE),
    "pubmedqa_acc": re.compile(r"^pubmedqa_acc:\s+([0-9.]+)", re.MULTILINE),
    "pubmedqa_macro_f1": re.compile(r"^pubmedqa_macro_f1:\s+([0-9.]+)", re.MULTILINE),
    "pubmedqa_brier": re.compile(r"^pubmedqa_brier:\s+([0-9.]+)", re.MULTILINE),
    "peak_vram_mb": re.compile(r"^peak_vram_mb:\s+([0-9.]+)", re.MULTILINE),
    "num_params_M": re.compile(r"^num_params_M:\s+([0-9.]+)", re.MULTILINE),
    "total_tokens_M": re.compile(r"^total_tokens_M:\s+([0-9.]+)", re.MULTILINE),
}


def run(cmd: list[str], *, capture: bool = True, check: bool = True) -> subprocess.CompletedProcess:
    return subprocess.run(
        cmd,
        cwd=ROOT,
        text=True,
        capture_output=capture,
        check=check,
    )


def require_clean_tree() -> None:
    status = run(["git", "status", "--short"], capture=True).stdout.strip()
    if status:
        raise SystemExit(f"Working tree is not clean:\n{status}")


def git_short_head() -> str:
    return run(["git", "rev-parse", "--short", "HEAD"], capture=True).stdout.strip()


def sample_unique_configs(start: int, count: int) -> list[OrderedDict[str, str]]:
    rng = random.Random(RANDOM_SEED)
    configs: list[OrderedDict[str, str]] = []
    seen: set[tuple[tuple[str, str], ...]] = set()
    target = start + count - 1
    while len(configs) < target:
        config = OrderedDict((name, rng.choice(values)) for name, values in SEARCH_SPACE.items())
        key = tuple(config.items())
        if key not in seen:
            configs.append(config)
            seen.add(key)
    return configs[start - 1 : target]


def describe_config(config: OrderedDict[str, str], index: int) -> str:
    settings = ", ".join(f"{key}={value}" for key, value in config.items())
    return f"random phase2 #{index:03d}: {settings}"


def patch_constants(text: str, config: OrderedDict[str, str]) -> str:
    for name, value in config.items():
        pattern = re.compile(rf"^({name}\s*=\s*)([^#\n]+)(.*)$", re.MULTILINE)
        replacement = rf"\g<1>{value:<8}\g<3>"
        text, count = pattern.subn(replacement, text, count=1)
        if count != 1:
            raise RuntimeError(f"Could not patch exactly one assignment for {name}")
    return text


def apply_config(config: OrderedDict[str, str]) -> None:
    text = TRAIN_FILE.read_text(encoding="utf-8")
    TRAIN_FILE.write_text(patch_constants(text, config), encoding="utf-8")


def parse_results_file() -> tuple[float, float]:
    if not RESULTS_FILE.exists():
        RESULTS_FILE.write_text(HEADER, encoding="utf-8")
        return math.inf, -math.inf

    best_bpb = math.inf
    best_macro_f1 = -math.inf
    for line in RESULTS_FILE.read_text(encoding="utf-8").splitlines()[1:]:
        parts = line.split("\t")
        if len(parts) < 10 or parts[8] != "keep":
            continue
        try:
            val_bpb = float(parts[1])
            macro_f1 = float(parts[3])
        except ValueError:
            continue
        best_bpb = min(best_bpb, val_bpb)
        best_macro_f1 = max(best_macro_f1, macro_f1)
    return best_bpb, best_macro_f1


def parse_log(log_path: Path) -> dict[str, float]:
    text = log_path.read_text(encoding="utf-8", errors="replace")
    metrics: dict[str, float] = {}
    for key, pattern in METRIC_PATTERNS.items():
        match = pattern.search(text)
        if match:
            metrics[key] = float(match.group(1))
    return metrics


def append_result_row(commit: str, metrics: dict[str, float], status: str, description: str) -> None:
    if not RESULTS_FILE.exists():
        RESULTS_FILE.write_text(HEADER, encoding="utf-8")
    memory_gb = metrics.get("peak_vram_mb", 0.0) / 1024
    row = [
        commit,
        f"{metrics.get('val_bpb', math.nan):.6f}",
        f"{metrics.get('pubmedqa_acc', math.nan):.6f}",
        f"{metrics.get('pubmedqa_macro_f1', math.nan):.6f}",
        f"{metrics.get('pubmedqa_brier', math.nan):.6f}",
        f"{memory_gb:.1f}",
        f"{metrics.get('num_params_M', math.nan):.1f}",
        f"{metrics.get('total_tokens_M', math.nan):.1f}",
        status,
        description,
    ]
    with RESULTS_FILE.open("a", encoding="utf-8") as f:
        f.write("\t".join(row) + "\n")


def commit_all(message: str) -> str:
    run(["git", "add", "train_biomed.py", "results_biomed.tsv"], capture=True)
    diff = run(["git", "diff", "--cached", "--quiet"], capture=True, check=False)
    if diff.returncode == 0:
        return git_short_head()
    run(["git", "commit", "-m", message], capture=True)
    return git_short_head()


def train_once(log_path: Path) -> int:
    with log_path.open("w", encoding="utf-8") as log:
        proc = subprocess.run(
            ["uv", "run", "train_biomed.py"],
            cwd=ROOT,
            stdout=log,
            stderr=subprocess.STDOUT,
            text=True,
        )
    return proc.returncode


def main() -> None:
    parser = argparse.ArgumentParser(description="Run centered phase-2 random search")
    parser.add_argument("--start", type=int, default=1, help="1-based unique config index")
    parser.add_argument("--count", type=int, default=20, help="number of configs to run")
    parser.add_argument("--dry-run", action="store_true", help="print configs without editing or training")
    args = parser.parse_args()

    if args.start < 1 or args.count < 1:
        raise SystemExit("--start and --count must be positive")

    configs = sample_unique_configs(args.start, args.count)
    if args.dry_run:
        for offset, config in enumerate(configs, start=args.start):
            print(describe_config(config, offset))
        return

    require_clean_tree()
    best_bpb, best_macro_f1 = parse_results_file()
    print(f"phase2_start_head={git_short_head()}")
    print(f"phase2_best_before val_bpb={best_bpb:.6f} macro_f1={best_macro_f1:.6f}")
    print(f"phase2_count={len(configs)}")
    sys.stdout.flush()

    for offset, config in enumerate(configs, start=args.start):
        description = describe_config(config, offset)
        print(f"\n[phase2 {offset:03d}] applying {json.dumps(config)}")
        apply_config(config)
        run(["git", "add", "train_biomed.py"], capture=True)
        run(["git", "commit", "-m", f"Random phase2 config {offset:03d}"], capture=True)
        config_commit = git_short_head()
        print(f"[phase2 {offset:03d}] committed {config_commit}; training...")
        sys.stdout.flush()

        log_path = ROOT / f"run_biomed_phase2_{offset:03d}.log"
        returncode = train_once(log_path)
        metrics = parse_log(log_path)

        if returncode != 0 or "val_bpb" not in metrics:
            status = "crash"
        elif metrics["val_bpb"] < best_bpb:
            status = "keep"
            best_bpb = metrics["val_bpb"]
            best_macro_f1 = max(best_macro_f1, metrics.get("pubmedqa_macro_f1", -math.inf))
        else:
            status = "discard"

        append_result_row(config_commit, metrics, status, description)
        commit_all(f"Record {status} random phase2 {offset:03d}")

        metric_line = (
            f"val_bpb={metrics.get('val_bpb', math.nan):.6f} "
            f"acc={metrics.get('pubmedqa_acc', math.nan):.6f} "
            f"macro_f1={metrics.get('pubmedqa_macro_f1', math.nan):.6f} "
            f"brier={metrics.get('pubmedqa_brier', math.nan):.6f}"
        )
        print(f"[phase2 {offset:03d}] {status} {metric_line} log={log_path.name}")
        sys.stdout.flush()

        if status != "keep":
            run(["git", "revert", "--no-edit", config_commit], capture=True)
            print(f"[phase2 {offset:03d}] reverted {config_commit}; head={git_short_head()}")
            sys.stdout.flush()

    print(f"\nphase2_done head={git_short_head()} best_val_bpb={best_bpb:.6f}")


if __name__ == "__main__":
    main()
