---
name: literature-network-map
description: "Maps a set of papers as a citation network (who cites whom, bibliographic coupling, co-citation, content similarity) with per-paper metrics (citations, FWCI, RCR, retraction and correction flags), likely missed papers, a one-paper mode that builds a Connected Papers style graph around an origin paper, and a monitor mode for new papers, from OpenAlex, Semantic Scholar and iCite, as an interactive 3D and 2D map plus CSV, GraphML and VOSviewer files. Use for \"mạng lưới trích dẫn\", \"bản đồ tài liệu\", \"bài nào trích bài nào\", \"bài tương tự\", \"chỉ số bài báo\", \"citation chasing\", \"theo dõi bài mới\", \"tìm bài bỏ sót\", \"bài bị rút trên bản đồ\", \"Connected Papers\", \"VOSviewer\"."
---

# Literature network map

Output rules: deliverables contain no AI-typical glyphs (em/en dash, arrows, inline bullets or middle dots, ellipsis glyph, emoji); the script already rewrites them inside source titles. Reply in the user's language (default Vietnamese); keep English method terms.

## 0. Limits to say first
- Coverage: open citation data misses much Vietnamese literature (VJOL journals, theses, ministry documents, books); those papers appear unmatched or with empty reference lists, so their links are missing, not absent. Report the match rate.
- Metrics measure attention, not quality or risk of bias. Use `research-quality-appraisal` for quality.
- Counts differ by source (OpenAlex widest, Semantic Scholar narrower, iCite PubMed only) and change daily; FWCI can differ slightly between OpenAlex endpoints. Always state source and retrieval date.
- OpenAlex needs a free API key since 13 Feb 2026 (`OPENALEX_API_KEY`); without one the daily budget is small. Semantic Scholar works without a key on a shared, throttled pool (`S2_API_KEY` optional). Missing optional sources are skipped, not fatal.

## 1. Run
```
python3 <this skill's base dir>/scripts/citation_network.py refs.txt OUT --resolve-titles --title "..."
python3 <this skill's base dir>/scripts/citation_network.py - OUT --query "dengue knowledge attitudes practices Vietnam" --n 30
python3 <this skill's base dir>/scripts/citation_network.py - OUT --origin 10.1136/bmj.n71 --origin-n 40
```
One paper, no list yet (`--origin`, Connected Papers style): candidates are the origin's references, the works citing it (up to `--max-citing`) and the `--origin-pool` papers most often cited together with it (second order, often parallel work that never cites the origin). Each is scored by similarity to the origin: normalised bibliographic coupling plus normalised co-citation, the two measures Connected Papers names; the top `--origin-n` (default 40, "a few dozen") become the input set with the origin as TL 1, and the usual pipeline adds links, clusters, metrics and the two suggestion lists, which play the role of Connected Papers' Prior works and Derivative works. Each paper gets its shortest path to the origin in similarity space (highlighted on hover in the 3D map, listed in the drawer and report). `origin_candidates.csv` keeps every scored candidate. Say that the list will differ from connectedpapers.com: its formula is unpublished and it scans about 50,000 papers per graph, while this pool is first order plus co-cited papers.
Input: reference list text (one per line, any style; DOI, PMID or OpenAlex id found anywhere in the line), `.ris` or `.bib` (Zotero, EndNote, Mendeley exports), or a PubMed export (`.nbib`, or MEDLINE text with `PMID- ` lines). `--resolve-titles` matches lines without ids by title and accepts a match only when the OpenAlex title appears almost verbatim in the line; matched-by-title items are listed for checking. Responses are cached in `OUT/.cache`, so reruns are free.
Options: `--top 15` suggestions per kind, `--max-citing 2000` citing works scanned, `--min-shared 2`, `--sim-floor 0.80 --sim-k 3`, `--no-s2`, `--no-icite`, `--keep-offtopic` (by default a suggestion that shares no title word of 5 or more letters with any input title is dropped and named in the log), `--coauthor 10` (add up to 10 other works by authors who appear on 2 or more inputs, on-topic only; Litmaps calls this co-authorship search). `--no-crossref` skips the post-publication notices.

Post-publication notices: every work with a DOI is checked in Crossref ("updated-by", which includes Retraction Watch data; same source as claim-verification's verify_refs.py) besides OpenAlex is_retracted. Nodes get retracted, concern (expression of concern) and corrected flags plus the dated notice list; report.md has a section listing them, both HTML maps show them on the paper card, nodes.csv carries the columns and VOSviewer labels carry the tags. Tested 25/11/2026 on Wakefield 1998, Mehra NEJM 2020, Mehra Lancet 2020 (all flagged with their expression of concern, corrections and retraction), PRISMA 2020 and Taylor 2014 (no notice).
Monitor: rerun the same input into a new folder with `--since PREVIOUS_OUT` and the same options (in monitor mode citing works are scanned newest first, so the cap keeps recent papers; the first monitor run after a normal run overcounts and says so, and every later run compares like with like); writes `new_since_last.md` and `.csv` (new map suggestions and new works citing the inputs). For a standing alert, create a scheduled task that reruns this monthly and sends the file.

Connected Papers (studied 29/11/2026, `references/sources-and-methods.md` section 6) contributed the one-paper mode above. Design borrowed from Litmaps (studied 25/11/2026, details and sources in `references/sources-and-methods.md`): seed set plus suggestions shown distinctly, suggestions ranked by shared references and citations with the inputs, a separate co-authorship route and a content-similarity route, axes or size by citations, momentum (citations per year here; Litmaps uses age-adjusted citations) and in-map connectivity (`local_in_seeds` here), and Monitor for new papers. To read the papers found, pass their DOIs to `fulltext-retrieval`.

## 2. Outputs (in OUT)
- `network3d.html`: the main view, a 3D map you can rotate, pan and zoom (dark observatory design, glass panels, citation flow particles, camera flies to a clicked paper, drawer with all metrics and relations, timeline layout, cluster isolation, search). Works offline: the 3D library (3d-force-graph, MIT) is embedded. For an artifact, run with `--lib https://cdn.jsdelivr.net/npm/3d-force-graph@1.80.1/dist/3d-force-graph.min.js` and publish only the page. Design rules and sources: `references/map-design.md`.
- `network.html`: 2D fallback, self-contained (no external scripts). Toggle link types, size by total citations, local citations, FWCI, RCR, influential citations or citations per year; colour by cluster, year or role; network or timeline layout; search; click a paper for metrics, TLDR, links and its connections. Publish it as an artifact when the user wants to keep or share it.
- `report.md`: match rate and unmatched list; input papers ranked by citations from the other inputs with all metrics; "có thể đã bỏ sót" (top cited by inputs) and "bài mới trích nhiều" (top citing) tables; clusters with title phrases; how to read each metric.
- `nodes.csv`, `edges.csv`, `network.json`; `network.graphml` for Gephi; `vosviewer_map.txt` and `vosviewer_network.txt` for VOSviewer (File, Open, map and network file).

## 3. Use in a review
1. Seed set: the included studies, or the draft reference list, or a query.
2. Read `report.md` first. Screen every suggestion against the eligibility criteria like any search hit; never add a paper because the network suggests it.
3. Citation searching is a supplementary method: report it per TARCiS (direction backward and forward, seed set, source database, date, number screened) and in the PRISMA 2020 flow diagram as "citation searching".
4. When writing, cite counts with source and date ("110 trích dẫn theo OpenAlex, truy xuất 24/11/2026"); give FWCI and RCR only with one line saying what they mean; never rank papers for the reader by metric alone.
5. Content-similar pairs without citation links can reveal parallel work (often Vietnamese and international studies on the same question); check them for duplication of populations.
6. Before delivery run `claim-verification` (kim or vn research design kit) on any numbers taken from the map.

## 4. Other open tools (when the user prefers them)
Local Citation Network (web app, GPL-3, OpenAlex, Semantic Scholar, Crossref; input DOIs or a reference file), litstudy (Python, Apache-2.0), bibliometrix and biblioshiny (R, GPL-3), VOSviewer (free, closed source), pyalex (Python client for OpenAlex, MIT), citationchaser (R, Lens.org). Connected Papers itself is a web app (see its pricing page for current limits); its API (client `connectedpapers-js`, MIT) needs a key from the company, so only use it when the user has one. Details, licences and evidence: `references/sources-and-methods.md`.
