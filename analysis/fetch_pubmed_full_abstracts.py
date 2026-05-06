"""
Fetch full PubMed abstracts for manual error-analysis cases.

This script uses NCBI E-utilities via PubMed efetch and writes a reproducible
TSV artifact for the selected PubMedQA validation examples that were marked as
requiring full abstract review.

Usage:
    uv run python analysis/fetch_pubmed_full_abstracts.py
"""

from __future__ import annotations

import argparse
import ssl
import time
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

import pandas as pd


DEFAULT_PMIDS = [
    "27554179",
    "23453079",
    "10430303",
    "19504993",
    "23379759",
    "19351635",
    "20736672",
    "16538201",
    "27184293",
    "25592625",
    "15483019",
]


def text_or_empty(node: ET.Element | None) -> str:
    if node is None:
        return ""
    return " ".join("".join(node.itertext()).split())


def fetch_pubmed_xml(pmids: list[str], email: str, tool: str) -> bytes:
    params = {
        "db": "pubmed",
        "id": ",".join(pmids),
        "retmode": "xml",
        "email": email,
        "tool": tool,
    }
    url = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?" + urllib.parse.urlencode(params)
    context = None
    try:
        import certifi

        context = ssl.create_default_context(cafile=certifi.where())
    except Exception:
        context = ssl.create_default_context()
    with urllib.request.urlopen(url, timeout=60, context=context) as response:
        return response.read()


def parse_article(article: ET.Element) -> dict[str, str]:
    medline = article.find("MedlineCitation")
    article_node = medline.find("Article") if medline is not None else None
    pmid = text_or_empty(medline.find("PMID") if medline is not None else None)
    title = text_or_empty(article_node.find("ArticleTitle") if article_node is not None else None)
    journal = text_or_empty(article_node.find("Journal/Title") if article_node is not None else None)

    year = ""
    if article_node is not None:
        year = text_or_empty(article_node.find("Journal/JournalIssue/PubDate/Year"))
        if not year:
            year = text_or_empty(article_node.find("Journal/JournalIssue/PubDate/MedlineDate"))

    abstract_parts = []
    structured_parts = []
    if article_node is not None:
        abstract = article_node.find("Abstract")
        if abstract is not None:
            for abstract_text in abstract.findall("AbstractText"):
                label = abstract_text.attrib.get("Label", "").strip()
                text = text_or_empty(abstract_text)
                if not text:
                    continue
                abstract_parts.append(text)
                if label:
                    structured_parts.append(f"{label}: {text}")
                else:
                    structured_parts.append(text)

    mesh_terms = []
    if medline is not None:
        mesh_heading_list = medline.find("MeshHeadingList")
        if mesh_heading_list is not None:
            for mesh in mesh_heading_list.findall("MeshHeading"):
                descriptor = text_or_empty(mesh.find("DescriptorName"))
                if descriptor:
                    mesh_terms.append(descriptor)

    return {
        "pmid": pmid,
        "pubmed_url": f"https://pubmed.ncbi.nlm.nih.gov/{pmid}/" if pmid else "",
        "title": title,
        "journal": journal,
        "year": year,
        "abstract": " ".join(abstract_parts),
        "structured_abstract": "\n".join(structured_parts),
        "mesh_terms": "; ".join(mesh_terms),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Fetch PubMed full abstracts")
    parser.add_argument("--pmids", default=",".join(DEFAULT_PMIDS), help="Comma-separated PMID list")
    parser.add_argument("--out", default="outputs/innovation_audit/manual_error_analysis/pubmed_full_abstracts.tsv")
    parser.add_argument("--raw-xml", default="outputs/innovation_audit/manual_error_analysis/pubmed_full_abstracts.xml")
    parser.add_argument("--email", default="doctorliu@example.com")
    parser.add_argument("--tool", default="autoresearch-macos-biomed-audit")
    args = parser.parse_args()

    pmids = [pmid.strip() for pmid in args.pmids.split(",") if pmid.strip()]
    xml_bytes = fetch_pubmed_xml(pmids, email=args.email, tool=args.tool)
    time.sleep(0.34)

    raw_path = Path(args.raw_xml)
    raw_path.parent.mkdir(parents=True, exist_ok=True)
    raw_path.write_bytes(xml_bytes)

    root = ET.fromstring(xml_bytes)
    rows = [parse_article(article) for article in root.findall("PubmedArticle")]
    df = pd.DataFrame(rows)
    if set(pmids) != set(df["pmid"]):
        missing = sorted(set(pmids) - set(df["pmid"]))
        if missing:
            raise RuntimeError(f"Missing PubMed records: {missing}")
    df["requested_order"] = df["pmid"].map({pmid: i for i, pmid in enumerate(pmids)})
    df = df.sort_values("requested_order").drop(columns=["requested_order"])

    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(out_path, sep="\t", index=False)
    print(f"wrote {len(df)} full PubMed abstracts to {out_path}")


if __name__ == "__main__":
    main()
