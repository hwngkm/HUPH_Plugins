# Windows: pipes default to the ANSI code page; force UTF-8 so Vietnamese output never crashes
import sys as _sys
for _s in (_sys.stdout, _sys.stderr):
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="replace")
def contrast(h1, h2):
    def L(h):
        r, g, b = (int(h.lstrip('#')[i:i+2], 16) / 255 for i in (0, 2, 4))
        f = lambda c: c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
        return 0.2126 * f(r) + 0.7152 * f(g) + 0.0722 * f(b)
    a, b = sorted((L(h1), L(h2)), reverse=True)
    return round((a + 0.05) / (b + 0.05), 2)
