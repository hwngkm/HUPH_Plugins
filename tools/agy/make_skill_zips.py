#!/usr/bin/env python3
"""Make one ZIP per skill for upload to claude.ai (Customize > Skills > Upload a skill).

  python make_skill_zips.py [--out skill-zips] [--kits KIT [KIT ...]]

Reads plugins/<kit>/skills/<skill>/ (repo) or unpacked/<kit>/skills/<skill>/ (zip) next to this file and writes <out>/<kit>/<skill>.zip, each holding
the folder <skill>/ with SKILL.md at its top. Skips __pycache__ and .DS_Store. Uses only the standard library.
Prints, per skill, the other skills it uses (sibling paths ../<skill>/ or "Skill tool with `<skill>`"):
upload those too, or that part of the skill will not work.
"""
import argparse, pathlib, re, sys, zipfile

HERE = pathlib.Path(__file__).resolve().parent


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", default=str(HERE / "skill-zips"))
    ap.add_argument("--kits", nargs="*", help="kit names (default: all in unpacked/)")
    a = ap.parse_args()
    unpacked = HERE / "plugins" if (HERE / "plugins").is_dir() else HERE / "unpacked"
    if not unpacked.is_dir():
        sys.exit(f"Missing {unpacked}")
    kits = a.kits or sorted(p.name for p in unpacked.iterdir() if p.is_dir())
    out = pathlib.Path(a.out)
    n, needs = 0, []
    for k in kits:
        skills = unpacked / k / "skills"
        if not skills.is_dir():
            sys.exit(f"Unknown kit {k}")
        (out / k).mkdir(parents=True, exist_ok=True)
        for s in sorted(p for p in skills.iterdir() if (p / "SKILL.md").is_file()):
            with zipfile.ZipFile(out / k / f"{s.name}.zip", "w", zipfile.ZIP_DEFLATED) as z:
                for f in sorted(s.rglob("*")):
                    if f.is_file() and "__pycache__" not in f.parts and f.name != ".DS_Store":
                        z.write(f, (pathlib.Path(s.name) / f.relative_to(s)).as_posix())
            n += 1
            text = (s / "SKILL.md").read_text(encoding="utf-8")
            deps = set(re.findall(r"\.\./([a-z0-9][a-z0-9-]*)/", text)) | set(re.findall(r"Skill tool with `([a-z0-9-]+)`", text))
            deps.discard(s.name)
            if deps:
                needs.append(f"{k}/{s.name}: also upload " + ", ".join(sorted(deps)))
    print(f"{n} skill zips in {out}")
    for line in needs:
        print(line)


if __name__ == "__main__":
    main()
