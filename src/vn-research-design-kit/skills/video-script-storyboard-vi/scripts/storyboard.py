#!/usr/bin/env python3
"""Check a video storyboard and write SRT captions from its voiceover (standard library only).

  python3 storyboard.py check storyboard.json      exit 1 on any FAIL
  python3 storyboard.py srt storyboard.json --out captions.srt [--max-chars 42]

storyboard.json
{
  "title": "Tăng huyết áp: đo đúng tại nhà",
  "width": 1920, "height": 1080, "fps": 30,
  "wps": 3.1,              # voiceover words (space-separated, so Vietnamese syllables) per second,
                           # MEASURED by timing a read-aloud of the script; no default on purpose
  "target_seconds": 60,
  "shots": [
    {"id": "s1", "seconds": 6, "visual": "close-up: cuff on the left arm, sitting",
     "voiceover": "Đo huyết áp sai cách cho số cao hơn thật.",
     "on_screen_text": "Ngồi nghỉ 5 phút trước khi đo", "text_px": 64,
     "sources": ["guideline.pdf p.12"]}
  ]
}

Checks per shot: id unique, seconds > 0, a visual described; voiceover fits (words / wps <= seconds);
on-screen text readable (0.5 s + 0.3 s per word <= seconds) and large enough (text_px >= 2.6% of the
short side: 28 px at 1080p); any digit in voiceover or on-screen text needs a non-empty "sources".
Whole video: total seconds within 10% of target_seconds (WARN). The reading-time and size floors
follow the spec reference of heygen-com/hyperframes (Apache-2.0); no code copied.
SRT: one cue per sentence (split further at commas when longer than --max-chars), timed in
proportion to word count inside its shot.
"""
import sys as _sys
for _s in (_sys.stdout, _sys.stderr):
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="replace")
import argparse, json, pathlib, re, sys

READ_BASE, READ_PER_WORD, TEXT_FLOOR = 0.5, 0.3, 0.026


def words(t):
    return len((t or "").split())


def load(path):
    try:
        sb = json.loads(pathlib.Path(path).read_text(encoding="utf-8"))
        shots = sb["shots"]
        if not isinstance(shots, list) or not shots:
            raise ValueError("shots must be a non-empty list")
        return sb
    except (OSError, ValueError, KeyError, TypeError) as e:
        sys.exit(f"bad storyboard: {e}")


def check(sb):
    out, fails = [], 0
    def rep(level, msg):
        nonlocal fails
        fails += level == "FAIL"
        out.append(f"{level} {msg}")
    wps = sb.get("wps")
    if not isinstance(wps, (int, float)) or wps <= 0:
        rep("FAIL", "wps missing: time a read-aloud of the script and set words per second")
        wps = None
    w, h = sb.get("width", 1920), sb.get("height", 1080)
    floor = TEXT_FLOOR * min(w, h)
    seen, total = set(), 0.0
    for i, s in enumerate(sb["shots"], 1):
        sid = s.get("id") or f"#{i}"
        if sid in seen:
            rep("FAIL", f"{sid}: duplicate id")
        seen.add(sid)
        sec = s.get("seconds")
        if not isinstance(sec, (int, float)) or sec <= 0:
            rep("FAIL", f"{sid}: seconds must be positive")
            continue
        total += sec
        if not (s.get("visual") or "").strip():
            rep("FAIL", f"{sid}: no visual described")
        vo, ost = s.get("voiceover", ""), s.get("on_screen_text", "")
        if wps and vo:
            need = words(vo) / wps
            if need > sec + 1e-9:
                rep("FAIL", f"{sid}: voiceover needs {need:.1f} s at {wps:g} words/s, shot is {sec:g} s (cut words or lengthen)")
        if ost:
            need = READ_BASE + READ_PER_WORD * words(ost)
            if need > sec + 1e-9:
                rep("FAIL", f"{sid}: on-screen text needs {need:.1f} s to read ({words(ost)} words), shot is {sec:g} s")
            px = s.get("text_px")
            if px is None:
                rep("WARN", f"{sid}: text_px not set; must be at least {floor:.0f} px")
            elif px < floor:
                rep("FAIL", f"{sid}: text {px} px below {floor:.0f} px (2.6% of the short side); cut words, never shrink type")
        if re.search(r"\d", vo + " " + ost) and not s.get("sources"):
            rep("FAIL", f"{sid}: states a number but has no sources")
    tgt = sb.get("target_seconds")
    if tgt:
        if abs(total - tgt) > 0.1 * tgt:
            rep("WARN", f"total {total:g} s vs target {tgt:g} s (more than 10% off)")
    out.append(f"{len(sb['shots'])} shots, {total:g} s" + (f" (target {tgt:g} s)" if tgt else ""))
    return out, fails


def ts(t):
    ms = int(round(t * 1000))
    return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"


def chunks(text, max_chars):
    parts = [p.strip() for p in re.split(r"(?<=[.!?])\s+", text.strip()) if p.strip()]
    res = []
    for p in parts:
        if len(p) <= max_chars:
            res.append(p)
            continue
        cur = ""
        for piece in re.split(r"(?<=,)\s+", p):
            if cur and len(cur) + 1 + len(piece) > max_chars:
                res.append(cur)
                cur = piece
            else:
                cur = (cur + " " + piece).strip()
        if cur:
            res.append(cur)
    return res


def srt(sb, max_chars=42):
    cues, start = [], 0.0
    for s in sb["shots"]:
        sec = float(s.get("seconds") or 0)
        parts = chunks(s.get("voiceover", ""), max_chars)
        n = sum(words(p) for p in parts)
        t = start
        for p in parts:
            d = sec * words(p) / n if n else 0
            cues.append((t, t + d, p))
            t += d
        start += sec
    return "\n".join(f"{i}\n{ts(a)} --> {ts(b)}\n{txt}\n" for i, (a, b, txt) in enumerate(cues, 1))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["check", "srt"])
    ap.add_argument("storyboard")
    ap.add_argument("--out")
    ap.add_argument("--max-chars", type=int, default=42)
    a = ap.parse_args()
    sb = load(a.storyboard)
    if a.cmd == "check":
        lines, fails = check(sb)
        print("\n".join(lines))
        print("clean" if not fails else f"{fails} FAIL")
        sys.exit(1 if fails else 0)
    text = srt(sb, a.max_chars)
    if a.out:
        pathlib.Path(a.out).write_text(text, encoding="utf-8")
        print(f"wrote {a.out}")
    else:
        print(text)


if __name__ == "__main__":
    main()
