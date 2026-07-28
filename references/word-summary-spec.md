# Two-layer Word summary specification

This specification is distilled from the user's retained `Proactive_Streaming` notes. Reproduce the information architecture and visual character without copying note text into the skill.

## 1. Shared grounding rules

- Write Chinese by default; retain standard English names for methods, models, datasets, losses, metrics, and venues.
- Read the actual retained PDF. Do not summarize only the abstract or metadata page.
- Tie quantitative claims to a page, figure, or table in the detailed note.
- Distinguish author claims, measured results, and your analysis.
- Write `未报告`, `无法核验`, or `论文未提供` instead of guessing.
- Preserve hedging. Do not turn “may”, “suggests”, or a single-benchmark gain into a universal claim.
- Include exact hardware/training details only when explicitly stated.
- Use normal citations/URLs, never tool tokens.

## 2. Structured JSON input

Use `assets/paper_record.template.json` as the starting schema for `build_word_summaries.py`.

Required top-level fields:

- `paper_stem`: exact PDF stem without extension;
- `short_name`: short method/paper name used in the concise title;
- `pdf_path`, `page_count`, `extracted_char_count`;
- `metadata`: ordered key-value object;
- `one_sentence`: one accurate contribution sentence;
- `detailed_sections`: ordered section objects;
- `concise_sections`: ordered section objects.

Supported blocks:

```json
{"type":"paragraph","text":"...","label":"optional bold lead"}
{"type":"bullet","text":"...","label":"optional bold lead"}
{"type":"number","text":"...","label":"optional bold lead"}
{"type":"subheading","text":"1 Overall architecture","level":2}
{"type":"table","headers":["A","B"],"rows":[["...","..."]]}
{"type":"image","path":"ABSOLUTE_PATH","caption":"Fig. 2, p. 5: ...","width_inches":6.0}
```

Use real paragraphs, real list styles, and real tables. Do not fake tables with pipe text.

## 3. Detailed same-stem DOCX

Filename: `<PDF_STEM>.docx`.

### Required order

1. document title using the PDF stem;
2. source PDF path, page count, and extracted character count;
3. `标题与基本信息`;
4. `一句话概括`;
5. `研究背景`;
6. `现有限制/问题`;
7. `所提出的方法`;
8. `方法如何解决上述问题`;
9. `主要实验与结果`;
10. `局限性与可借鉴点`;
11. `关键词/术语表`;
12. `证据锚点`.

### Content requirements

`标题与基本信息` should include title, authors, institutions, verified venue/status, dates/version, DOI/arXiv, official/project/code links, model scale/backbone, datasets/benchmarks, and why it was included when known.

`一句话概括` must state problem + method + main evidence, not marketing language.

`研究背景` explains the field transition and why the problem matters.

`现有限制/问题` lists specific shortcomings of prior work and separates paper-stated limitations from your synthesis.

`所提出的方法` reconstructs the pipeline, components, objectives/equations, training/inference flow, and design choices. Use Heading 2/3 subsections.

`方法如何解决上述问题` maps each identified problem to a mechanism and supporting evidence.

`主要实验与结果` covers hardware, backbone/model size, training strategy, datasets, benchmarks, baselines, main results, ablations, efficiency, robustness/generalization, and failure cases. Mark unreported items explicitly.

`局限性与可借鉴点` contains separate subsections for limitations, reusable design ideas, and concrete follow-up experiment ideas.

`关键词/术语表` defines recurring terms concisely.

`证据锚点` lists important claim -> page/section/figure/table locations. Include enough anchors for later verification.

### Detailed visual format

- A4 portrait; 1 inch margins on all sides.
- Title: black, 16 pt, bold, 11 pt after.
- Heading 1: 16 pt, `#2E74B5`.
- Heading 2: 13 pt, `#2E74B5`.
- Heading 3: 12 pt, `#1F4D78`.
- Body: Aptos/等线-compatible sans serif, 11 pt, approximately 1.25 line spacing, 6 pt after.
- Source lines: 10 pt italic.
- Use bold lead labels inside bullets, matching the retained detailed-note style.
- Prefer 8-15 substantive pages for a typical full paper; let content determine length.

## 4. `总结_` concise DOCX

Filename: `总结_<PDF_STEM>.docx`.

This is a second synthesis pass for quick research reuse. It must be independently rewritten in direct language, not produced by truncating the detailed note.

### Required skeleton

1. `一.<ShortName>`
2. `1.现有限制`
3. `2.方法概括：<core mechanism + research value>`
4. method subsections such as `2.1`, `2.2`, ...
5. `3.实验`
6. experiment subsections covering compute, model, training, benchmarks, main results, ablations, and efficiency as applicable
7. `4.局限性/可借鉴点`

Use short numbered paragraphs and bold lead phrases. Explain difficult mechanisms in plain Chinese while preserving exact technical meaning. Highlight what can be reused in the user's own work.

### Figure rules

- Include 1-4 key method/result figures only when they materially improve comprehension.
- Crop tightly: exclude unrelated page prose, headers, footers, and margins.
- Prefer overview architecture, a core mechanism, main result, and a decisive ablation/efficiency plot.
- Add a short caption with original figure/table number and PDF page.
- Do not insert decorative images or unreadable whole-page screenshots.

### Concise visual format

- A4 portrait; left/right margins 1.25 inches; top/bottom 1 inch.
- Use Normal-style black paragraphs throughout, reflecting the retained quick-note documents.
- Main title and numbered headings: bold, about 11.5-12 pt.
- Body: Aptos/等线-compatible sans serif, 11 pt, about 1.5 line spacing.
- Prose may use a two-character first-line indent; labels and numbered items stay flush left.
- Keep the layout dense but readable, normally 3-6 pages.

## 5. QA checklist

For each detailed/concise pair verify:

- title and identity match the PDF;
- all required sections exist;
- venue/status is verified and accurately labeled;
- no abstract-only summary;
- methods and experiments contain concrete details;
- all numbers agree with the paper;
- limitations and reusable ideas are distinct;
- images are legible and captions identify their source;
- no broken characters, fake bullets, fake tables, clipping, or bad page breaks;
- filenames obey the triplet contract.
