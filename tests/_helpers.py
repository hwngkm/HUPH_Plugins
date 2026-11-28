"""Shared helpers for the skill script tests (standard library only).

Tests run offline: no network call, no paid service. Scripts run in a subprocess with -I so a file in
the current folder can never shadow a module; pure functions are imported by path.
"""
import importlib.util, pathlib, subprocess, sys

REPO = pathlib.Path(__file__).resolve().parents[1]
SRC = REPO / "src"


def script(kit, skill, name):
    p = SRC / kit / "skills" / skill / "scripts" / name
    if not p.is_file():
        raise FileNotFoundError(p)
    return p


def run(path, *args, cwd=None):
    """Run a script; return (exit code, stdout + stderr)."""
    r = subprocess.run([sys.executable, "-I", str(path), *map(str, args)], capture_output=True, text=True,
                       encoding="utf-8", cwd=cwd, timeout=120)
    return r.returncode, r.stdout + r.stderr


def load(path):
    """Import a script as a module without running its main()."""
    spec = importlib.util.spec_from_file_location(path.stem.replace("-", "_"), path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod
