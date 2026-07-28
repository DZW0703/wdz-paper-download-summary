---
name: wdz-paper-download-summary
description: Systematically investigate a research topic, search the latest three years of top conference and journal papers plus new arXiv preprints, verify venue status, screen quality, classify and download lawful PDFs into a user-specified folder, and create two Chinese Word summaries for every PDF. Use when the user says “调研xxx”, “查找xxx有关的最新顶会顶刊论文”, asks for recent/hot/new papers, literature collection, categorized PDF downloads, or per-paper detailed and concise DOCX notes.
---

# WDZ Paper Download & Summary

Execute the complete literature-to-notes workflow. Do not stop at a bibliography when the user requested downloads and Word summaries.

## Required routing

Use the smallest available combination of these capabilities:

- Use academic-search or paper-search tools for broad discovery and metadata.
- Use the browser for official proceedings, publisher pages, accepted-paper lists, project pages, and PDF acquisition.
- Use PDF tools for identity, page-count, extraction, figure/table, and readability checks.
- Use document/DOCX tools for both Word outputs and render-based QA.

If a capability is unavailable, continue with remaining sources and record the gap in `search_log.md`. Retry original URLs at least three times when a VPN is active before trying lawful mirrors.

## Resolve the request

Extract:

1. topic and important synonyms;
2. absolute output directory;
3. rolling date window, defaulting to the latest 36 months through today;
4. any required venues, subtopics, paper count, language, or exclusion rules.

If the output directory is missing, ask one concise blocking question before downloading. Do not guess a destination. Default summaries to Chinese while preserving English technical terms, model names, datasets, equations, and metrics.

## Read the references

Read all three before starting a new investigation:

- [Search and selection protocol](references/search-protocol.md)
- [Folder, naming, and completion contract](references/output-contract.md)
- [Two-layer Word summary specification](references/word-summary-spec.md)

## Execute the workflow

### 1. Initialize the workspace

Create the root, taxonomy, manifests, log, and classification folders:

```powershell
python scripts/init_research_workspace.py --output "ABSOLUTE_OUTPUT_DIR" --topic "TOPIC" --subtopics "SUBTOPIC_1" "SUBTOPIC_2"
```

Omit `--subtopics` when the topic should use the single `01_综合` folder. Never place paper PDFs directly in the root.

### 2. Build a reproducible search matrix

Generate English and Chinese query families for task, method, benchmark, application, and synonyms. Search:

1. official top-conference proceedings and accepted lists;
2. official top-journal/publisher indexes;
3. arXiv, including a separate latest-90-day pass sorted by submission date;
4. Crossref/OpenAlex/Semantic Scholar or equivalent for deduplication and momentum signals;
5. author/project/code pages when needed to verify identity or reproducibility.

Log query, source, filters, timestamp, result count, and errors in `search_log.md` as work proceeds.

### 3. Verify, deduplicate, and score

For every serious candidate:

- verify title, authors, year/date, DOI/arXiv ID, and venue status from primary sources;
- label `officially accepted`, `journal published/online-first`, `arXiv preprint`, or `status unverified` accurately;
- merge versions by DOI, arXiv ID, and normalized title; prefer the official open-access accepted version, otherwise the newest arXiv version;
- score relevance, evidence quality, novelty, empirical rigor, recency, and momentum using the protocol;
- preserve representative, hot, and genuinely new work without letting citation count suppress new papers;
- record rejected candidates and specific reasons in `excluded_papers.csv`.

Do not call an arXiv paper a conference paper solely because its PDF or comments claim submission. Confirm acceptance from the venue or publisher.

### 4. Screen before permanent download

For an official accepted/published paper, confirm topical relevance and download from the proceedings, publisher open-access page, arXiv, or author/project page.

For an arXiv-only paper, first inspect the abstract/HTML and, when needed, a temporary PDF. Read at least the abstract, introduction, method, experiments, conclusion, and limitations. Keep it only if it passes the preprint threshold and has no fatal quality veto. Remove rejected temporary copies; never bypass a paywall or use pirated sources.

Validate each retained file as a readable PDF, not an HTML error page. Record source URL, retrieval date, version, page count, SHA-256, and filename in `paper_manifest.csv`.

### 5. Classify without duplicating files

Create one primary subtopic per paper. If the topic naturally divides, use 2-6 stable method/task-oriented folders. Otherwise use `01_综合`. Put cross-cutting tags in the manifest instead of duplicating PDFs.

Use this filename pattern:

```text
YYYYMMDD_Sanitized_English_Title.pdf
YYYYMMDD_Sanitized_English_Title.docx
总结_YYYYMMDD_Sanitized_English_Title.docx
```

The date is the earliest verified public date. The detailed DOCX stem must exactly match the PDF stem.

### 6. Read each retained paper fully enough to summarize

Extract the full text where possible. Inspect figures, tables, appendix details, and source locations needed for claims. Never infer hardware, training data, baselines, or metrics that the paper does not report. Use `未报告` or `无法核验` when necessary.

Create a structured JSON record following [the Word specification](references/word-summary-spec.md), then build both DOCX files:

```powershell
python scripts/build_word_summaries.py PAPER_RECORD.json --output-dir "PAPER_SUBFOLDER"
```

The detailed note must be source-grounded and complete. The `总结_` note must be a second-pass synthesis, not a shortened copy made by deleting paragraphs. Include 1-4 tightly cropped method/result figures when they materially improve understanding and licensing/source context permits local research use.

### 7. Render and inspect every Word file

Render both DOCX files to page images with the available document workflow. Inspect every page for clipping, missing glyphs, broken images/tables, bad page breaks, and inconsistent headings. Revise and rerender until clean. If no renderer is available, run structural checks and disclose the missing visual gate in the final report.

### 8. Audit before completion

Run:

```powershell
python scripts/audit_deliverables.py "ABSOLUTE_OUTPUT_DIR" --report "ABSOLUTE_OUTPUT_DIR\audit_report.json"
```

Do not declare completion unless the audit exits successfully. Fix every missing/invalid PDF-DOCX-DOCX triplet, manifest mismatch, missing required section, or empty control file.

## Progress and completion behavior

For a long survey, provide compact progress updates at useful milestones: search coverage, screening counts, download counts, summary counts, and audit status. Keep working until the requested scope is complete or a genuine external blocker remains.

The final response must report:

- output directory and subtopic folders;
- included/rejected counts and source/venue coverage;
- number of valid PDF + detailed DOCX + `总结_` DOCX triplets;
- whether Word visual QA passed;
- audit result and any unresolved access/status gaps.

Do not present stale citation counts or “latest” claims without retrieval dates.
