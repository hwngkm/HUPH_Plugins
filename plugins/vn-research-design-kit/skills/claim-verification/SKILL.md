---
name: claim-verification
description: "Fact-checks a draft before delivery against external evidence (reference databases, source files, code, official legal text), not by re-reading: each claim, number, citation and legal statement is kept, fixed, removed or marked [TBD]. verify_refs.py confirms references exist, match their DOI, PMID or arXiv id, and flags retractions, expressions of concern and corrections. Use for \"kiểm tra ảo giác\", \"kiểm chứng\", \"fact-check\", \"trích dẫn có thật không\", \"rà tài liệu tham khảo\", \"bài bị rút\", \"retracted\", \"expression of concern\", \"đính chính\", and before delivering any report, manuscript, slide text or policy summary. Reference formatting goes to vn-document-format; retraction flags on a citation map come from literature-network-map."
---

# Claim verification

Output rules: no AI-typical glyphs in deliverables (run `vn-output-hygiene`). Laws and policies are looked up now with `vn-legal-policy-research`; every number has a source or [TBD].

Reply in the user's language (default Vietnamese); keep English technical terms.

## Why this order (evidence in references/reliability-evidence.md)
- Re-reading one's own draft is not verification: without external feedback, models fix and break answers about equally often. Verify with tools: databases, files, code, official text.
- Verification questions answered separately from the draft reduce hallucination more than checking in place (Chain-of-Verification).
- Generated reference lists still contain fabricated and wrong citations, including working DOIs that point to other papers. Every reference is checked by script.
- Guessing is rewarded by accuracy-only scoring; here an honest "không đủ bằng chứng" or [TBD] always beats a plausible guess.

## Workflow
1. **Extract claims.** List every checkable unit in the draft: facts, numbers, dates, names, quotes, citations, legal statements, causal or comparative claims. One row per claim with its location (section or slide).
2. **Rank by risk.** High: health or safety, law and policy, numbers that drive a decision, anything about a named person or organisation, citations. Verify all high-risk claims; sample the rest.
3. **Verify each claim with external evidence, by type:**
   - Citation: run `python3 <this skill's base dir>/scripts/verify_refs.py refs.txt` (txt, md, bib or json). Then open each cited source (get open-access full text with research-methods-kit `fulltext-retrieval`; closed papers are marked unread, not assumed) and confirm it says what the draft says it says; a real paper cited for something it does not report is still a wrong citation.
   - Number: trace to the source file, table or analysis output; recompute with code when it is derived. No source means [TBD].
   - Legal or policy statement: fetch the official text and quote the needed điều/khoản (`vn-legal-policy-research`); secondary sites and search snippets are discovery only.
   - Fact from documents the user gave: extract the supporting quote word for word; no quote, no claim.
   - General fact: two independent, reliable sources found now; for anything that may have changed, check the date.
4. **Answer verification questions independently.** For each high-risk claim write a question ("Nghị định nào quy định X, điều mấy?") and answer it from fresh retrieval without looking at the draft's wording. Compare with the draft.
5. **Consistency check where no source exists.** If a high-stakes statement cannot be sourced, ask the same question several times in separate calls; if the meanings disagree, treat the claim as unreliable (the idea behind semantic entropy) and remove or mark it.
6. **Decide per claim:** supported (keep, add citation), partly supported (narrow the wording to what the source says), contradicted (fix), unverifiable (remove, or keep as [TBD] with what is needed to confirm). Never soften an unsupported claim into a hedge that still implies it.
7. **Report** a table: claim, location, verdict, evidence (link, file and line, quote), action taken. Then deliver the revised text. State plainly what could not be verified.

## verify_refs.py verdicts
VERIFIED, RESOLVES (id exists, no title to compare), FOUND_BY_TITLE, PARTIAL (check by hand), ID_MISMATCH (id points to another work), NOT_FOUND. A DOI, PMID or arXiv id that does not resolve is never accepted: with only a loose title match it is NOT_FOUND, and a title match in a different year is flagged. UNCHECKED means a lookup failed (network, timeout, rate limit, server error), so a negative result is not trusted: rerun, and never call such a reference fake. The exit code is 1 for ID_MISMATCH, NOT_FOUND and any PARTIAL with a dead identifier, otherwise 2 if any UNCHECKED. NOT_FOUND is not proof of fabrication: Vietnamese journals, theses, reports and books are often missing from Crossref, PubMed and OpenAlex; check the journal site or VJOL before deciding. Tested on 2026-11-23 with 6 real references (all VERIFIED), 2 invented ones (NOT_FOUND), 1 real DOI attached to a wrong title (ID_MISMATCH) and 2 articles from Tạp chí Y học Việt Nam (VERIFIED, FOUND_BY_TITLE). Retested on 2026-11-25 with the network cut: a real reference is UNCHECKED (exit 2), not NOT_FOUND. A reference written only as author, journal, year and id (common in Vietnamese drafts: "Wakefield và cộng sự. Lancet. 1998. doi:...") gives RESOLVES: the id exists but nothing confirms it is the work the draft means, so compare the found title the script prints with what the draft claims, and add the title to the list for a VERIFIED check. Retraction and correction notices are printed under every verdict that found a record, ID_MISMATCH included (fixed 2026-11-27 after a trial where a title-less Wakefield entry lost its retraction notice).

Notices: under each verdict the script lists retractions, expressions of concern, corrections and withdrawals that Crossref links to the work ("updated-by", which includes Retraction Watch data since 2023), deduplicated; a retraction or expression of concern sets exit code 1. A reference can be VERIFIED (it exists) and still unsafe to cite: say so in the review and cite the correction or retraction notice where relevant. Tested on 2026-11-25: Wakefield 1998 (correction 2004, retraction 2010), Mehra NEJM 2020 (expression of concern, retraction), Mehra Lancet 2020 found by title (expression of concern, retraction, corrections), PRISMA 2020 (no notice).

## Limits
Catches fabricated and mismatched references and unsourced claims; cannot prove that a source is correct, only that the draft matches it. For independent review of a whole deliverable, use a separate agent or reviewer that did not write it, with a checklist and evidence, not a score.
