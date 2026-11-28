#!/usr/bin/env python3
"""Build the team bundle from the plugin sources.

  python3 tools/build_team_bundle.py [--date YYYY-MM-DD] [--no-sync]

Repo layout: src/ (sources of the 5 kits), tools/ (this script and helpers),
plugins/ (built kits, the marketplace serves these), dist/ (zip for people without git, not committed).

Steps: copy the 5 kits into a fresh build folder; replace check-mark emoji (fixglyphs.py); then gate: plugin.json name/version/description,
SKILL.md front matter (PyYAML, name = folder, description <= 1024 bytes), every script compiles and
answers --help, `claude plugin validate` on each kit, offline script tests (run_tests.py), no personal details (check_personal.py). Writes one .plugin per kit,
HUONG-DAN-CAI-DAT.md and a zip. Stops on the first failed gate.
"""
import argparse, datetime, hashlib, json, os, pathlib, py_compile, re, shutil, subprocess, sys, zipfile

WORK = pathlib.Path(__file__).resolve().parent
REPO = WORK.parent
SRC = REPO / "src"
BUILD = REPO / ".build"
MARKET = "vn-agent-kits"
SHARED = ["research-methods-kit", "eng-product-kit", "architecture-design-kit", "ai-leadership-governance-kit"]


def tree_hash(root):
    h = hashlib.sha256()
    for f in sorted(p for p in root.rglob("*") if p.is_file()):
        h.update(f.relative_to(root).as_posix().encode() + b"\0" + f.read_bytes() + b"\0")
    return h.hexdigest()


def fail(msg):
    sys.exit("BUILD STOPPED: " + msg)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", default=str(REPO / "dist"))
    ap.add_argument("--no-sync", action="store_true", help="do not replace plugins/, marketplace.json and release-manifest.json")
    ap.add_argument("--date", default=datetime.date.today().isoformat())
    a = ap.parse_args()
    import yaml
    shutil.rmtree(BUILD, ignore_errors=True)
    BUILD.mkdir(parents=True)
    for k in SHARED:
        shutil.copytree(SRC / k, BUILD / k)
    shutil.copytree(SRC / "vn-research-design-kit", BUILD / "vn-research-design-kit")
    for p in BUILD.rglob("__pycache__"):
        shutil.rmtree(p, ignore_errors=True)
    subprocess.run([sys.executable, str(WORK / "fixglyphs.py"), str(BUILD)], check=True, capture_output=True)
    pal = BUILD / "vn-research-design-kit/skills/scientific-visual-design/references/house-palette.md"
    if not pal.exists():
        shutil.copy(WORK / "house-palette.md", pal)
    # third-party licences travel with each skill, so skill-only installs and per-skill zips keep them
    for k in SHARED + ["vn-research-design-kit"]:
        for lic in sorted((BUILD / k / "licenses").glob("*")) if (BUILD / k / "licenses").is_dir() else []:
            skill, _, rest = lic.name.partition(".")
            if (BUILD / k / "skills" / skill).is_dir() and rest:
                shutil.copy(lic, BUILD / k / "skills" / skill / rest)

    # gates
    kits = SHARED + ["vn-research-design-kit"]
    versions = {}
    for k in kits:
        m = json.load(open(BUILD / k / ".claude-plugin/plugin.json"))
        if m["name"] != k or len(m["description"]) > 500 or not re.fullmatch(r"\d+\.\d+\.\d+", m["version"]):
            fail(f"plugin.json of {k}")
        versions[k] = m["version"]
        for sk in (BUILD / k / "skills").glob("*/SKILL.md"):
            fm = yaml.safe_load(sk.read_text(encoding="utf-8").split("---")[1])
            if fm["name"] != sk.parent.name or len(fm["description"].encode()) > 1024:
                fail(f"front matter of {sk}")
        for py in (BUILD / k / "skills").glob("*/scripts/*.py"):
            py_compile.compile(str(py), doraise=True)
            r = subprocess.run([sys.executable, str(py), "--help"], capture_output=True, text=True, timeout=60)
            if r.returncode not in (0, 2) or "Traceback" in r.stderr:
                fail(f"{py} --help")
        r = subprocess.run(["claude", "plugin", "validate", str(BUILD / k)], capture_output=True, text=True, timeout=180)
        if "Validation passed" not in r.stdout + r.stderr:
            fail(f"claude plugin validate {k}: {(r.stdout + r.stderr)[-300:]}")
    # Agent Skills spec check (skillcheck.py) and skill names unique across kits (clients list them flat)
    # house rule 6: no AI credited as author, co-author or contributor anywhere in the sources
    r = subprocess.run([sys.executable, str(REPO / "tools" / "check_attribution.py")], capture_output=True, text=True)
    if r.returncode != 0:
        fail("AI credit found (house rule 6):\n" + r.stdout[-1500:])
    r = subprocess.run([sys.executable, str(WORK / "skillcheck.py")] + [str(BUILD / k) for k in kits], capture_output=True, text=True)
    if r.returncode:
        fail("Agent Skills check:\n" + r.stdout[-1500:])
    # offline tests of the skill scripts; every skill with scripts/ has tests or is listed in tests/PENDING.txt
    r = subprocess.run([sys.executable, str(WORK / "run_tests.py")], capture_output=True, text=True)
    if r.returncode:
        fail("script tests:\n" + (r.stdout + r.stderr)[-1500:])
    # reminder only: law registry rows not re-checked for 90 days
    r = subprocess.run([sys.executable, str(WORK / "check_registry_age.py")], capture_output=True, text=True)
    if r.stdout.strip() != "clean":
        print("NOTE " + r.stdout.strip())
    seen, budget, user_invoked = {}, {}, []
    for k in kits:
        for sk in (BUILD / k / "skills").glob("*/SKILL.md"):
            n = sk.parent.name
            if n in seen:
                fail(f"skill name {n} in both {seen[n]} and {k}")
            seen[n] = k
            text = sk.read_text(encoding="utf-8")
            fm = yaml.safe_load(text.split("---")[1])
            if fm.get("disable-model-invocation") is True:
                user_invoked.append(n)  # no description in the model's context
            else:
                budget[k] = budget.get(k, 0) + len(fm["name"]) + len(fm["description"])
            # sibling paths must resolve inside the same kit (they break when a skill is installed alone)
            for dep in set(re.findall(r"\.\./([a-z0-9][a-z0-9-]*)/", text)):
                if not (BUILD / k / "skills" / dep / "SKILL.md").is_file():
                    fail(f"{k}/{n}: ../{dep}/ is not a skill of {k}")
    # the router must name every skill, or it routes to a map that lies
    rt = (BUILD / "vn-research-design-kit/skills/which-skill/SKILL.md").read_text(encoding="utf-8")
    missing = sorted(n for n in seen if not re.search(rf"(?<![a-z0-9-]){re.escape(n)}(?![a-z0-9-])", rt))
    if missing:
        fail("which-skill does not mention: " + ", ".join(missing))
    r = subprocess.run([sys.executable, str(WORK / "check_personal.py"), str(SRC), str(BUILD), str(REPO / "docs")] +
                       [str(REPO / f) for f in ("README.md", "AGENTS.md", "CLAUDE.md")], capture_output=True, text=True)
    if r.returncode != 0:
        fail("personal details found:\n" + r.stdout[-1500:])
    for p in BUILD.rglob("__pycache__"):
        shutil.rmtree(p, ignore_errors=True)

    for p in BUILD.rglob("__pycache__"):
        shutil.rmtree(p, ignore_errors=True)
    # compile check on every available Python 3.11 to 3.13
    for exe in ("python3.11", "python3.12", "python3.13"):
        if shutil.which(exe):
            for py in BUILD.glob("*/skills/*/scripts/*.py"):
                r = subprocess.run([exe, "-c", "import ast,sys;ast.parse(open(sys.argv[1],encoding='utf-8').read())", str(py)], capture_output=True, text=True)
                if r.returncode:
                    fail(f"{py} does not parse on {exe}: {r.stderr[-200:]}")
            r = subprocess.run([exe, "-c", "import ast,sys;ast.parse(open(sys.argv[1],encoding='utf-8').read())", str(BUILD / "vn-research-design-kit/hooks/agy_hooks.py")], capture_output=True, text=True)
            if r.returncode:
                fail(f"agy_hooks.py does not parse on {exe}")

    out = pathlib.Path(a.out) / "bo-plugin-nhom"
    shutil.rmtree(out.parent, ignore_errors=True)
    out.mkdir(parents=True)
    for k in kits:
        with zipfile.ZipFile(out / f"{k}.plugin", "w", zipfile.ZIP_DEFLATED) as z:
            for f in sorted((BUILD / k).rglob("*")):
                if f.is_file() and f.name != ".DS_Store" and ".cache" not in f.parts:
                    z.write(f, f.relative_to(BUILD / k))
    # unpacked/<kit> is one folder that three formats read: Claude plugin (.claude-plugin/plugin.json),
    # Agent Plugins 1.0.0 (root plugin.json with $schema: Antigravity, Codex, ChatGPT, Cursor, Copilot,
    # VS Code, Kiro) and Gemini CLI extension (gemini-extension.json, skills/, GEMINI.md).
    import jsonschema
    schema = json.load(open(WORK / "schemas/agent-plugins-1.0.0/plugin.schema.json"))
    AGY = WORK / "agy"
    rules = (BUILD / "vn-research-design-kit/HOUSE-RULES.md").read_text(encoding="utf-8")
    for k in kits:
        dst = out / "unpacked" / k
        shutil.copytree(BUILD / k, dst)
        cm = json.load(open(BUILD / k / ".claude-plugin/plugin.json"))
        ap_manifest = {"$schema": schema["$id"], "name": k}
        for f in ("version", "description", "homepage", "repository", "license", "keywords"):
            if f in cm:
                ap_manifest[f] = cm[f]
        if isinstance(cm.get("author"), dict):
            ap_manifest["author"] = {f: cm["author"][f] for f in ("name", "email", "url") if f in cm["author"]}
        try:
            jsonschema.validate(ap_manifest, schema)
        except jsonschema.ValidationError as e:
            fail(f"Agent Plugins plugin.json of {k}: {e.message}")
        json.dump(ap_manifest, open(dst / "plugin.json", "w", encoding="utf-8"), ensure_ascii=False, indent=2)
        if (dst / "mcp.json").exists():
            jsonschema.validate(json.load(open(dst / "mcp.json")), json.load(open(WORK / "schemas/agent-plugins-1.0.0/mcp.schema.json")))
        if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", k):
            fail(f"Gemini extension name {k}")
        json.dump({"name": k, "version": cm["version"], "description": cm["description"]},
                  open(dst / "gemini-extension.json", "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    # Antigravity IDE ignores hooks packaged in a plugin; install.ps1/install.sh register the hook globally
    # (hooks/agy_install_hooks.py). House rules ship as a plugin rule (Antigravity) and GEMINI.md (Gemini CLI).
    (out / "unpacked/vn-research-design-kit/rules").mkdir(exist_ok=True)
    shutil.copy(BUILD / "vn-research-design-kit/HOUSE-RULES.md", out / "unpacked/vn-research-design-kit/rules/AGENTS.md")
    shutil.copy(BUILD / "vn-research-design-kit/HOUSE-RULES.md", out / "unpacked/vn-research-design-kit/GEMINI.md")
    for k in kits:  # the extra files must not break the Claude plugin
        r = subprocess.run(["claude", "plugin", "validate", str(out / "unpacked" / k)], capture_output=True, text=True, timeout=180)
        if "Validation passed" not in r.stdout + r.stderr:
            fail(f"claude plugin validate unpacked/{k}: {(r.stdout + r.stderr)[-300:]}")
    for f in ("install.ps1", "install.sh", "requirements.txt", "make_skill_zips.py"):
        shutil.copy(AGY / f, out / f)
    (out / "AGENTS.md").write_text("# House rules for agents (vn-research-design-kit)\n\n" + rules, encoding="utf-8")
    for p in (out / "unpacked").rglob("*"):
        if p.name in ("__pycache__", ".DS_Store"):
            shutil.rmtree(p, ignore_errors=True) if p.is_dir() else p.unlink()
    guide = (WORK / "HUONG-DAN-CAI-DAT.md").read_text(encoding="utf-8")
    for k, v in versions.items():
        guide = re.sub(rf"(\| {re.escape(k)}\.plugin \| )[\d.]+", rf"\g<1>{v}", guide)
    (out / "HUONG-DAN-CAI-DAT.md").write_text(guide.replace("(bản dùng nội bộ, 25/11/2026)", "(bản dùng nội bộ, {}/{}/{})".format(*reversed(a.date[:10].split("-")))), encoding="utf-8")
    zp = out.parent / f"bo-plugin-nhom-{a.date}.zip"
    with zipfile.ZipFile(zp, "w", zipfile.ZIP_DEFLATED) as z:
        for f in sorted(out.rglob("*")):
            if f.is_file():
                z.write(f, "bo-plugin-nhom/" + f.relative_to(out).as_posix())

    # release gate: content changed means version must change, or users never receive it
    man_path = REPO / "release-manifest.json"
    old = json.load(open(man_path)) if man_path.exists() else {}
    new = {k: {"version": versions[k], "sha256": tree_hash(out / "unpacked" / k)} for k in kits}
    for k in kits:
        if k in old and old[k]["sha256"] != new[k]["sha256"] and old[k]["version"] == new[k]["version"]:
            fail(f"{k} content changed but version stays {new[k]['version']}: bump the version in src/")
    if not a.no_sync:
        shutil.rmtree(REPO / "plugins", ignore_errors=True)
        shutil.copytree(out / "unpacked", REPO / "plugins")
        for f in ("install.ps1", "install.sh", "requirements.txt", "make_skill_zips.py", "AGENTS.md", "HUONG-DAN-CAI-DAT.md"):
            shutil.copy(out / f, REPO / f)
        desc = {k: json.load(open(BUILD / k / ".claude-plugin/plugin.json"))["description"] for k in kits}
        market = {"name": MARKET, "description": "Internal research, engineering, architecture and AI governance kits",
                  "owner": {"name": "hwngkm"},
                  "plugins": [{"name": k, "source": f"./plugins/{k}", "description": desc[k]} for k in kits]}
        (REPO / ".claude-plugin").mkdir(exist_ok=True)
        json.dump(market, open(REPO / ".claude-plugin/marketplace.json", "w", encoding="utf-8"), ensure_ascii=False, indent=2)
        r = subprocess.run(["claude", "plugin", "validate", str(REPO)], capture_output=True, text=True, timeout=300)
        if "Validation passed" not in r.stdout + r.stderr:
            fail(f"claude plugin validate marketplace: {(r.stdout + r.stderr)[-400:]}")
        json.dump(new, open(man_path, "w", encoding="utf-8"), indent=2)
        shutil.rmtree(BUILD, ignore_errors=True)
    print("skill list size of model-invoked skills (name + description characters):", budget, "total", sum(budget.values()))
    print("user-invoked skills:", sorted(user_invoked))
    print("versions", versions)
    print("bundle", zp)


if __name__ == "__main__":
    main()
