"""
Deterministic random-search helper for the PubMedQA autoresearch control group.

This script only edits pre-registered constants in train_biomed.py. It does not
run training by itself; it prepares a configuration, prints a concise
description, and leaves the run/commit/logging loop explicit and auditable.

Usage:
    uv run random_search_biomed.py --index 1 --apply
    uv run random_search_biomed.py --index 1 --show
"""

import argparse
import json
import os
import random
import re
from collections import OrderedDict


RANDOM_SEED = 20260503
TRAIN_FILE = "train_biomed.py"

SEARCH_SPACE = OrderedDict([
    ("WARMUP_RATIO", ["0.05", "0.10", "0.15", "0.20"]),
    ("WARMDOWN_RATIO", ["0.35", "0.50", "0.65"]),
    ("FINAL_LR_FRAC", ["0.0", "0.02", "0.05", "0.10"]),
    ("EMBEDDING_LR", ["0.45", "0.60", "0.75"]),
    ("UNEMBEDDING_LR", ["0.003", "0.004", "0.006"]),
    ("MATRIX_LR", ["0.03", "0.04", "0.05"]),
    ("WEIGHT_DECAY", ["0.1", "0.2", "0.3"]),
    ("TOTAL_BATCH_SIZE", ["2**15", "2**16"]),
    ("DEPTH", ["4", "5"]),
])


def sample_config(index):
    rng = random.Random(RANDOM_SEED)
    config = None
    for _ in range(index):
        config = OrderedDict((name, rng.choice(values)) for name, values in SEARCH_SPACE.items())
    if config is None:
        raise ValueError("index must be >= 1")
    return config


def describe_config(config):
    return "random search: " + ", ".join(f"{key}={value}" for key, value in config.items())


def patch_constants(text, config):
    for name, value in config.items():
        pattern = re.compile(rf"^({name}\s*=\s*)([^#\n]+)(.*)$", re.MULTILINE)
        replacement = rf"\g<1>{value:<8}\g<3>"
        text, count = pattern.subn(replacement, text, count=1)
        if count != 1:
            raise RuntimeError(f"Could not patch exactly one assignment for {name}")
    return text


def apply_config(config, path=TRAIN_FILE):
    with open(path, "r", encoding="utf-8") as f:
        text = f.read()
    patched = patch_constants(text, config)
    with open(path, "w", encoding="utf-8") as f:
        f.write(patched)


def main():
    parser = argparse.ArgumentParser(description="Apply a deterministic random PubMedQA training config")
    parser.add_argument("--index", type=int, required=True, help="1-based random-search configuration index")
    parser.add_argument("--apply", action="store_true", help="Patch train_biomed.py")
    parser.add_argument("--show", action="store_true", help="Print JSON config")
    args = parser.parse_args()

    config = sample_config(args.index)
    if args.show:
        print(json.dumps(config, indent=2))
    print(describe_config(config))

    if args.apply:
        if not os.path.exists(TRAIN_FILE):
            raise FileNotFoundError(TRAIN_FILE)
        apply_config(config)
        print(f"applied to {TRAIN_FILE}")


if __name__ == "__main__":
    main()
