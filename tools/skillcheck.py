#!/usr/bin/env python3
"""Check skill folders against the Agent Skills specification (agentskills.io/specification).

  python3 skillcheck.py <kit-or-skills-dir> [...]   exit 1 if any skill fails

Rules: SKILL.md with YAML front matter; only the fields name, description, license, allowed-tools,
metadata, compatibility, plus the client extensions disable-model-invocation (boolean, Claude Code) and
argument-hint (string); no duplicate keys; name lowercase letters, digits and single hyphens, no leading or trailing
hyphen, at most 64 characters, equal to the folder name; description non-empty, at most 1024
characters; compatibility at most 500 characters. A user-invoked skill (disable-model-invocation: true) also has
agents/openai.yaml with policy.allow_implicit_invocation false (Codex), and the reverse. Written for this build after reading the rules
in the reference validator skills-ref (github.com/anthropics/agentskills, Apache-2.0) and the invocation
convention of mattpocock/skills (MIT); no code copied.
"""
import pathlib, sys, unicodedata

import yaml

FIELDS = {"name", "description", "license", "allowed-tools", "metadata", "compatibility"}
EXTENSIONS = {"disable-model-invocation": bool, "argument-hint": str}


class UniqueKeyLoader(yaml.SafeLoader):
    pass


def _no_duplicates(loader, node, deep=False):
    keys = [loader.construct_object(k, deep=deep) for k, _ in node.value]
    dup = {k for k in keys if keys.count(k) > 1}
    if dup:
        raise ValueError("duplicate front matter keys: " + ", ".join(sorted(map(str, dup))))
    return yaml.SafeLoader.construct_mapping(loader, node, deep)


UniqueKeyLoader.add_constructor(yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG, _no_duplicates)


def front_matter(text):
    if not text.startswith("---"):
        raise ValueError("SKILL.md must start with a YAML front matter block")
    parts = text.split("---", 2)
    if len(parts) < 3:
        raise ValueError("front matter block is not closed")
    fm = yaml.load(parts[1], Loader=UniqueKeyLoader)
    if not isinstance(fm, dict):
        raise ValueError("front matter is not a mapping")
    return fm


def check_skill(folder):
    md = folder / "SKILL.md"
    if not md.is_file():
        return ["missing SKILL.md"]
    try:
        fm = front_matter(md.read_text(encoding="utf-8"))
    except (ValueError, yaml.YAMLError) as e:
        return [str(e)]
    errs = []
    extra = set(fm) - FIELDS - set(EXTENSIONS)
    if extra:
        errs.append("unexpected front matter fields: " + ", ".join(sorted(extra)))
    for k, t in EXTENSIONS.items():
        if k in fm and not isinstance(fm[k], t):
            errs.append(f"{k} must be {t.__name__}")
    user_invoked = fm.get("disable-model-invocation") is True
    oa = folder / "agents" / "openai.yaml"
    codex_off = False
    if oa.is_file():
        try:
            codex_off = (yaml.safe_load(oa.read_text(encoding="utf-8")) or {}).get("policy", {}).get("allow_implicit_invocation") is False
        except yaml.YAMLError as e:
            errs.append(f"agents/openai.yaml: {e}")
    if user_invoked != codex_off:
        errs.append("disable-model-invocation and agents/openai.yaml policy.allow_implicit_invocation disagree")
    name = fm.get("name")
    if not isinstance(name, str) or not name.strip():
        errs.append("name missing or empty")
    else:
        n = unicodedata.normalize("NFKC", name.strip())
        if len(n) > 64:
            errs.append(f"name longer than 64 characters ({len(n)})")
        if n != n.lower() or n.startswith("-") or n.endswith("-") or "--" in n or not all(c.isalnum() or c == "-" for c in n):
            errs.append(f"name {n!r} must be lowercase letters, digits and single inner hyphens")
        if unicodedata.normalize("NFKC", folder.name) != n:
            errs.append(f"folder {folder.name!r} differs from name {n!r}")
    desc = fm.get("description")
    if not isinstance(desc, str) or not desc.strip():
        errs.append("description missing or empty")
    elif len(desc) > 1024:
        errs.append(f"description longer than 1024 characters ({len(desc)})")
    comp = fm.get("compatibility")
    if comp is not None and (not isinstance(comp, str) or len(comp) > 500):
        errs.append("compatibility must be a string of at most 500 characters")
    return errs


def skill_dirs(root):
    root = pathlib.Path(root)
    if (root / "SKILL.md").is_file():
        return [root]
    base = root / "skills" if (root / "skills").is_dir() else root
    return sorted(p for p in base.iterdir() if p.is_dir())


def main(argv):
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__)
        return 0
    bad = 0
    for root in argv:
        for d in skill_dirs(root):
            for e in check_skill(d):
                print(f"{d}: {e}")
                bad += 1
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
