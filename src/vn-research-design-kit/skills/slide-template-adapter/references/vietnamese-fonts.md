# Vietnamese font substitutes and file-wide swap (moved from SKILL.md §3 in kit 0.6.1)

Substitutes (checked `vietnamese` subset on google/fonts, 11/2026):

| Template font lacking Vietnamese | Character | Replace with |
|---|---|---|
| Poppins, Outfit, Jost | geometric sans | Be Vietnam Pro, Montserrat, Lexend, League Spartan |
| DM Sans, Figtree, Sora, Urbanist, Albert Sans, Red Hat Display, Karla | clean grotesk | Plus Jakarta Sans, Manrope, Inter, Hanken Grotesk, Work Sans, Public Sans |
| Rubik, Fredoka | rounded, friendly | Nunito, Quicksand, Baloo 2 |
| Bebas Neue, Archivo Black | heavy / condensed display | Oswald, Anton, Big Shoulders Display, Archivo (900) |
| Syne, Righteous, Orbitron | quirky / tech display | Space Grotesk, Unbounded, Chakra Petch, Tektur |
| Abril Fatface, Bodoni Moda, Libre Baskerville | high-contrast serif | Playfair Display, Fraunces, Lora, Spectral |
| Cinzel | classic caps serif | Cormorant |
| Caveat, Comic Neue | handwriting | Patrick Hand, Mali, Itim; script: Dancing Script |
| Atkinson Hyperlegible | legibility | Lexend, Source Sans 3 |

Swap fonts file-wide (theme + slides + layouts + masters), all other formatting untouched:
```bash
python3 -c "import sys,zipfile; zipfile.ZipFile(sys.argv[1]).extractall('work/unpacked')" work/template.pptx
python3 - <<'EOF'
import pathlib
swap = {"Poppins": "Be Vietnam Pro", "Bebas Neue": "Oswald"}   # chỉnh theo kết quả kiểm kê
for p in pathlib.Path("work/unpacked/ppt").rglob("*.xml"):
    if p.name == "presentation.xml": continue   # KHÔNG đổi tên trong <p:embeddedFontLst> (xem 3b)
    t = o = p.read_text("utf8")
    for a, b in swap.items():
        t = t.replace(f'typeface="{a}"', f'typeface="{b}"')
    if t != o: p.write_text(t, "utf8")
EOF
```
