"""
Prepare a locked SciFact claim-verification split for an external reference stress test.

The official SciFact test labels are not public, so this script builds an
external reference stress-test task from the official labeled train/dev claim files. It
uses cited-document verification only: each example pairs a claim with one
cited abstract and labels the pair as SUPPORT, CONTRADICT, or NOT_ENOUGH_INFO.

Usage:
    uv run python prepare_scifact.py
"""

from __future__ import annotations

import argparse
import json
import os
import tarfile
from collections import Counter
from pathlib import Path

import requests


SCIFACT_URL = "https://scifact.s3-us-west-2.amazonaws.com/release/latest/data.tar.gz"
LABELS = ("SUPPORT", "CONTRADICT", "NOT_ENOUGH_INFO")
DEFAULT_CACHE = Path(os.environ.get(
    "AUTORESEARCH_SCIFACT_CACHE",
    Path.home() / ".cache" / "autoresearch_biomed" / "scifact",
))


def download(url: str, path: Path, timeout: int = 120) -> None:
    if path.exists():
        print(f"SciFact: found {path}")
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    print(f"SciFact: downloading {url}")
    with requests.get(url, stream=True, timeout=timeout) as response:
        response.raise_for_status()
        with tmp.open("wb") as f:
            for chunk in response.iter_content(chunk_size=1024 * 1024):
                if chunk:
                    f.write(chunk)
    tmp.replace(path)
    print(f"SciFact: saved {path}")


def extract(archive: Path, raw_dir: Path) -> Path:
    data_dir = raw_dir / "data"
    if (data_dir / "corpus.jsonl").exists():
        print(f"SciFact: extracted data found at {data_dir}")
        return data_dir
    raw_dir.mkdir(parents=True, exist_ok=True)
    print(f"SciFact: extracting {archive}")
    with tarfile.open(archive, "r:gz") as tar:
        for member in tar.getmembers():
            target = (raw_dir / member.name).resolve()
            if not str(target).startswith(str(raw_dir.resolve())):
                raise RuntimeError(f"Unsafe path in SciFact archive: {member.name}")
        tar.extractall(raw_dir)
    return data_dir


def read_jsonl(path: Path) -> list[dict]:
    with path.open("r", encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def write_jsonl(path: Path, rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as f:
        for row in rows:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")


def load_corpus(data_dir: Path) -> dict[str, dict]:
    docs = {}
    for row in read_jsonl(data_dir / "corpus.jsonl"):
        docs[str(row["doc_id"])] = row
    return docs


def abstract_text(doc: dict) -> str:
    abstract = doc.get("abstract") or []
    if isinstance(abstract, list):
        return " ".join(str(sentence).strip() for sentence in abstract if str(sentence).strip())
    return str(abstract).strip()


def label_for_doc(claim: dict, doc_id: str) -> str:
    evidence = claim.get("evidence") or {}
    evidence_sets = evidence.get(str(doc_id), [])
    if not evidence_sets:
        return "NOT_ENOUGH_INFO"

    labels = {str(item.get("label", "")).strip().upper() for item in evidence_sets}
    labels.discard("")
    if len(labels) != 1:
        raise ValueError(f"Mixed or missing evidence labels for claim {claim.get('id')} doc {doc_id}: {labels}")
    label = next(iter(labels))
    if label not in LABELS:
        raise ValueError(f"Unexpected SciFact label {label!r}")
    return label


def serialize_example(claim: dict, doc: dict, label: str, split: str) -> dict:
    claim_id = str(claim["id"])
    doc_id = str(doc["doc_id"])
    title = str(doc.get("title", "")).strip()
    abstract = abstract_text(doc)
    text = (
        f"Claim: {claim['claim']}\n"
        f"Title: {title}\n"
        f"Abstract: {abstract}"
    )
    return {
        "id": f"{claim_id}:{doc_id}",
        "claim_id": claim_id,
        "doc_id": doc_id,
        "split": split,
        "claim": str(claim["claim"]).strip(),
        "title": title,
        "abstract": abstract,
        "text": text,
        "label": label,
    }


def build_split(data_dir: Path, corpus: dict[str, dict], split: str) -> list[dict]:
    claims = read_jsonl(data_dir / f"claims_{split}.jsonl")
    rows = []
    missing_docs = []
    seen_pairs = set()
    for claim in claims:
        for doc_id in claim.get("cited_doc_ids", []):
            doc_id = str(doc_id)
            pair = (str(claim["id"]), doc_id)
            if pair in seen_pairs:
                continue
            seen_pairs.add(pair)
            doc = corpus.get(doc_id)
            if doc is None:
                missing_docs.append(doc_id)
                continue
            rows.append(serialize_example(claim, doc, label_for_doc(claim, doc_id), split))
    rows.sort(key=lambda row: (int(row["claim_id"]), int(row["doc_id"])))
    if missing_docs:
        print(f"SciFact: skipped {len(missing_docs)} missing cited docs in {split}")
    return rows


def write_metadata(processed_dir: Path, splits: dict[str, list[dict]]) -> None:
    metadata = {
        "source_url": SCIFACT_URL,
        "task": "cited-document claim verification",
        "labels": list(LABELS),
        "splits": {
            split: {
                "n": len(rows),
                "label_counts": dict(Counter(row["label"] for row in rows)),
            }
            for split, rows in splits.items()
        },
        "note": "Official SciFact test labels are not public; only train/dev are prepared.",
    }
    (processed_dir / "metadata.json").write_text(json.dumps(metadata, indent=2), encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description="Prepare SciFact external reference stress test data")
    parser.add_argument("--cache", default=str(DEFAULT_CACHE))
    parser.add_argument("--force", action="store_true", help="Rebuild processed files even if they exist")
    args = parser.parse_args()

    cache = Path(args.cache).expanduser()
    raw_dir = cache / "raw"
    processed_dir = cache / "processed"
    train_path = processed_dir / "train.jsonl"
    dev_path = processed_dir / "dev.jsonl"

    if not args.force and train_path.exists() and dev_path.exists():
        print(f"SciFact: processed files already exist at {processed_dir}")
        return

    archive = raw_dir / "data.tar.gz"
    download(SCIFACT_URL, archive)
    data_dir = extract(archive, raw_dir)
    corpus = load_corpus(data_dir)
    splits = {
        "train": build_split(data_dir, corpus, "train"),
        "dev": build_split(data_dir, corpus, "dev"),
    }

    for split, rows in splits.items():
        write_jsonl(processed_dir / f"{split}.jsonl", rows)
        print(f"{split:5s}: {len(rows):4d} {dict(Counter(row['label'] for row in rows))}")
    write_metadata(processed_dir, splits)
    print(f"SciFact: wrote {processed_dir}")


if __name__ == "__main__":
    main()
