---
name: vn-output-hygiene
description: Removes AI-typical characters and leftovers (em/en dashes, arrows, decorative bullets and middle dots, ellipsis glyphs, emoji, stray markdown) from final Vietnamese or English deliverables and verifies with a script. Use before delivering any document, slide text, poster, email or post, or when asked "bỏ ký tự AI", "bỏ dấu gạch dài".
---

# Output hygiene

Final deliverables contain no AI-typical glyphs unless the user's own sample or a formal standard uses them. This skill is the last step of every writing, slide and document skill in this plugin.

## Replace, don't delete
| Found | Replace with |
|---|---|
| — – as a joiner | full stop, comma, colon, parentheses, or rewrite the sentence |
| – in number ranges (13–14) | plain hyphen: 13-14 |
| → ⇒ ➜ | words: "dẫn đến", "thành", "sau đó"; in a diagram, a real drawn arrow |
| • · used inline as separators | commas, line breaks, or a real list |
| … glyph | "..." only if an ellipsis is truly needed; otherwise finish the sentence |
| emoji, ✓ ★ ✨ | words, or a real icon from the design's icon set |
| leftover `**bold**`, `## heading` in non-markdown output | real formatting of the target format, or plain text |

Keep:
- Plain hyphen "-", including the official motto "Độc lập - Tự do - Hạnh phúc" (Nghị định 30/2020/NĐ-CP writes it with " - ").
- Curly quotes “ ” where the target uses them (Vietnamese administrative and legal texts do); flag them only with `--curly` when the target wants straight quotes.
- Characters inside code, commands, URLs, quoted source text, proper names, and anything the user's writing sample uses.
- Real list bullets created by the format (Word/PowerPoint list styles), not typed "•".

## Verify (mandatory before delivery)
```bash
python3 <this skill's base dir>/scripts/check_ai_chars.py OUT.docx|OUT.pptx|OUT.md|OUT.html|OUT.txt [--curly] [--allow "…"]
```
Exit 0 and "clean" = pass. Fix each flagged line, re-run. Report "đã kiểm ký tự: sạch" or list what was intentionally kept and why.

Scope: this checks files. Chat replies are governed by the user's saved preferences; if they want the same rule in chat, they should save it as a preference.
