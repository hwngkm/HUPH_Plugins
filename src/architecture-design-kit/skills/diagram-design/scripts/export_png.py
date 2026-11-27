#!/usr/bin/env python3
"""Rasterize the first SVG in a diagram HTML file with Playwright."""

from __future__ import annotations
# Windows: pipes default to the ANSI code page; force UTF-8 so Vietnamese output never crashes
import sys as _sys
for _s in (_sys.stdout, _sys.stderr):
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="replace")

import argparse
import math
import pathlib
import sys

from playwright.sync_api import TimeoutError as PlaywrightTimeoutError, sync_playwright

NETWORK_IDLE_TIMEOUT_MS = 15_000
FALLBACK_SETTLE_MS = 4_000


def exact_size_scale(value: str) -> float:
    try:
        scale = float(value)
    except ValueError as exc:
        raise argparse.ArgumentTypeError("scale must be a number") from exc
    if not math.isfinite(scale) or not 1 <= scale <= 4:
        raise argparse.ArgumentTypeError("scale must be between 1 and 4")
    return scale


def rasterize(
    src: pathlib.Path,
    out: pathlib.Path,
    scale: float = 2,
    *,
    network_idle_timeout_ms: int = NETWORK_IDLE_TIMEOUT_MS,
    fallback_settle_ms: int = FALLBACK_SETTLE_MS,
) -> None:
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        try:
            page = browser.new_page(device_scale_factor=scale)
            page.goto(
                src.resolve().as_uri() + "?motion=static",
                wait_until="domcontentloaded",
            )
            try:
                page.wait_for_load_state("networkidle", timeout=network_idle_timeout_ms)
            except PlaywrightTimeoutError:
                # Proxied networks may stall webfont subrequests past any deadline.
                # Cancel the outstanding load so capture cannot block on it again.
                page.evaluate("window.stop()")
                page.wait_for_timeout(fallback_settle_ms)
                print(
                    "warning: webfont request stalled - captured with fallback "
                    "typography; the PNG may not match the intended fonts",
                    file=sys.stderr,
                )
            page.evaluate("document.fonts.ready")
            if not page.locator("[data-motion-root]").evaluate_all(
                "roots => roots.every(root => root.dataset.frame === 'static')"
            ):
                raise RuntimeError("motion export requires a complete static frame")
            svg = page.locator("svg").first
            # Capture at one CSS pixel per viewBox unit before applying the multiplier.
            svg.evaluate(
                """el => {
                    const box = el.viewBox.baseVal;
                    if (![box.width, box.height].every(n => Number.isFinite(n) && n > 0))
                        throw new Error('PNG export requires a nonzero finite viewBox');
                    for (const [axis, size] of [['width', box.width], ['height', box.height]])
                        for (const prefix of ['', 'min-', 'max-'])
                            el.style.setProperty(prefix + axis, size + 'px', 'important');
                    // inline SVG sits on a text line and gains a descender gap; block keeps
                    // the capture at exactly viewBox x scale
                    el.style.setProperty('display', 'block', 'important');
                    for (const side of ['border', 'padding'])
                        el.style.setProperty(side, '0', 'important');
                }"""
            )
            # Release every clipping ancestor so a wide SVG is captured whole.
            svg.evaluate(
                "el => { for (let a = el.parentElement; a; a = a.parentElement) "
                "a.style.setProperty('overflow', 'visible', 'important'); }"
            )
            # A fractional page offset makes the element capture round outward by one CSS pixel
            # (e.g. 1000x500 viewBox at scale 2 came out 2000x1002). Pin the SVG to the viewport's
            # whole-pixel origin, above everything else, and size the viewport to hold it.
            w, h = svg.evaluate("el => [el.viewBox.baseVal.width, el.viewBox.baseVal.height]")
            page.set_viewport_size({"width": max(1, math.ceil(w)), "height": max(1, math.ceil(h))})
            svg.evaluate(
                "el => { for (const [k, v] of [['position', 'fixed'], ['left', '0'], ['top', '0'],"
                " ['margin', '0'], ['z-index', '2147483647'], ['transform', 'none']])"
                " el.style.setProperty(k, v, 'important'); }"
            )
            svg.screenshot(path=out, omit_background=True)
        finally:
            browser.close()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("src", type=pathlib.Path, help="diagram HTML input")
    parser.add_argument("out", type=pathlib.Path, help="PNG output")
    parser.add_argument("scale", nargs="?", type=exact_size_scale, default=2)
    args = parser.parse_args()
    rasterize(args.src, args.out, args.scale)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
