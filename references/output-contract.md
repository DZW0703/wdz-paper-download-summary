# Folder, naming, and completion contract

## 1. Folder layout

The user-specified directory is the investigation root:

```text
<root>/
├── paper_manifest.csv
├── excluded_papers.csv
├── search_log.md
├── taxonomy.json
├── audit_report.json
├── 01_<subtopic>/
│   ├── YYYYMMDD_Title.pdf
│   ├── YYYYMMDD_Title.docx
│   └── 总结_YYYYMMDD_Title.docx
└── 02_<subtopic>/
    └── ...
```

If the field has no defensible subdirections, create only `01_综合`. Use 2-6 folders for a genuinely multi-directional topic. Choose stable method/task categories, not arbitrary equal-sized buckets.

Do not place PDFs directly under `<root>`. Do not duplicate the same PDF across folders; keep one primary category and use manifest tags for secondary membership.

## 2. Filename rules

Use:

```text
YYYYMMDD_Sanitized_English_Title.pdf
YYYYMMDD_Sanitized_English_Title.docx
总结_YYYYMMDD_Sanitized_English_Title.docx
```

- `YYYYMMDD` is the earliest verified public date, preferably first arXiv submission or official online date.
- Preserve enough of the English title to identify the paper; remove Windows-invalid characters `< > : " / \ | ? *` and trailing spaces/dots.
- Keep the PDF and detailed DOCX stems identical.
- The concise summary must begin with `总结_` and then the full PDF stem.
- If two papers sanitize to the same stem, append `_arXivID`, `_DOI_suffix`, or `_v2` based on real identity.

## 3. Manifest contract

`paper_manifest.csv` contains one row per retained paper. Required fields:

- `paper_id`, `subtopic`, `title`, `title_zh`, `authors`;
- `first_public_date`, `latest_version_date`, `year`;
- `venue`, `venue_tier`, `venue_tier_source`, `status`;
- `doi`, `arxiv_id`, `official_url`, `arxiv_url`, `pdf_source_url`, `code_url`;
- six component scores and `final_score`;
- `decision`, `decision_reason`, `tags`;
- `pdf_filename`, `detailed_docx`, `concise_docx`;
- `page_count`, `sha256`, `retrieved_at`, `notes`.

Use `decision=include` only after screening. Update paths, page count, hash, and retrieval time immediately after download. Use ISO dates and timestamps.

`excluded_papers.csv` records title/identifier, source, detected date/status, and a specific exclusion reason. Do not silently discard serious candidates.

## 4. Search log contract

Record:

- search start/end timestamps and local timezone;
- exact rolling date range and fresh-arXiv range;
- topic query families and negative terms;
- each source/venue/year searched;
- exact query or accepted-list page;
- filters/sort order, result counts, and screening counts;
- API/network/paywall errors and fallbacks;
- saturation decision and unresolved coverage gaps.

This log makes “systematic and complete” auditable. It does not need to contain raw result dumps.

## 5. Folder classification procedure

1. Inspect the full candidate set before finalizing taxonomy.
2. Propose categories using task, technical mechanism, or application.
3. Merge categories with fewer than roughly three retained papers unless they represent a distinct research direction.
4. Give every paper exactly one primary category.
5. Store additional concepts in `tags`.
6. Freeze `taxonomy.json` before bulk downloading; record later changes with a reason.

## 6. Completion gate

Completion requires:

- every retained manifest row maps to one readable PDF;
- every PDF is under a classification subfolder;
- every PDF has a same-stem detailed DOCX;
- every PDF has a `总结_` same-stem concise DOCX;
- required headings exist and documents contain substantive text;
- every DOCX has been rendered and visually inspected, or the renderer limitation is explicitly reported;
- `audit_deliverables.py` exits 0 and `audit_report.json` records zero errors;
- the final response reports counts and unresolved source gaps.

Use:

```powershell
python scripts/audit_deliverables.py "<root>" --report "<root>\audit_report.json"
```

For structural smoke tests only, thresholds can be lowered with `--min-detailed-chars` and `--min-concise-chars`. Never lower them to make a real incomplete project pass.
