# Sources, methods and tools for literature network maps

Checked 2026-11-24. Re-check API terms before heavy use.

## 1. Data sources used by citation_network.py
| Source | What it gives | Access | Licence of data |
|---|---|---|---|
| OpenAlex | works, authors, venues, references (referenced_works), citing works (filter cites:), cited_by_count, fwci, citation_normalized_percentile, is_retracted, primary_topic, open access | REST API; free API key required since 13 Feb 2026, free daily budget; batch filter of up to 50 to 100 DOIs per call; cursor paging needs a key, page paging works to 10,000 results | CC0 |
| Semantic Scholar | citationCount, influentialCitationCount, TLDR, SPECTER2 embedding (768 dimensions) | Graph API batch endpoint (up to 500 ids); public shared pool, optional key with 1 request per second | API terms: show the Semantic Scholar name and link back when displaying data publicly |
| NIH iCite | Relative Citation Ratio, NIH percentile, citation counts inside PubMed | REST API, batches of PMIDs (the script sends 200), no key | public domain (NIH Open Citation Collection) |
| OpenCitations (not used by default) | DOI-to-DOI citation links | REST API v2, no key | CC0 |

Metric definitions
- FWCI (OpenAlex): citations received divided by citations expected for works of the same type, year and subfield; 1.0 is world average. OpenAlex counts more uncited works than Scopus, which pushes FWCI of cited works up; do not compare with SciVal values.
- citation_normalized_percentile: the same normalisation as a percentile, with top 1% and top 10% flags.
- RCR (Hutchins et al. 2016): article citation rate divided by the expected rate of its field, where the field is defined by its co-citation network, benchmarked so the median NIH-funded paper scores 1.0; not computed for the latest fiscal year. Critiques of its stability for papers with few citations: Janssens et al. 2017.
- Influential citations (Semantic Scholar): citations its model classifies as having a large influence on the citing paper.

## 2. Network relations
- Direct citation: A lists B in its references.
- Bibliographic coupling (Kessler 1963): A and B share references; similar at the time of writing. Weight here: shared / sqrt(refsA * refsB) (Salton cosine).
- Co-citation (Small 1973): later papers cite A and B together; similarity as judged by the field, grows over time. Weight: co-citing / sqrt(citingA * citingB), computed from the scanned citing works only.
- Content similarity: cosine of SPECTER2 embeddings (SPECTER, Cohan et al. 2020; SPECTER2 evaluated in SciRepEval, Singh et al. 2023), kept for each paper's nearest neighbours above a floor, so the map shows the strongest pairs, not a hairball.
- Clusters: Louvain modularity communities (Blondel et al. 2008) on the combined weighted graph, fixed seed; labels are the most distinctive title phrases (two-syllable phrases help Vietnamese titles).
- Suggestions follow the Local Citation Network idea: "top cited" (outside the set, cited by at least 2 inputs) and "top citing" (later works citing at least 2 inputs).

## 3. Citation searching in systematic reviews
- Citation tracking (backward: reference lists; forward: citing papers) is a supplementary search method; a scoping review mapped its use and evidence (Hirt et al. 2023).
- TARCiS statement (Hirt et al. 2024) gives terminology and reporting recommendations for citation searching; report seeds, directions, databases or tools, dates and numbers screened.
- citationchaser (Haddaway et al. 2022) does transparent backward and forward chasing with Lens.org data and RIS export.

## 4. Other open tools
| Tool | Type | Licence | Note |
|---|---|---|---|
| Local Citation Network (localcitationnetwork.github.io) | web app | GPL-3 | OpenAlex, Semantic Scholar, Crossref or Zotero Cita; DOI list or file input; top cited and top citing; maintainer seeks contributors (README, last commit 2026-05) |
| litstudy (Heldens et al. 2022) | Python | Apache-2.0 | metadata from several sources, bibliographic networks, topic modelling; Scopus needs an institutional key |
| bibliometrix and biblioshiny (Aria and Cuccurullo 2017) | R | GPL-3 | full science mapping from Scopus or Web of Science exports |
| VOSviewer (van Eck and Waltman 2010) | desktop and web | free, closed source | reads the map and network files this script writes |
| pyalex | Python client | MIT | API key required since Feb 2026 |
| lit_review_graph | Python | MIT | local Connected Papers style graph; last commit 2023 |
| Connected Papers, Litmaps, ResearchRabbit, Inciteful | web | proprietary or freemium | use for discovery only; record what was found and screen it normally |
Do not copy GPL-3 code into this kit; reuse ideas and data sources only.

## 5. How Litmaps works (studied 25/11/2026) and what this skill took from it
| Litmaps feature | How it works (source) | In this skill |
|---|---|---|
| Data | Crossref, Semantic Scholar and OpenAlex metadata; indexes only works with open metadata; deduplicates versions and shows the best-quality one (docs.litmaps.com, "Where do our articles come from?") | OpenAlex plus Semantic Scholar and iCite; unmatched inputs listed, not dropped |
| Seed map | one or more seed articles; map of the most connected citations and references (docs.litmaps.com, search algorithms) | input list is the seed set; role "seed" drawn distinctly |
| Top Shared Citations and References | for one input: the most inter-connected works among its citations, references and co-citations; for several inputs: among all their citations and references; bibliographic coupling and a falloff curve rank results | top cited (references shared by 2 or more inputs) and top citing (works citing 2 or more inputs) |
| Co-authorship search | recommends works by authors common to the inputs | `--coauthor N` |
| Semantic search | titles and abstracts, the only algorithm not using citations | SPECTER2 similarity links (Semantic Scholar) |
| Axes and size | default x publication date, y citations; options cite count, ref count, momentum (citations adjusted for recency), map connectivity (citations within the map) | timeline layout; size by citations, in-map citations (`local_in_seeds`), FWCI, RCR, influential citations, citations per year |
| Monitor | reruns a saved search and emails new related articles; free plan monthly with default settings, Pro configurable | `--since PREVIOUS_OUT` writes new_since_last.md; schedule it for alerts |
| Plans | Free: up to 20 inputs, 2 maps, 100 articles per map, monthly alerts; Pro USD 10 per month: unlimited, filters, Zotero sync (third-party summaries of litmaps.com/pricing, checked Aug to Oct 2026) | no limits; runs locally on open data |
Not adopted: account, shared workspaces, Zotero sync. Litmaps' exact ranking formula and falloff curve are not published, so this skill uses plain counts and says so.

## 6. How Connected Papers works (studied 29/11/2026) and what this skill took from it
Sources: connectedpapers.com/about (read in a browser, the site needs JavaScript); github.com/ConnectedPapers, which shows two public repositories: `connectedpapers-js` and `zahlen` (a fork of a data structures course repo, not related to the product). The full repository list is closed to automated reading, so other repositories may exist.
| Connected Papers | How it works (source) | In this skill |
|---|---|---|
| Graph around one origin paper | analyses about 50,000 papers and keeps the few dozen with the strongest connections to the origin (about page) | `--origin`, default 40 kept; pool is first order plus the most co-cited papers, far smaller than 50,000 |
| Similarity, not a citation tree | papers that never cite each other can be close; metric "based on" co-citation and bibliographic coupling, papers with overlapping citations and references treated as related (about page) | score = coupling / sqrt(refs origin x refs other) + co-citation / sqrt(citing works scanned x citations of other); equal weights because the real formula is not published |
| Layout | force directed graph that clusters similar papers and pushes dissimilar ones apart (about page) | existing force layouts (2D spring, 3D force) plus Louvain clusters |
| Path to origin | on selecting a node, the shortest path to the origin in similarity space is highlighted (about page) | `path_to_origin` per node, distance 1 / combined edge weight; drawn on hover in the 3D map, listed in drawers and report |
| Data | Semantic Scholar paper corpus, ODC-BY (about page) | OpenAlex (CC0) for links, Semantic Scholar for TLDR, embeddings and influential citations |
| Prior and Derivative works | lists in the web app (not described on the about page, not verified here) | the existing top cited and top citing suggestion tables |
| API | `connectedpapers-js` (MIT, TypeScript, 16 stars, read 29/11/2026): `getGraph({paper_id, fresh_only})`, `getRemainingUsages()`, `getFreeAccessPapers()`, async iterator with build progress; paper ids are Semantic Scholar SHA ids; statuses BAD_ID, NOT_IN_DB, OLD_GRAPH, FRESH_GRAPH, IN_PROGRESS, QUEUED, BAD_TOKEN, OUT_OF_REQUESTS, OVERLOADED; graphs older than 30 days can be rebuilt; a graph opened in the last 30 days does not use quota again; default 5 builds per minute per key; keys by request to the company (README) | not wrapped: it needs a private key and the graph schema is not documented; the open pipeline above needs no key |
Not adopted: accounts and saved graphs. No code from either repository was copied.

## References
1. Hirt J, Nordhausen T, Fuerst T, Ewald H, Appenzeller-Herzog C; TARCiS study group. Guidance on terminology, application, and reporting of citation searching: the TARCiS statement. BMJ. 2024;385:e078384. doi:10.1136/bmj-2023-078384
2. Hirt J, Nordhausen T, Appenzeller-Herzog C, Ewald H. Citation tracking for systematic literature searching: a scoping review. Res Synth Methods. 2023;14(4):563-79. doi:10.1002/jrsm.1635
3. Haddaway NR, Grainger MJ, Gray CT. Citationchaser: a tool for transparent and efficient forward and backward citation chasing in systematic searching. Res Synth Methods. 2022;13(4):533-45. doi:10.1002/jrsm.1563
4. Small H. Co-citation in the scientific literature: a new measure of the relationship between two documents. J Am Soc Inf Sci. 1973;24(4):265-9. doi:10.1002/asi.4630240406
5. Kessler MM. Bibliographic coupling between scientific papers. Am Doc. 1963;14(1):10-25. doi:10.1002/asi.5090140103
6. Cohan A, Feldman S, Beltagy I, Downey D, Weld DS. SPECTER: document-level representation learning using citation-informed transformers. In: Proc ACL 2020. p. 2270-82. doi:10.18653/v1/2020.acl-main.207
7. Singh A, D'Arcy M, Cohan A, Downey D, Feldman S. SciRepEval: a multi-format benchmark for scientific document representations. In: Proc EMNLP 2023. p. 5548-66. doi:10.18653/v1/2023.emnlp-main.338
8. Blondel VD, Guillaume JL, Lambiotte R, Lefebvre E. Fast unfolding of communities in large networks. J Stat Mech. 2008;2008(10):P10008. doi:10.1088/1742-5468/2008/10/P10008
9. Hutchins BI, Yuan X, Anderson JM, Santangelo GM. Relative Citation Ratio (RCR): a new metric that uses citation rates to measure influence at the article level. PLoS Biol. 2016;14(9):e1002541. doi:10.1371/journal.pbio.1002541
10. Janssens ACJW, Goodman M, Powell KR, Gwinn M. A critical evaluation of the algorithm behind the Relative Citation Ratio (RCR). PLoS Biol. 2017;15(10):e2002536. doi:10.1371/journal.pbio.2002536
11. Priem J, Piwowar H, Orr R. OpenAlex: a fully-open index of scholarly works, authors, venues, institutions, and concepts. arXiv:2205.01833. 2022.
12. Heldens S, Sclocco A, Dreuning H, van Werkhoven B, Hijma P, Maassen J, et al. litstudy: a Python package for literature reviews. SoftwareX. 2022;20:101207. doi:10.1016/j.softx.2022.101207
13. Aria M, Cuccurullo C. bibliometrix: an R-tool for comprehensive science mapping analysis. J Informetr. 2017;11(4):959-75. doi:10.1016/j.joi.2017.08.007
14. van Eck NJ, Waltman L. Software survey: VOSviewer, a computer program for bibliometric mapping. Scientometrics. 2010;84(2):523-38. doi:10.1007/s11192-009-0146-3
Web sources: connectedpapers.com/about and github.com/ConnectedPapers/connectedpapers-js README read 2026-11-29; Litmaps help centre (docs.litmaps.com: database FAQ, search and explore algorithms, visualisation axes) read 2026-11-25; OpenAlex authentication and FWCI help pages (developers.openalex.org, help.openalex.org); Semantic Scholar API overview (semanticscholar.org/product/api); NIH iCite help (support.icite.nih.gov); VOSviewer file types (app.vosviewer.com/docs); repository LICENSE files read 2026-11-24.
