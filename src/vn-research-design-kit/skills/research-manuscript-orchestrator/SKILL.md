---
name: research-manuscript-orchestrator
description: Turns raw research materials (idea notes, data/experiment logs, analysis outputs, a template or school guideline) into a full manuscript, thesis chapter or report via a staged pipeline (outline, verified literature, sections, figures, scored revision) adapted from PaperOrchestra, STORM and data-to-paper. Use for "viết bài báo", "viết luận văn từ dữ liệu đã có", "tổng quan tài liệu có trích dẫn", drafting a paper from results. A study protocol (đề cương nghiên cứu) written before data collection goes to research-ethics-protocol in research-methods-kit.
---

# Research manuscript orchestrator

Reply in Vietnamese unless the target venue is English; keep English technical terms. The user is the author and stays accountable: this skill drafts, it never decides scientific claims.

Sources of the design: PaperOrchestra (Song et al. 2026, arXiv:2604.05018, Apache-2.0: outline -> plots ∥ literature -> sections -> review-scored refinement), STORM (Shao et al., NAACL 2024: perspective-guided question asking before writing), data-to-paper (Ifargan et al., NEJM AI 2024: every number traceable to the code/data that produced it).

## Inputs (collect before stage 1)
| Input | Required | Notes |
|---|---|---|
| Idea summary | yes | aims, methods, contributions. Dense (with definitions, formulas, scales) beats sparse for methods quality (PaperOrchestra ablation) - ask for dense if available |
| Data / experiment log | yes | raw results, tables, analysis output (SPSS/R/Python output, model metrics). The ONLY source of numbers |
| Template / guideline | yes | journal/conference template, or the school's thesis/đề cương format |
| Existing figures | no | none -> stage 2 generates them |
| Literature cutoff date | default today | papers after it are concurrent work, never baselines to beat |

Missing idea or log -> stop and ask; never draft from topic alone. Before starting, state cost: this is many tool calls (search + verification + several review rounds); offer to run one stage at a time.

Scope (house rule 7): a request for one section, one figure or one revision runs only the stage that produces it, reads the existing `ms/` files it depends on, and re-checks only what changed. Run all stages only when the user asks for the whole manuscript.

Work in `ms/` (or the user's folder). Every stage writes a file; later stages read files, not memory.

Before the first stage of a run, declare its outputs: `python3 <this skill's base dir>/scripts/check_manifest.py --new <run-id> --out ms/run-manifest.json`, then list every file this run must write (only the stages in scope). A new run id for each run that changes content; never relabel old files as this run's.

## Stage 1 - Outline (`ms/outline.json`)
One JSON object with three keys:
- `plotting_plan`: per figure `figure_id` (semantic, e.g. `fig_kap_score_by_group`), `plot_type` "plot" | "diagram", `data_source` (log file), `objective`, `aspect_ratio`.
- `lit_plan`: `hook` (broad context) and `gap`, both scoped strictly to what the log measured - no generalisation beyond the data; `perspectives`: 3-5 reader viewpoints (e.g. epidemiologist, clinician, policy maker, methods/NLP reviewer, community health worker), each with 3-5 questions it would ask (STORM); `clusters`: methodology groups for related work.
- `section_plan`: per section, `content_bullets` + `citation_hints`.

Citation hints are EXHAUSTIVE: every dataset, instrument/scale (e.g. KAP questionnaire, eHEALS), statistical method, model, software and guideline mentioned in idea or log gets one. Format "Author (Exact Title)" only when certain; otherwise "paper introducing '<exact name>'". Never guess authors. No orphan subsections (X.1 requires X.2).

## Stage 2 - Figures (`ms/figs/`)
- Diagrams from BioRender on the free plan are allowed only for an unpublished thesis, poster or teaching use, with the watermark and "Created with BioRender.com"; never for a journal manuscript, preprint or published thesis (`scientific-visual-design` §4b). For those, draw the diagram as SVG or use an openly licensed icon set.
- Plots: write a script per figure (`ms/figs/<figure_id>.py`) reading the log file; save PNG ≥ 300 dpi + the script. Numbers on the plot come from the script only.
- Diagrams (framework, flow, study design): build as SVG/HTML or with `scientific-visual-design` assets; attribute open-license art.
- Critique loop (PaperBanana idea): render -> view the image -> list defects (overlap, unreadable labels, wrong scale, Vietnamese diacritics clipped, off-palette) -> fix -> re-render; max 3 loops. Default palette: house palette design system unless the venue/school dictates.
- Runs independently of stage 3; do them in either order.

## Stage 3 - Literature (`ms/refs/registry.json`, `ms/refs/refs.bib` or Vancouver list)
1. Discover per perspective question and citation hint, in BOTH English and Vietnamese queries (Vietnamese with full diacritics; also try unaccented and English-translated titles, since many Vietnamese journals publish English abstracts). Never call Elicit, PubCrawl or Scholar Gateway (removed).

| Tier | Source | Access | Covers |
|---|---|---|---|
| 1 | PubMed, alphaXiv, bioRxiv/medRxiv | connectors | international biomedical, NLP/arXiv, preprints (label not peer-reviewed) |
| 2 | OpenAlex `https://api.openalex.org/works?search=<q>&filter=language:vi` (also `filter=authorships.institutions.country_code:VN`) | WebFetch, free, no key | Vietnamese journals with DOIs (e.g. Tạp chí Y học Cộng đồng, Truyền nhiễm Việt Nam, Y học TP.HCM) |
| 2 | Crossref `https://api.crossref.org/works?query.bibliographic=<q>&rows=20` | WebFetch | same, plus DOI metadata for verification |
| 3 | VJOL `vjol.info.vn` (national portal, ~385 journals) and journal OJS sites: Tạp chí Y học Việt Nam (`tapchiyhocvietnam.vn`), Nghiên cứu Y học (`tapchinghiencuuyhoc.vn`), Y tế Công cộng, Y học Dự phòng, Y Dược học Cần Thơ... | WebSearch `site:<domain> <q>`; if WebFetch fails, Firecrawl scrape or a browser | Vietnamese articles without DOIs or not in OpenAlex |
| 4 | Grey literature: Bộ Y tế guidelines/decisions, WHO IRIS, GSO/Tổng cục Thống kê, Viện VSDT reports, university thesis repositories | WebSearch on official domains | policy, surveillance data, local context; label "grey literature". Laws, decrees, circulars, Bộ Y tế decisions -> `vn-legal-policy-research` (validity check + viện dẫn) |
| 5 | Google Scholar | browser only, discovery only | leads to re-find in tiers 1-4; never cite from a Scholar snippet |
| 5b | Code, models, datasets (GitHub, Hugging Face) | `repo-and-model-research` (eng-product-kit) if installed; else `git clone --depth 1`, raw.githubusercontent.com, Hub API `https://huggingface.co/api/models/<id>` | software and model citations with commit/revision sha |
| 6 | Print-only or paywalled items | The user supplies the PDF/photo | verify from the article's first page |
Consensus only as a backup discovery tool.

2. Verify EVERY candidate and record `verified_by`: `doi` (Crossref/OpenAlex record matches title, authors, year, journal, volume/issue/pages), `journal_page` (article page on the journal/VJOL site; save URL), `pdf` (the user's file), or `official_site` (grey literature). Unverifiable -> not cited; list it for the user with where it was seen. Drop retracted items and items after the cutoff. For a dataset/instrument hint, cite the ORIGINAL paper that introduced it.
3. Deduplicate (same paper often appears in Vietnamese and English titles); write the registry: `{key, doi|pmid|url, title (original language), title_en?, authors, year, journal, vol, issue, pages, language, peer_reviewed, grey_lit, verified_by, used_for: [hint ids], one-line finding}`.
4. Format citations from the verified metadata only (Vancouver by default for Vietnamese medical schools; keep Vietnamese titles and author names with diacritics as published; never from memory).
5. Draft Introduction/Đặt vấn đề and Related work/Tổng quan tài liệu citing ONLY registry entries; critical analysis and positioning, not summaries; each cited claim must match the registry's one-line finding. Report the Vietnamese vs international source mix; Vietnamese evidence is usually what places the study in local context.

Target coverage: report the count of verified references vs what the venue/school typically expects; the user decides if more are needed (don't pad).

## Stage 4 - Sections (`ms/draft_v1.*`)
- Write remaining sections from the outline: abstract, methods, results, discussion, conclusion (or the school's chapter set).
- Numbers: copy exact values from the log. Each number in results gets a provenance tag in a side file `ms/provenance.csv`: `location, value, source_file, cell/line/table`. A number without provenance becomes `[TBD]`.
- Describe figures faithfully from the actual image; never interpret beyond what the plot shows. One figure per float; never merge.
- Statements about Vietnamese law or policy (đặt vấn đề, bàn luận, khuyến nghị) cite the specific document and article after `vn-legal-policy-research`; no policy claim from memory.
- Cross-sectional design -> association language only (có liên quan, không phải nhân quả).
- Don't touch sections the user already wrote unless asked.

## Stage 5 - Scored revision (`ms/review/`)
Reviewer = a separate subagent that hasn't seen the drafting, given only the draft PDF/text, the guideline and this rubric:
- Overall 1-10; axes: soundness, clarity, presentation, contribution, literature (coverage, relevance, critical analysis, positioning, organization, citation rigor); strengths; weaknesses; questions.

Loop (max 3 iterations):
1. Revise addressing weaknesses/questions using only idea, log and registry. Keep listed strengths.
2. Re-review.
3. ACCEPT if overall rises, or overall is equal and no axis falls; otherwise REVERT to the previous version and stop.
4. Before delivery, run `claim-verification`: verify_refs.py on the reference list (every entry VERIFIED or checked by hand), every number traced to the log or analysis output, every claim about a cited paper checked against that paper. Self-review without external evidence does not count (Huang et al., ICLR 2024).
Log each iteration (`scores_before`, `scores_after`, decision) in `ms/review/log.json`.

Deliberate deviations from PaperOrchestra (integrity): never remove or hide limitations to raise the score; reviewer requests needing new data/experiments are listed for the user, not answered with invented content.

## Stage 6 - Language & integrity pass
- Vietnamese output -> run `van-khoa-hoc-tieng-viet-tu-nhien` on prose sections.
- English output -> light edit; keep terminology consistent.
- Final checks (all must pass): every number in text/tables/figures has provenance and matches the log; every citation key is in the registry; no reference after cutoff used as prior art; claims match study design; template sections complete; AI-use disclosure drafted per school/journal policy; `vn-output-hygiene` (run `<this skill's base dir>/../vn-output-hygiene/scripts/check_ai_chars.py` on the delivered file; must print "clean").

## Deliver
First `python3 <this skill's base dir>/scripts/check_manifest.py ms/run-manifest.json` must print "clean". It proves the declared files exist and are fresh, not that they are right; the Stage 6 checks cover content. A file that fails stays listed as missing, never dropped from the manifest.

Draft file(s), figures + scripts, registry + bibliography, `provenance.csv`, review log, and a short list: open `[TBD]`s, reviewer requests needing new data, unverified hints dropped. Label as draft for the user's verification.
