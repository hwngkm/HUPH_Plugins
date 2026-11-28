---
name: phan-bien-doc-lap-slide
description: Independently reviews a slide deck (.pptx/.pdf) built in another thread - figures vs source, real embedded fonts, real font sizes, ratio bars, effects, identity, regressions vs the approved version. Use when the user or a coordinator asks to review/phản biện/rà soát slides.
---

# Independent slide review

Run in a thread **other than** the one that built the deck; the building thread never runs this on its own deck. Reply in Vietnamese, short, issues ranked by severity. Don't trust the builder's claims ("đã sửa", "đã kiểm"): re-measure.

Scripts live in the `slide-template-adapter` skill's `scripts/` folder (`kiem_font_nhung.py`, `do_co_chu.py`, `so_so_lieu.py`, `pptx_inventory.py`). Copy to `work/` first. Needs `pip install fonttools pymupdf --break-system-packages`.

## 1. Inputs
- Path to the new version (.pptx + .pdf) and the **latest approved version**.
- Canonical number source (repo, results file, thesis document). None -> ask, never guess.
- Previous review doc (if any), to continue numbering and correct earlier wrong verdicts.

## 2. Checks (blockers first)
| # | Item | How | Level |
|---|---|---|---|
| 1 | Numbers match source | Recompute from the repo (never copy from old slides); `so_so_lieu.py` approved vs new | P1 |
| 2 | Over-generalisation | Model names, sample sizes, tests stated correctly (e.g. multi-group G-test p ≠ p of the 2 groups plotted); no untested models mentioned; every legal/policy claim cites a document still in force (re-check with `vn-legal-policy-research`) | P1 |
| 3 | Real embedded fonts | `kiem_font_nhung.py`: real name = declared, fsType 0/8, missing VI = 0. MTX-compressed = uncheckable = fail | P1 |
| 4 | Used but not embedded | last line of `kiem_font_nhung.py`; Greek/math glyphs present | P1 |
| 5 | Identity | identity elements of the approved version/brief (logos, footer band) on every slide; template credits if the license requires | P1 |
| 6 | Real font size | `do_co_chu.py` on PDF: body median ≥ 16pt normalised to 13.33"; compare with approved | P2 (P1 if below approved) |
| 7 | Ratio bars/charts | measure bar lengths on the render; one scale per slide; matches % | P2 |
| 8 | Effects | every slide has `p159:morph` in `mc:AlternateContent` with Fade fallback (if the user chose Morph); one type per deck | P2 |
| 9 | Contrast | text on colour ≥ 4.5:1 (≥ 3:1 at ≥ 24pt) | P2 |
| 10 | House rules | no "·"; illustrations ≤ 1/5 slide; agenda slide; last slide thanks + photo + contact; no "(4)" pointers; notes removed if requested | P2 |
| 11 | Overflow, leftover placeholders | render each slide, zoom suspect areas; `markitdown` grep lorem/xxx | P2 |

## 3. Blind comparison (adapted from karpathy/llm-council)
When judging approved vs new on visual quality (items 6-11), render both, label them A/B in random order, judge per slide without knowing which is new, then unblind. Record the A/B mapping in the review doc. Numeric checks (1-5) stay unblinded.

## 3b. Verdict: score, thresholds, automatic fails
Any open P1 = not ready, whatever the scores. Then score items 6-11 each 0 to 3 (0 no evidence, 1 basic, 2 finished, 3 showcase), with one line of measured evidence each. Ready to send: no item below 2 and average at least 2.3. Version 1 of a deck has no baseline: write "chưa đo" for before, never invent a score.
Automatic fails: text overflows or clips on any render; a figure differs from its source; an identity element missing; body text below the approved size; a slide that only a speaker can explain.
Anchors: if `references/anchors/` holds slides rated 1, 2 and 3 (chosen by the owner), view them before scoring and score against them; until then score against the approved version and say no anchors were used. Measured numbers (`do_co_chu.py`, `contrast.py`) are evidence for a score, not the score; a low number needs an explanation, not padding.
Adapted from the visual scorecard of majidmanzarpour/threejs-game-skills (MIT); no text copied.

## 4. Lessons from the previous review (11/2026)
- **"Has an embedded font file" ≠ correct.** The v6/v7 review only checked `.fntdata` presence and passed it; it was truncated Inter labelled Be Vietnam Pro and the user's PowerPoint broke. Always read the EOT payload (`payload = b[eotsize - fontdatasize : eotsize]`) and its cmap.
- **Changing frame size requires normalising font size.** A 10" template (Slidesgo) at 12pt ≈ 16pt on 13.33". Compare decks of different frames by normalised size.
- **A LibreOffice render doesn't replace real PowerPoint** (silent font substitution, Morph invisible). State in the verdict what couldn't be checked and what the user must test.
- A wrong earlier verdict is **corrected publicly** in the doc (strike-through + date), never deleted.

## 5. Reporting
- Write into the deck's review doc (one new section per version); each issue: slide, measured state, proposed fix, source.
- Report concrete defects with their measurement; never endorse or re-score the builder's own self-check. One review per version: the building thread fixes, the next version gets a new review, no review of the review.
- Send the fix list to the building thread (the session's messaging tool or the coordinator); never edit that thread's files.
- Tell the user in ≤ 120 words: ready to send to organisers or not, what the user must do themselves (test in real PowerPoint, pick Morph/Fade), link to the doc.
