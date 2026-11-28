#!/usr/bin/env python3
"""Run the offline tests of the skill scripts and check that every skill with scripts is covered.

  python3 tools/run_tests.py            run all tests under tests/, then the coverage check
  python3 tools/run_tests.py --coverage only the coverage check

Layout: tests/<kit>/<skill>/test_*.py. A skill that ships scripts/ needs a test folder, or a line
in tests/PENDING.txt (skills not yet covered). PENDING may only shrink: listing a skill that already
has tests, or one without scripts, is an error. Idea from the repo contract test of
K-Dense-AI/claude-scientific-skills (MIT); no code copied.
Exit 1 on any failure.
"""
import importlib.util, pathlib, sys, unittest

REPO = pathlib.Path(__file__).resolve().parent.parent
SRC, TESTS = REPO / "src", REPO / "tests"


def coverage():
    errors = []
    with_scripts = {f"{p.parts[-4]}/{p.parts[-2]}" for p in SRC.glob("*/skills/*/scripts") if p.is_dir() and any(p.glob("*.py"))}
    tested = {f"{p.parts[-3]}/{p.parts[-2]}" for p in TESTS.glob("*/*/test_*.py")}
    pending_file = TESTS / "PENDING.txt"
    pending = {l.strip() for l in pending_file.read_text(encoding="utf-8").splitlines()
               if l.strip() and not l.startswith("#")} if pending_file.exists() else set()
    for s in sorted(with_scripts - tested - pending):
        errors.append(f"{s}: ships scripts/ but has no tests/{s}/test_*.py and is not in tests/PENDING.txt")
    for s in sorted(pending & tested):
        errors.append(f"{s}: has tests now, remove it from tests/PENDING.txt")
    for s in sorted(pending - with_scripts):
        errors.append(f"{s}: in tests/PENDING.txt but ships no scripts (renamed or removed?)")
    for s in sorted(tested - with_scripts):
        errors.append(f"tests/{s}: no such skill with scripts/")
    return errors, len(with_scripts), len(with_scripts & tested), len(pending)


def main():
    errors, n, n_tested, n_pending = coverage()
    if "--coverage" not in sys.argv:
        sys.path.insert(0, str(TESTS))
        suite = unittest.TestSuite()
        for f in sorted(TESTS.glob("*/*/test_*.py")):
            spec = importlib.util.spec_from_file_location(f"t_{f.parent.parent.name}_{f.parent.name}_{f.stem}".replace("-", "_"), f)
            mod = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(mod)
            suite.addTests(unittest.defaultTestLoader.loadTestsFromModule(mod))
        res = unittest.TextTestRunner(verbosity=1).run(suite)
        if not res.wasSuccessful():
            errors.append(f"{len(res.failures)} failures, {len(res.errors)} errors in tests")
    for e in errors:
        print("FAIL " + e)
    print(f"skills with scripts: {n}, covered: {n_tested}, pending: {n_pending}")
    print("clean" if not errors else f"{len(errors)} problem(s)")
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
