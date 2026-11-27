#!/usr/bin/env python3
"""Detect and repair Vietnamese text extracted from PDFs set in legacy 8-bit fonts.

TCVN3 (ABC, .VnTime) and VNI (VNI-Times) fonts store Vietnamese letters at Latin-1 code points, so text
extraction returns strings such as "ViÖn khoa häc vµ c«ng nghÖ" (TCVN3) or "Vieän khoa hoïc" (VNI).
This module maps them back to Unicode NFC using the code table in ../data/vn_legacy_encodings.json
(vietunicode.sourceforge.net/charset) and keeps a conversion only when it raises the share of valid
Vietnamese words. Fonts that map Vietnamese letters to plain ASCII ("T~p chi Khoa hQc") lose the marks
and cannot be repaired here: those pages need OCR.

Usage: vn_legacy.py FILE.txt   (prints detected encoding, quality before and after, writes FILE.fixed.txt)
"""
# Windows: pipes default to the ANSI code page; force UTF-8 so Vietnamese output never crashes
import sys as _sys
for _s in (_sys.stdout, _sys.stderr):
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="replace")
import json
import os
import re
import sys
import unicodedata

_T = json.load(open(os.path.join(os.path.dirname(__file__), "..", "data", "vn_legacy_encodings.json"), encoding="utf-8"))
VN_UPPER_LOWER = {u for u, _ in _T["tcvn3"]} | {u.lower() for u, _ in _T["tcvn3"]}
VN_LETTERS = set("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ") | VN_UPPER_LOWER


def _chars(b):
    """Characters a PDF extractor may return for one legacy byte: cp1252 and Latin-1 readings, plus
    look-alikes seen in practice (micro sign as Greek mu, soft hyphen as minus sign)."""
    out = {chr(b)}
    try:
        out.add(bytes([b]).decode("cp1252"))
    except UnicodeDecodeError:
        pass
    extra = {0xB5: "μ", 0xAD: "−"}
    if b in extra:
        out.add(extra[b])
    return out


def _build(name):
    m = {}
    for u, hx in _T[name]:
        bs = bytes.fromhex(hx)
        seqs = [""]
        for b in bs:
            seqs = [s + c for s in seqs for c in (_chars(b) if b >= 0x80 else {chr(b)})]
        for s in seqs:
            if any(ord(c) >= 0x80 for c in s) and s not in m:
                m[s] = u
    return m


MAPS = {"tcvn3": _build("tcvn3"), "vni": _build("vni")}


def convert(text, name):
    m = MAPS[name]
    keys = sorted(m, key=len, reverse=True)
    rx = re.compile("|".join(re.escape(k) for k in keys))
    return unicodedata.normalize("NFC", rx.sub(lambda x: m[x.group(0)], text))


TONES = {"\u0300", "\u0301", "\u0303", "\u0309", "\u0323"}  # grave, acute, tilde, hook, dot below
_INIT = r"(?:ngh|ng|gh|gi|kh|nh|ph|th|tr|ch|qu|[bcdđghklmnpqrstvx])?"
_NUC = ("a ă â e ê i o ô ơ u ư y ai ao au ay âu ây eo êu ia iê iu oa oă oe oi ôi ơi ua uâ uê ui uô uơ uy ưa ưi ươ ưu "
        "ya yê oai oao oay oeo uây uôi uya uyê ươi ươu iêu yêu").split()
_FIN = r"(?:ch|ng|nh|[cmnpt])?"
_SYL = re.compile("^" + _INIT + "(?:" + "|".join(sorted(_NUC, key=len, reverse=True)) + ")" + _FIN + "$")


def is_syllable(w):
    """True if w is a well-formed Vietnamese syllable: one tone mark at most and a valid
    initial + vowel nucleus + final pattern (a rule check, not a dictionary)."""
    d = unicodedata.normalize("NFD", w.lower())
    if sum(1 for c in d if c in TONES) > 1:
        return False
    base = unicodedata.normalize("NFC", "".join(c for c in d if c not in TONES))
    return bool(_SYL.match(base))


def syllable_score(text):
    """Share of tokens with Vietnamese marks that are well-formed syllables (None if there are none)."""
    words = [re.sub(r"^[\W\d_]+|[\W\d_]+$", "", w) for w in text.split()]
    marked = [w for w in words if w and any(ord(c) >= 0x80 for c in w)]
    if len(marked) < 20:
        return None  # too few marked words to judge (e.g. an English paper)
    return round(sum(1 for w in marked if is_syllable(w)) / len(marked), 3)


_UNMARKED_VI = set("va cua cac nhung trong duoc nghien cuu tap chi khoa hoc voi cho la mot co khong nay theo tai nam benh nhan ket qua".split())


def looks_stripped(text):
    """True when text reads as Vietnamese with its marks lost (e.g. a poor OCR layer or an ASCII-mapped
    font): many unmarked Vietnamese function words, few words with Vietnamese marks."""
    words = [re.sub(r"[\W\d_]+", "", w).lower() for w in text.split()]
    words = [w for w in words if w]
    if len(words) < 100:
        return False
    unmarked = sum(1 for w in words if w in _UNMARKED_VI) / len(words)
    marked = sum(1 for w in words if any(c in VN_UPPER_LOWER for c in w)) / len(words)
    return unmarked > 0.04 and marked < 0.10


def quality(text):
    """(share of word tokens made only of Vietnamese or ASCII letters, share carrying Vietnamese marks)."""
    words = [re.sub(r"^[\W\d_]+|[\W\d_]+$", "", w) for w in text.split()]
    words = [w for w in words if w and not w.isdigit() and any(c.isalpha() for c in w)]
    if not words:
        return 0.0, 0.0
    ok = sum(1 for w in words if all(c in VN_LETTERS or c in "'-" for c in w))
    vi = sum(1 for w in words if any(c in VN_UPPER_LOWER for c in w))
    return round(ok / len(words), 3), round(vi / len(words), 3)


def _score(t):
    q, _ = quality(t)
    s = syllable_score(t)
    return q * (s if s is not None else 1.0)


def page_text(page):
    """Text of a PyMuPDF page. Some PDFs draw spaces as positioned gaps or unmapped glyphs, so plain
    extraction runs words together (PHÁTTRIỂNKỸTHUẬT); then rebuild lines from the word boxes."""
    t = page.get_text()
    letters = sum(c.isalpha() for c in t)
    if letters < 200 or t.count(" ") / letters >= 0.08:
        return t
    lines, key = [], None
    for w in page.get_text("words"):
        k = (w[5], w[6])
        if k != key:
            lines.append([])
            key = k
        lines[-1].append(w[4].replace("\ufffd", " ").strip())
    return "\n".join(" ".join(x for x in ln if x) for ln in lines)


_OI = str.maketrans({"Ƣ": "Ư", "ƣ": "ư"})  # Ƣ ƣ (Latin OI, never Vietnamese) shown for Ư ư by some PDF fonts
_UPWORD = re.compile(r"\b\w*[A-ZĐĂÂÊÔƠƯÀ-Ỹ]\w*\b")


def _fix_caps(text):
    """TCVN3 headings use a separate upper-case font (.VnTimeH) with the same byte codes, so converted
    upper-case words come out with lower-case toned vowels (ĐộNG). Upper-case those letters when the
    rest of the word is upper case."""
    def up(m):
        w = m.group(0)
        letters = [c for c in w if c.isalpha()]
        lower = [c for c in letters if c.islower()]
        if len(letters) >= 2 and sum(c.isupper() for c in letters) >= 2 and lower and \
                all(unicodedata.normalize("NFD", c)[0] in "aeiouy" and c not in "aeiouy" for c in lower):
            return w.upper()
        return w
    return _UPWORD.sub(up, text)


def repair(text, min_gain=0.05):
    """Try TCVN3 and VNI readings; keep the one whose words are valid Vietnamese letters AND well-formed
    syllables. Return (text, encoding_used or 'unicode', score_before, score_after)."""
    text = text.translate(_OI)
    q0 = _score(text)
    best = (text, "unicode", q0)
    for name in ("tcvn3", "vni"):
        t = convert(text, name)
        q = _score(t)
        if q > best[2] + min_gain:
            best = (_fix_caps(t) if name == "tcvn3" else t, name, q)
    return best[0], best[1], round(q0, 3), round(best[2], 3)


if __name__ == "__main__":
    if len(sys.argv) < 2 or sys.argv[1] in ("-h", "--help"):
        print(__doc__)
        sys.exit(0 if sys.argv[1:2] in (["-h"], ["--help"]) else 2)
    src = open(sys.argv[1], encoding="utf-8").read()
    t, enc, q0, q1 = repair(src)
    out = re.sub(r"\.txt$", "", sys.argv[1]) + ".fixed.txt"
    open(out, "w", encoding="utf-8").write(t)
    print("encoding: %s | valid words before %.3f, after %.3f | %s" % (enc, q0, q1, out))
