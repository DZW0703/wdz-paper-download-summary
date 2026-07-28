#!/usr/bin/env python3
"""Initialize a categorized literature research workspace without overwriting work."""

from __future__ import annotations

import argparse
import csv
import json
import re
from datetime import datetime
from pathlib import Path


MANIFEST_FIELDS = [
    "paper_id",
    "subtopic",
    "title",
    "title_zh",
    "authors",
    "first_public_date",
    "latest_version_date",
    "year",
    "venue",
    "venue_tier",
    "venue_tier_source",
    "status",
    "doi",
    "arxiv_id",
    "official_url",
    "arxiv_url",
    "pdf_source_url",
    "code_url",
    "relevance_score",
    "evidence_quality_score",
    "novelty_score",
    "empirical_rigor_score",
    "recency_score",
    "momentum_score",
    "final_score",
    "decision",
    "decision_reason",
    "tags",
    "pdf_filename",
    "detailed_docx",
    "concise_docx",
    "page_count",
    "sha256",
    "retrieved_at",
    "notes",
]

EXCLUDED_FIELDS = [
    "title",
    "authors",
    "year",
    "venue_or_status",
    "doi_or_arxiv_id",
    "source_url",
    "screened_at",
    "exclusion_reason",
    "notes",
]


def safe_component(value: str) -> str:
    value = re.sub(r'[<>:"/\\|?*]+', "_", value.strip())
    value = re.sub(r"\s+", "_", value)
    value = re.sub(r"_+", "_", value).strip(" ._")
    if not value:
        raise ValueError("Subtopic becomes empty after filename sanitization")
    return value[:80]


def write_csv_header(path: Path, fields: list[str]) -> None:
    if path.exists():
        return
    with path.open("w", encoding="utf-8-sig", newline="") as handle:
        csv.DictWriter(handle, fieldnames=fields).writeheader()


def parse_subtopics(values: list[str]) -> list[str]:
    parts: list[str] = []
    for value in values:
        parts.extend(item.strip() for item in value.split(",") if item.strip())
    seen: set[str] = set()
    result: list[str] = []
    for part in parts or ["综合"]:
        cleaned = safe_component(part)
        key = cleaned.casefold()
        if key not in seen:
            seen.add(key)
            result.append(cleaned)
    return result


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", required=True, help="Absolute investigation root")
    parser.add_argument("--topic", required=True)
    parser.add_argument("--subtopics", nargs="*", default=[])
    args = parser.parse_args()

    root = Path(args.output).expanduser()
    if not root.is_absolute():
        parser.error("--output must be an absolute path")
    root.mkdir(parents=True, exist_ok=True)

    subtopics = parse_subtopics(args.subtopics)
    folders: list[dict[str, str]] = []
    for index, subtopic in enumerate(subtopics, start=1):
        folder = f"{index:02d}_{subtopic}"
        (root / folder).mkdir(exist_ok=True)
        folders.append({"folder": folder, "label": subtopic})

    write_csv_header(root / "paper_manifest.csv", MANIFEST_FIELDS)
    write_csv_header(root / "excluded_papers.csv", EXCLUDED_FIELDS)

    taxonomy_path = root / "taxonomy.json"
    if not taxonomy_path.exists():
        taxonomy_path.write_text(
            json.dumps(
                {
                    "topic": args.topic,
                    "created_at": datetime.now().astimezone().isoformat(timespec="seconds"),
                    "status": "draft_until_candidate_screening",
                    "subtopics": folders,
                    "changes": [],
                },
                ensure_ascii=False,
                indent=2,
            )
            + "\n",
            encoding="utf-8",
        )

    log_path = root / "search_log.md"
    if not log_path.exists():
        log_path.write_text(
            "# Search log\n\n"
            f"- Topic: {args.topic}\n"
            f"- Started: {datetime.now().astimezone().isoformat(timespec='seconds')}\n"
            "- Rolling window: [fill exact start] to [fill exact end]\n"
            "- Fresh arXiv window: [fill exact start] to [fill exact end]\n"
            "- Timezone: [fill]\n\n"
            "## Query families\n\n[fill]\n\n"
            "## Searches\n\n"
            "| Timestamp | Source/venue | Query/list URL | Filters/sort | Results | Screened | Included | Notes/errors |\n"
            "|---|---|---|---|---:|---:|---:|---|\n\n"
            "## Saturation and gaps\n\n[fill before completion]\n",
            encoding="utf-8",
        )

    print(json.dumps({"root": str(root), "subtopics": folders}, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
