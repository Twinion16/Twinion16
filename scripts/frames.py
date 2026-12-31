"""Render an animated SVG at several timeline positions (for visual QA).

Usage: python scripts/frames.py <svg> <out.png> [--times 0,1,2] [--w 1150] [--cols 1]
Produces a filmstrip PNG of the SVG at several animation timestamps.
"""
from __future__ import annotations

import argparse
import io
from pathlib import Path

from PIL import Image
from playwright.sync_api import sync_playwright


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("svg")
    ap.add_argument("out")
    ap.add_argument("--times", default="0.4,1.2,2.4,3.4,4.6")
    ap.add_argument("--w", type=int, default=0)
    ap.add_argument("--cols", type=int, default=1)
    args = ap.parse_args()

    svg_text = Path(args.svg).read_text(encoding="utf-8")
    times = [float(x) for x in args.times.split(",")]
    shots: list[Image.Image] = []
    with sync_playwright() as p:
        b = p.chromium.launch(channel="chrome")
        pg = b.new_page(viewport={"width": 1400, "height": 900}, device_scale_factor=1)
        pg.set_content(
            '<!doctype html><html><body style="margin:0;background:#333">'
            '<div id="wrap" style="display:inline-block">' + svg_text + "</div></body></html>"
        )
        pg.wait_for_timeout(300)
        w = args.w or pg.evaluate("document.querySelector('svg').getBoundingClientRect().width")
        pg.set_viewport_size({"width": int(w) + 4, "height": 900})
        for t in times:
            pg.evaluate(
                """(t) => {
                    const svg = document.querySelector('svg');
                    if (svg.pauseAnimations) { svg.pauseAnimations(); svg.setCurrentTime(t); }
                    for (const a of document.getAnimations()) { a.pause(); a.currentTime = t * 1000; }
                }""",
                t,
            )
            pg.wait_for_timeout(60)
            el = pg.query_selector("svg")
            png = el.screenshot()
            shots.append(Image.open(io.BytesIO(png)).convert("RGB"))
        b.close()

    cols = args.cols
    rows = (len(shots) + cols - 1) // cols
    sw, sh = shots[0].size
    gap = 6
    canvas = Image.new("RGB", (cols * sw + (cols + 1) * gap, rows * sh + (rows + 1) * gap), (35, 35, 35))
    for i, im in enumerate(shots):
        r, c = divmod(i, cols)
        canvas.paste(im, (gap + c * (sw + gap), gap + r * (sh + gap)))
    canvas.save(args.out)
    print("saved", args.out, canvas.size)


if __name__ == "__main__":
    main()
