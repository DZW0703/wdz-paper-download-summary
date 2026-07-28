#!/usr/bin/env python3
"""Audit categorized PDF + detailed DOCX + concise DOCX research deliverables."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import re
import sys
import zipfile
from datetime import datetime
from pathlib import Path
from xml.etree import ElementTree


DETAILED_HEADINGS = [
    "标题与基本信息",
    "一句话概括",
    "研究背景",
    "现有限制/问题",
    "所提出的方法",
    "方法如何解决上述问题",
    "主要实验与结果",
    "局限性与可借鉴点",
    "关键词/术语表",
    "证据锚点",
]
CONCISE_MARKERS = ["1.现有限制", "2.方法概括", "3.实验", "4.局限性/可借鉴点"]
IGNORED_DIRS = {"tmp", "temp", "_tmp", "00_检索与筛选", "00_调研记录"}


def pdf_info(path: Path) -> tuple[int | None, str | None]:
    head = path.read_bytes()[:1024]
    if not head.startswith(b"%PDF-"):
        return None, "missing %PDF signature (possibly HTML/error page)"
    try:
        from pypdf import PdfReader

        reader = PdfReader(str(path))
        if reader.is_encrypted:
            try:
                reader.decrypt("")
            except Exception:
                return None, "encrypted PDF cannot be read"
        pages = len(reader.pages)
        if pages < 1:
            return None, "PDF has zero pages"
        return pages, None
    except ImportError:
        data = path.read_bytes()
        estimate = len(re.findall(rb"/Type\s*/Page\b", data))
        return (estimate or None), None if estimate else "pypdf unavailable; page count unverified"
    except Exception as exc:
        return None, f"PDF parse failure: {exc}"


def docx_text(path: Path) -> tuple[str, str | None]:
    try:
        with zipfile.ZipFile(path) as archive:
            names = set(archive.namelist())
            if "word/document.xml" not in names:
                return "", "DOCX package lacks word/document.xml"
            root = ElementTree.fromstring(archive.read("word/document.xml"))
            texts = [node.text or "" for node in root.iter() if node.tag.endswith("}t")]
            return "".join(texts), None
    except Exception as exc:
        return "", f"invalid DOCX package: {exc}"


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def normalized_rel(root: Path, path: Path) -> str:
    return str(path.relative_to(root)).replace("\\", "/")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("root")
    parser.add_argument("--report")
    parser.add_argument("--min-detailed-chars", type=int, default=1200)
    parser.add_argument("--min-concise-chars", type=int, default=500)
    parser.add_argument("--no-strict-manifest", action="store_true")
    args = parser.parse_args()

    root = Path(args.root)
    if not root.is_dir():
        parser.error(f"Root directory not found: {root}")

    errors: list[str] = []
    warnings: list[str] = []
    triplets: list[dict[str, object]] = []
    for required in ["paper_manifest.csv", "excluded_papers.csv", "search_log.md", "taxonomy.json"]:
        path = root / required
        if not path.is_file() or path.stat().st_size == 0:
            errors.append(f"missing or empty control file: {required}")

    pdfs = [
        path
        for path in root.rglob("*.pdf")
        if not any(part.casefold() in {value.casefold() for value in IGNORED_DIRS} for part in path.relative_to(root).parts[:-1])
    ]
    if not pdfs:
        errors.append("no retained PDFs found")

    for pdf in sorted(pdfs):
        rel = normalized_rel(root, pdf)
        if pdf.parent == root:
            errors.append(f"PDF is in root instead of a classification folder: {rel}")
        if pdf.stat().st_size < 20_000:
            errors.append(f"PDF is suspiciously small: {rel} ({pdf.stat().st_size} bytes)")
        pages, pdf_error = pdf_info(pdf)
        if pdf_error:
            errors.append(f"{rel}: {pdf_error}")

        detailed = pdf.with_suffix(".docx")
        concise = pdf.with_name(f"总结_{pdf.stem}.docx")
        item_errors: list[str] = []
        for label, path, minimum, markers in [
            ("detailed", detailed, args.min_detailed_chars, DETAILED_HEADINGS),
            ("concise", concise, args.min_concise_chars, CONCISE_MARKERS),
        ]:
            if not path.is_file():
                message = f"missing {label} DOCX for {rel}: {path.name}"
                errors.append(message)
                item_errors.append(message)
                continue
            text, docx_error = docx_text(path)
            if docx_error:
                message = f"{normalized_rel(root, path)}: {docx_error}"
                errors.append(message)
                item_errors.append(message)
                continue
            compact = re.sub(r"\s+", "", text)
            if len(compact) < minimum:
                message = f"{normalized_rel(root, path)} has only {len(compact)} non-space characters; minimum {minimum}"
                errors.append(message)
                item_errors.append(message)
            for marker in markers:
                if marker not in compact:
                    message = f"{normalized_rel(root, path)} missing required section marker: {marker}"
                    errors.append(message)
                    item_errors.append(message)

        triplets.append(
            {
                "pdf": rel,
                "pages": pages,
                "bytes": pdf.stat().st_size,
                "sha256": sha256(pdf),
                "detailed_docx": normalized_rel(root, detailed) if detailed.exists() else None,
                "concise_docx": normalized_rel(root, concise) if concise.exists() else None,
                "valid": not item_errors and pdf_error is None,
            }
        )

    manifest_path = root / "paper_manifest.csv"
    if manifest_path.is_file():
        with manifest_path.open("r", encoding="utf-8-sig", newline="") as handle:
            rows = list(csv.DictReader(handle))
        included = [row for row in rows if row.get("decision", "").strip().casefold() in {"include", "accepted", "downloaded", "summarized"}]
        manifest_names = {Path(row.get("pdf_filename", "")).name.casefold() for row in included if row.get("pdf_filename")}
        disk_names = {path.name.casefold() for path in pdfs}
        if pdfs and not included:
            message = "paper_manifest.csv has no included rows despite retained PDFs"
            (warnings if args.no_strict_manifest else errors).append(message)
        missing_rows = sorted(disk_names - manifest_names)
        missing_files = sorted(manifest_names - disk_names)
        for name in missing_rows:
            message = f"retained PDF missing from included manifest rows: {name}"
            (warnings if args.no_strict_manifest else errors).append(message)
        for name in missing_files:
            errors.append(f"included manifest PDF not found on disk: {name}")

    log_path = root / "search_log.md"
    if log_path.is_file() and "[fill" in log_path.read_text(encoding="utf-8", errors="replace"):
        errors.append("search_log.md still contains [fill] placeholders")

    report = {
        "root": str(root.resolve()),
        "audited_at": datetime.now().astimezone().isoformat(timespec="seconds"),
        "pdf_count": len(pdfs),
        "valid_triplet_count": sum(1 for item in triplets if item["valid"]),
        "errors": errors,
        "warnings": warnings,
        "triplets": triplets,
        "passed": not errors,
    }
    payload = json.dumps(report, ensure_ascii=False, indent=2) + "\n"
    if args.report:
        Path(args.report).write_text(payload, encoding="utf-8")
    print(payload)
    return 0 if not errors else 1


if __name__ == "__main__":
    sys.exit(main())
