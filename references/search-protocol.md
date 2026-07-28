# Search and selection protocol

## Purpose

Use this protocol to collect a defensible set of recent, influential, and newly emerging papers rather than a noisy list of search hits.

## 1. Time windows

- **Main window:** the rolling 36 months ending on the search date. Use exact dates, not only publication years.
- **Fresh arXiv window:** the latest 90 days, sorted by first submission date and checked again by latest revision date.
- **Current-cycle accepted papers:** include papers already present on an official accepted list even when proceedings are not yet published.
- **Older anchors:** include only when necessary to explain an origin, canonical baseline, dataset, or benchmark. Label them `seminal/background`, keep them outside the recent-paper count, and explain why they were retained.

## 2. Venue priority

Prioritize conferences over journals unless the user says otherwise.

### User-priority CS venues

Treat the following as a starting set, then adapt by topic and verify the current venue tier against the latest official CCF list or the field's recognized top-venue sources:

- General AI/ML: NeurIPS, ICML, ICLR, AAAI, IJCAI.
- Computer vision/multimodal: CVPR, ICCV, ECCV, ACM MM.
- NLP: ACL, EMNLP, NAACL where topic-relevant.
- Data mining/IR/Web: KDD, SIGIR, WWW/TheWebConf.
- Robotics/embodied AI: relevant field-leading venues such as RSS, CoRL, ICRA, IROS, plus the CS venues above; label non-CCF status accurately.
- Security/systems/software topics: switch to the applicable CCF-A and field-leading venue set instead of forcing an AI list.

Journal priority includes IEEE TPAMI, IJCV, IEEE TIP, JMLR, and relevant CCF-A journals, followed by Nature, Science, and directly relevant main/subjournals. Verify journal identity, article type, online-first date, and final publication status at the publisher.

Do not claim that every named venue is CCF-A. Store both `venue_tier_verified_at` and the source used for the classification.

## 3. Source hierarchy

Use multiple discovery sources but ground important claims in primary sources.

| Priority | Source type | Examples | Use |
|---|---|---|---|
| 1 | Official proceedings/accepted lists | CVF Open Access, PMLR, NeurIPS proceedings, OpenReview venue groups, AAAI proceedings, ACL Anthology, ACM DL, IEEE Xplore | Acceptance, bibliographic truth, lawful PDF |
| 1 | Publisher article page | IEEE, ACM, Springer/Nature, Science, journal site | Publication status, DOI, dates, version |
| 1 | arXiv abstract/API/HTML | arxiv.org | Preprint date/version, abstract, open PDF |
| 2 | Scholarly metadata graph | Crossref, OpenAlex, Semantic Scholar | Deduplication, related work, citation/momentum signals |
| 2 | Author/project/code page | University page, project site, GitHub | Accepted manuscript, code/data, reproducibility context |
| 3 | General web or Scholar-like index | Web search, Google Scholar | Discovery only; verify elsewhere |

Useful official locations include:

- `openaccess.thecvf.com` for CVPR/ICCV papers.
- `proceedings.mlr.press` for ICML and other PMLR venues.
- `proceedings.neurips.cc` for NeurIPS proceedings.
- official OpenReview venue groups for ICLR and other supported venues.
- `aclanthology.org` for ACL-family papers.
- official AAAI proceedings, ACM Digital Library, IEEE Xplore, and publisher pages.

URLs change. Prefer the current official site over a hard-coded route.

## 4. Query matrix

Create English and Chinese term families before searching:

1. exact topic phrase;
2. abbreviations and alternate spellings;
3. task synonyms;
4. method/architecture synonyms;
5. benchmark/dataset names;
6. application terms;
7. negative terms for common false positives.

Combine them into:

- broad topical queries;
- venue-specific queries for every in-scope year/cycle;
- `site:` queries when official search is weak;
- arXiv category + keyword queries sorted by submission date;
- backward/forward citation and related-paper expansion from strong seeds.

Stop only after reasonable saturation: two successive query/source expansions should add less than roughly 10% new eligible papers, or the user-specified quota and coverage have both been satisfied. Do not pad a weak set to hit a number.

Default scale:

- narrow topic: 12-20 retained papers;
- broad topic with subdirections: 20-40 retained papers, normally at least 4-6 strong papers per major subdirection;
- use fewer when the field is genuinely new, and explain the evidence ceiling.

## 5. Candidate verification

For each candidate verify:

- normalized title and complete author list;
- first public date and latest version date;
- DOI and arXiv ID when present;
- official venue/journal status;
- paper type (full paper, workshop, survey, dataset, technical report);
- official/project/code URLs;
- retraction, withdrawal, or major correction notices.

Acceptance labels:

- `officially accepted`: official accepted list or proceedings entry exists;
- `journal published` or `online-first`: publisher entry exists;
- `arXiv preprint`: no verified venue publication;
- `status unverified`: conflicting or insufficient evidence.

Never translate `submitted to`, an arXiv comment, a filename, or a personal webpage claim into confirmed acceptance without official corroboration.

## 6. Deduplication

Deduplicate in this order:

1. DOI exact match;
2. arXiv ID including version lineage;
3. normalized title plus first author/year;
4. fuzzy title match followed by manual identity check.

Keep one PDF. Prefer official open-access proceedings/publisher accepted versions; otherwise use the newest arXiv version. Record all alternate URLs and status transitions in the manifest.

## 7. Scoring and selection

Score every serious candidate out of 100:

| Dimension | Weight | Evidence |
|---|---:|---|
| Topic relevance | 30 | Directly answers the requested task/method/application |
| Evidence/venue quality | 20 | Verified top venue/journal, or convincing preprint evidence |
| Novelty/contribution clarity | 15 | Clear gap and non-trivial contribution |
| Empirical rigor | 15 | Strong baselines, multiple datasets, ablations, fair metrics |
| Recency | 10 | Exact age within the 36-month/90-day windows |
| Momentum/utility | 10 | Age-normalized citations, code/data, follow-up activity, community uptake |

Decision guidance:

- `80-100`: core paper; retain.
- `70-79`: strong complementary paper; retain when it improves coverage.
- `60-69`: watchlist or niche; retain only with a documented reason.
- `<60`: exclude by default.

Official top-venue status is not a substitute for relevance. For very new arXiv work, treat absent citations as neutral and judge method/evidence directly.

### Fatal quality vetoes

Reject or quarantine a paper despite its score when any applies:

- withdrawn/retracted or identity cannot be verified;
- title/abstract fit but method and experiments do not address the topic;
- no meaningful evaluation for an empirical claim, without a defensible theory/position-paper role;
- suspiciously copied, inconsistent, or fabricated-looking content;
- PDF is incomplete, unreadable, or only slides/extended abstract when a full paper is required;
- duplicate version with no reason to retain both.

## 8. ArXiv pre-download screen

Inspect the abstract/HTML first. If still promising, use a task-local temporary PDF and check:

1. abstract and claimed contribution;
2. introduction and explicit gap;
3. method substance and novelty;
4. experimental setup, baselines, datasets, and metrics;
5. main results and ablations;
6. conclusion and limitations;
7. author/project/code signals only as supporting evidence.

Permanently download only after the paper reaches the normal inclusion threshold and has no fatal veto. Record a concise rationale such as `new 2026 preprint; directly addresses X; multi-benchmark evaluation; code available`.

## 9. Hotness without popularity bias

Use retrieval-dated signals. Prefer age-normalized citations and evidence of follow-up use over raw totals. Code stars, downloads, social discussion, and lab reputation are weak auxiliary signals, never proof of scientific quality. Ensure the retained set includes:

- strongest verified recent papers;
- a few influential/hot papers;
- genuinely new arXiv work with credible evidence;
- diverse labs, methods, datasets, and evaluation settings.

## 10. Access and download rules

- Use official open-access PDFs, arXiv, accepted author manuscripts, or lawful project pages.
- Do not bypass authentication/paywalls or use pirated repositories.
- When only a paywalled record exists, search DOI/arXiv/title for a lawful accepted manuscript and record the substitution.
- Validate `%PDF-` signature, page readability, title identity, page count, and non-trivial file size.
- Hash every retained PDF with SHA-256 and record retrieval date and source URL.
