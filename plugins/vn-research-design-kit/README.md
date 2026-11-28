# vn-research-design-kit

Twelve skills, instructions in English (token-lean), output in Vietnamese unless asked otherwise.

| Skill | Use for |
|---|---|
| research-manuscript-orchestrator | Paper, thesis chapter or report from idea notes + data log (outline, verified literature, sections, figures, scored revision) |
| van-khoa-hoc-tieng-viet-tu-nhien | Natural Vietnamese scientific prose, numbers and citations preserved |
| humanizer-vi | De-AI emails, pitch scripts, posts, READMEs (VI/EN) |
| slide-template-adapter | Pour content into a real Slidesgo/Canva/PPTX template; embedded-font checks; Morph; regression QA. Scripts in `skills/slide-template-adapter/scripts/` |
| slide-infographic-vi | Data-dense HTML slides captured to PNG, or editing numbers in an existing PPTX |
| phan-bien-doc-lap-slide | Independent review of a deck built in another thread |
| video-script-storyboard-vi | Video scripts, storyboards, voiceover, SRT captions and the render plan; `storyboard.py` checks timing, readability and sources |
| scientific-visual-design | Posters, open-license scientific illustration, attribution |
| prompt-engineering | Prompts, evaluation, prompt language for Vietnamese tasks, writing SKILL.md files |
| ponytail-vi | Minimal-change coding, review/audit, keep/discard experiment loop |
| vn-legal-policy-research | Laws, decrees, circulars, Bộ Y tế guidance: official sources, validity/amendment check, correct viện dẫn and references |
| vn-document-format | Official format: Nghị định 30/2020 (administrative), Nghị định 78/2025 (normative), institution guidelines; `check_nd30.py` verifies .docx |
| vn-output-hygiene | Removes em/en dashes, arrows, inline bullets, middle dots, ellipsis glyphs, emoji and stray markdown from deliverables; `check_ai_chars.py` verifies |
| session-handoff | Run by name: handoff document for a fresh session or another tool, checked by a fresh-context reader |
| which-skill | Run by name: router that says which skill or flow fits a task across the five kits |
| claim-verification | Extracts claims, numbers, citations and legal statements and verifies each with external evidence (CoVe-style independent questions); verify_refs.py checks references exist and match DOI, PMID or arXiv id |

Default visual identity: the house palette in `skills/scientific-visual-design/references/house-palette.md`.

Works well with these plugins, if installed: Product Management (product brainstorming, specs), Design (critique, UX copy, accessibility), Canva, Figma, PubMed, bioRxiv, Clinical Trials.

Design sources: PaperOrchestra (arXiv:2604.05018), STORM (NAACL 2024), data-to-paper (NEJM AI 2024), karpathy/autoresearch, karpathy/llm-council, anthropics/skills best practices.

## House rules (always on)
`HOUSE-RULES.md` is injected at every session start, and a hook checks every written .md/.txt/.html/.docx/.pptx for AI glyphs:
1. No AI-typical glyphs in chat or files.
2. Standard formats first (Nghị định 30/2020 for administrative documents, Nghị định 78/2025 for normative ones, institution guidelines for academic work).
3. Vietnamese law/policy claims (health, data, AI, cybersecurity, digital tech) are looked up now and cited with số hiệu and điều/khoản; a verified starting list is in `skills/vn-legal-policy-research/references/vn-law-registry.md`.
4. Every number has a source or [TBD].
If your app does not run plugin hooks, the same rules are written into each skill.
