"""Screenshot helper for visual QA with Playwright + system Chrome.

Usage:
  python scripts/shot.py page.html out.png [--w 1000] [--h 900] [--full]
                                [--wait 2500] [--scheme light|dark] [--reduce]
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("src")
    ap.add_argument("out")
    ap.add_argument("--w", type=int, default=1200)
    ap.add_argument("--h", type=int, default=600)
    ap.add_argument("--full", action="store_true")
    ap.add_argument("--wait", type=int, default=700)
    ap.add_argument("--scale", type=float, default=1.0)
    ap.add_argument("--scheme", default="light")
    ap.add_argument("--reduce", action="store_true", help="emulate prefers-reduced-motion: reduce")
    args = ap.parse_args()

    src = Path(args.src).resolve()
    url = src.as_uri()
    with sync_playwright() as p:
        b = p.chromium.launch(channel="chrome")
        ctx = b.new_context(
            viewport={"width": args.w, "height": args.h},
            device_scale_factor=args.scale,
            color_scheme=args.scheme,
            reduced_motion="reduce" if args.reduce else "no-preference",
        )
        pg = ctx.new_page()
        pg.goto(url, wait_until="load")
        pg.wait_for_timeout(args.wait)
        pg.screenshot(path=args.out, full_page=args.full)
        b.close()
    print("saved", args.out)


if __name__ == "__main__":
    main()
