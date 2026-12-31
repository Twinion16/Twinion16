#!/usr/bin/env python3
"""Self-test for the built profile: SVG validity, motion contracts, README links, weight budget.

Run after `python scripts/build.py`:
    python scripts/selftest.py
"""
from __future__ import annotations

import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))

from build import DIMS, ORDER, README_ASSETS  # noqa: E402

NS = "{http://www.w3.org/2000/svg}"
FAILS: list[str] = []


def check(cond: bool, msg: str) -> None:
    if not cond:
        FAILS.append(msg)


def main() -> int:
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:  # noqa: BLE001
        pass
    assets = ROOT / "assets"
    total = 0
    for mode in ("light", "dark"):
        for name in ORDER:
            for still in (False, True):
                fname = f"{name}-still.svg" if still else f"{name}.svg"
                p = assets / mode / fname
                check(p.exists(), f"missing asset {p}")
                if not p.exists():
                    continue
                raw = p.read_text(encoding="utf-8")
                total += len(raw.encode("utf-8"))
                try:
                    root = ET.fromstring(raw)
                except ET.ParseError as e:  # noqa: PERF203
                    FAILS.append(f"{mode}/{fname}: XML parse error: {e}")
                    continue
                check(root.tag == NS + "svg", f"{mode}/{fname}: root is not <svg>")
                w, h = DIMS[name]
                check(root.attrib.get("width") == str(w) and root.attrib.get("height") == str(h),
                      f"{mode}/{fname}: expected {w}x{h}, got {root.attrib.get('width')}x{root.attrib.get('height')}")
                vb = "0 0 560 300" if name.startswith("teaser-") else f"0 0 {w} {h}"
                check(root.attrib.get("viewBox") == vb,
                      f"{mode}/{fname}: unexpected viewBox {root.attrib.get('viewBox')}")
                title = root.find(NS + "title")
                desc = root.find(NS + "desc")
                check(title is not None and title.text and len(title.text) > 4, f"{mode}/{fname}: missing <title>")
                check(desc is not None and desc.text and len(desc.text) > 20, f"{mode}/{fname}: missing <desc>")
                check(root.attrib.get("role") == "img", f"{mode}/{fname}: missing role=img")
                # no external resources inside SVGs (privacy + GitHub camo safety)
                check(re.search(r'(?:href|src)="https?://', raw) is None, f"{mode}/{fname}: external href/src found")
                check("<image" not in raw, f"{mode}/{fname}: embedded raster <image> found")
                check("<script" not in raw, f"{mode}/{fname}: <script> found")
                has_smil = ("<animate" in raw) or ("<animateTransform" in raw) or ("<animateMotion" in raw)
                has_css = "@keyframes" in raw
                if still:
                    check(not has_smil and not has_css, f"{mode}/{fname}: still variant contains animation")
                else:
                    check(has_smil or has_css, f"{mode}/{fname}: animated variant has no animation")

    # README checks
    readme_path = ROOT / "README.md"
    check(readme_path.exists(), "README.md missing")
    readme = readme_path.read_text(encoding="utf-8")
    check(len(readme.encode("utf-8")) < 32_000, f"README too large: {len(readme.encode('utf-8'))} bytes")
    pics = re.findall(r"<picture>.*?</picture>", readme, re.S)
    check(len(pics) == 13, f"expected 13 <picture> blocks in README, found {len(pics)}")
    for blk in pics:
        srcs = re.findall(r'srcset="([^"]+)"', blk)
        img = re.search(r'<img src="([^"]+)" alt="([^"]+)" width="(\d+)" height="(\d+)"', blk)
        check(len(srcs) == 3, f"picture without 3 sources: {blk[:60]}")
        check(img is not None, f"picture without well-formed <img>: {blk[:60]}")
        if img:
            for u in srcs + [img.group(1)]:
                rel = u.split("?")[0]
                check((ROOT / rel).exists(), f"README references missing file: {rel}")
                check("?v=" in u, f"README image URL without cache-bust tag: {u}")
            w, h = int(img.group(3)), int(img.group(4))
            check(f'width="{w}" height="{h}"' in blk, "bad dims")
    check("mailto:aradhgoyal1604@gmail.com" in readme, "README missing mailto link")
    check("https://github.com/Twinion16/MultiLink" in readme, "README missing MultiLink link")
    check("https://github.com/Twinion16" in readme, "README missing GitHub link")
    check("prefers-color-scheme: dark" in readme and "prefers-reduced-motion: reduce" in readme,
          "README missing dark / reduced-motion sources")
    check("ISSUE #02" in readme and "IN THE LAB" in readme.upper(), "README missing next-arc teaser labelling")
    check("SYSTEMS LAB" in readme and "DESIGN DOCTRINE" in readme.upper(), "README missing systems-lab section")
    check("System Design" in readme and "Distributed Systems" in readme, "README missing system-design stack lines")
    for bad in ("None", "{", "}", "TODO", "lorem", "undefined"):
        check(bad not in readme, f"README contains suspicious placeholder text: {bad!r}")
    check(len(re.findall(r"^## ◆ ", readme, re.M)) == 7, "expected 7 styled section headings")

    # weight budget
    view_anim = sum((assets / "light" / f"{n}.svg").stat().st_size for n in README_ASSETS)
    check(total / 1024 <= 1600, f"assets on disk exceed 1600 KB budget: {total / 1024:.1f} KB")
    check(view_anim / 1024 <= 450, f"one README view weighs {view_anim / 1024:.1f} KB (budget 450 KB)")

    # preview harness
    prev = ROOT / "preview" / "index.html"
    check(prev.exists(), "preview/index.html missing")
    if prev.exists():
        ps = prev.read_text(encoding="utf-8")
        for u in re.findall(r'src="\.\./(assets/[^"]+)"', ps):
            check((ROOT / u).exists(), f"preview references missing asset {u}")
        check("?v=" not in "".join(re.findall(r'src="([^"]+)"', ps)), "preview must not use ?v= (file:// safe)")

    if FAILS:
        print(f"SELFTEST FAILED — {len(FAILS)} problem(s):")
        for f in FAILS:
            print("  ✗", f)
        return 1
    print("SELFTEST OK")
    print(f"  {len(ORDER) * 4} SVGs · {total / 1024:.1f} KB on disk · README view weight {view_anim / 1024:.1f} KB (animated light) · README {len(readme.encode('utf-8')) / 1024:.1f} KB")
    print(f"  {len(pics)} responsive <picture> blocks (3 sources + img each) · 7 sections · all links + files resolved")
    return 0


if __name__ == "__main__":
    sys.exit(main())
