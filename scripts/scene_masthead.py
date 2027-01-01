"""V2 masthead scenes: THE COVER masthead (hero) + the NOW status strip.

Designed natively at 864 px wide so type renders ~1:1 in the GitHub README column.
"""
from __future__ import annotations

import math

from scene_hero import swing_figure
from scene_web import corner_web
from svgkit import Doc, THEMES, halftone_def, text_w, wrap_text, esc

BLK = "#0C0B16"


def _fit(key: str, s: str, max_w: float, start: float, min_size: float = 8) -> float:
    raw = text_w(key, s, 100)
    if raw <= 0:
        return start
    return max(min_size, min(start, max_w / raw * 100))


def _star(cx: float, cy: float, r: float, fill: str, op: float = 0.95) -> str:
    k = r * 0.28
    pts = [
        (cx, cy - r), (cx + k, cy - k), (cx + r, cy), (cx + k, cy + k),
        (cx, cy + r), (cx - k, cy + k), (cx - r, cy), (cx - k, cy - k),
    ]
    return f'<polygon points="{" ".join(f"{x:.1f},{y:.1f}" for x, y in pts)}" fill="{fill}" opacity="{op}"/>'


def _burst(cx: float, cy: float, r_out: float, r_in: float, n: int, seed: int = 5) -> str:
    import random

    rnd = random.Random(seed)
    pts = []
    for i in range(n * 2):
        ang = (math.pi * i) / n - math.pi / 2
        r = r_out * (1 + rnd.uniform(-0.14, 0.14)) if i % 2 == 0 else r_in * (1 + rnd.uniform(-0.1, 0.1))
        pts.append(f"{cx + r * math.cos(ang):.1f},{cy + r * math.sin(ang):.1f}")
    return " ".join(pts)


# ---------------------------------------------------------------------------
# MASTHEAD — THE COVER (864 x 420)
# ---------------------------------------------------------------------------

def build_masthead(t: dict, still: bool = False, name: str = "ARADHY",
                   tagline: str = "AI ENGINEER · SYSTEM DESIGN · RAG & AGENTS",
                   positioning: str = "Building MultiLink — multipath internet bonding in Rust.") -> str:
    W, H = 864, 420
    d = Doc(t, W, H, still)
    dark = t["mode"] == "dark"
    ink = t["ink"]
    paper = "#FFF6E4" if not dark else "#0B0A16"
    red = "#E8233A" if not dark else "#F02640"
    blue = "#1E4FE0" if not dark else "#3558F2"
    yellow = "#FFD23F" if not dark else "#FFE14D"
    cream = "#FFF6E4"
    edge = "#E8233A" if not dark else "#28E6FF"
    name_sh = "#E8233A" if not dark else "#28E6FF"

    d.define(halftone_def("htDots", ink, 9, 2.0, 32, opacity=0.15 if not dark else 0.20))
    d.define(halftone_def("htRed", "#7A0F22" if not dark else "#5C0A18", 9, 2.2, 32, opacity=0.55))
    d.define(halftone_def("htBlue", "#0E2C9E" if not dark else "#14237A", 8, 1.9, 32, opacity=0.55))
    d.define('<clipPath id="cardClip"><rect x="3" y="3" width="852" height="402" rx="18"/></clipPath>')
    d.define('<clipPath id="sunClip"><circle cx="716" cy="150" r="80"/></clipPath>')

    out: list[str] = []
    # card + offset shadow
    out.append(f'<rect x="8" y="8" width="852" height="402" rx="18" fill="{edge}"/>')
    out.append(f'<rect x="3" y="3" width="852" height="402" rx="18" fill="{paper}" stroke="{ink}" stroke-width="4.5"/>')

    out.append('<g clip-path="url(#cardClip)">')
    # left halftone bands (top + bottom) --------------------------------
    out.append('<rect x="3" y="3" width="590" height="46" fill="url(#htDots)" opacity=".55"/>')
    out.append('<rect x="3" y="336" width="590" height="69" fill="url(#htDots)" opacity=".45"/>')

    # right art panel -----------------------------------------------------
    out.append(f'<polygon points="592,3 855,3 855,405 516,405" fill="{red}"/>')
    out.append('<polygon points="592,3 855,3 855,405 516,405" fill="url(#htRed)"/>')
    out.append(f'<polygon points="855,316 855,405 690,405" fill="{blue}"/>')
    out.append('<polygon points="855,316 855,405 690,405" fill="url(#htBlue)"/>')
    out.append(f'<line x1="855" y1="316" x2="690" y2="405" stroke="{ink}" stroke-width="4.5"/>')
    out.append(f'<line x1="592" y1="3" x2="516" y2="405" stroke="{ink}" stroke-width="5"/>')

    # corner web behind the swing
    out.append(corner_web(858, 3, 128, 5, 4, math.radians(100), math.radians(178), BLK, 0.34, 2.0))

    # sun
    out.append(f'<circle cx="716" cy="150" r="80" fill="{yellow}" stroke="{ink}" stroke-width="5"/>')
    out.append('<g clip-path="url(#sunClip)"><rect x="630" y="100" width="180" height="140" fill="url(#htRed)" opacity=".8"/></g>')

    # sparkles
    sparkles = [(632, 54, 9), (826, 238, 8), (668, 336, 7), (824, 84, 7), (560, 360, 6)]
    for i, (sx, sy, sr) in enumerate(sparkles):
        cls = ' class="tw"' if not still else ""
        style = f' style="animation-delay:{i * 0.55:.2f}s"' if (not still) else ""
        out.append(f'<g{cls}{style}>{_star(sx, sy, sr, cream if dark else "#FFF6E4" if (sx, sy) in [(632, 54), (826, 238)] else yellow)}</g>')

    # swinging hero -------------------------------------------------------
    px, py = 768, -8
    hand_y = 182
    fig_scale = 0.80
    tilt = " rotate(-7)" if still else ""
    web_col = "#F5F2FF" if dark else BLK
    out.append(f'<g transform="translate({px} {py}){tilt}">')
    if not still:
        out.append('<animateTransform attributeName="transform" type="rotate" additive="sum" '
                   'values="-7.5;7.5;-7.5" keyTimes="0;0.5;1" calcMode="spline" '
                   'keySplines="0.42 0 0.58 1;0.42 0 0.58 1" dur="5.2s" repeatCount="indefinite"/>')
    out.append(f'<line x1="0" y1="0" x2="0" y2="{hand_y}" stroke="{web_col}" stroke-width="4.5" stroke-linecap="round"/>')
    out.append(f'<line x1="3" y1="0" x2="8" y2="{hand_y - 22}" stroke="{web_col}" stroke-width="1.8" opacity=".55"/>')
    out.append(f'<path d="M-20 16 L-7 8 L0 0 L8 10 L22 18 M-12 2 L-18 -12 M13 6 L24 -6" fill="none" stroke="{web_col}" stroke-width="3.4" stroke-linecap="round"/>')
    out.append(f'<g transform="translate(0 {hand_y}) scale({fig_scale})">{swing_figure(t, still)}</g>')
    out.append('</g>')

    # THWIP! burst --------------------------------------------------------
    bx, by = 604, 82
    out.append(f'<g transform="rotate(-9 {bx} {by})">')
    if not still:
        out.append('<g class="pop">')
    out.append(f'<polygon points="{_burst(bx, by, 48, 31, 13, seed=5)}" fill="{BLK}" transform="translate(4 5)"/>')
    out.append(f'<polygon points="{_burst(bx, by, 48, 31, 13, seed=5)}" fill="{yellow}" stroke="{BLK}" stroke-width="4.5" stroke-linejoin="round"/>')
    out.append(f'<polygon points="{_burst(bx, by, 33, 22, 10, seed=9)}" fill="{red}" opacity=".95"/>')
    out.append(d.text(bx, by + 9.5, "THWIP!", "bangers", 29, fill="#FFFFFF", anchor="middle", ls=1.2,
                      extra=f'stroke="{BLK}" stroke-width="4" paint-order="stroke" stroke-linejoin="round"'))
    if not still:
        out.append('</g>')
    out.append('</g>')

    # left content --------------------------------------------------------
    # top tab
    tab_txt = "ISSUE #00 · THE ORIGIN"
    tw = text_w("bangers", tab_txt, 17, 1.2) + 26
    tx, ty, th = 34, 22, 28
    out.append(f'<polygon points="{tx + 5},{ty} {tx + tw + 5:.1f},{ty} {tx + tw:.1f},{ty + th} {tx},{ty + th}" fill="{red}"/>')
    out.append(f'<polygon points="{tx + 3},{ty - 3} {tx + tw + 3:.1f},{ty - 3} {tx + tw - 2:.1f},{ty + th - 3} {tx - 2},{ty + th - 3}" fill="{BLK}"/>')
    out.append(d.text(tx + 11, ty + 15.6, tab_txt, "bangers", 17, fill=yellow, ls=1.2))
    out.append(d.text(tx + tw + 18, ty + 15.6, "TWINION16 COMICS", "jetbrains700", 10.5, fill=ink, ls=1.7, opacity=0.72))

    # giant name
    name_w = 520
    nsize = _fit("anton", name, name_w, 180)
    nbase = 206
    out.append(d.text(34 + 6, nbase + 5, name, "anton", nsize, fill=name_sh, ls=1.5))
    out.append(d.text(34, nbase, name, "anton", nsize, fill=ink, ls=1.5))

    # tagline ribbon
    tag_size = 21.5
    tag_w = text_w("anton", tagline, tag_size, 1.15)
    rx0, ry0, rh = 34, 226, 36
    rw = tag_w + 30
    out.append(f'<polygon points="{rx0 + 5},{ry0 + 5} {rx0 + rw + 5:.1f},{ry0 + 5} {rx0 + rw - 1:.1f},{ry0 + rh + 5} {rx0 - 1},{ry0 + rh + 5}" fill="{blue if not dark else "#28E6FF"}"/>')
    out.append(f'<polygon points="{rx0 + 2},{ry0 - 2} {rx0 + rw + 2:.1f},{ry0 - 2} {rx0 + rw - 4:.1f},{ry0 + rh - 2} {rx0 - 4},{ry0 + rh - 2}" fill="{BLK}"/>')
    out.append(d.text(rx0 + 15, ry0 + 25.4, tagline, "anton", tag_size, fill=cream, ls=1.15))

    # one-liner + positioning
    out.append(d.text(34, 298, "MANY STRANDS. ONE WEB.", "bangers", 26, fill=red if not dark else yellow, ls=1.3))
    out.append(d.text(34, 324, positioning, "spacegrotesk500", 16.2, fill=ink))

    # bottom barcode row
    from svgkit import barcode

    out.append(barcode(34, 349, 88, 30, ink, seed=11))
    out.append(d.text(134, 361, "No. 00 · PRICE: ONE COMMIT", "jetbrains700", 10.2, fill=ink, ls=0.9, opacity=0.8))
    out.append(d.text(134, 377, "EARTH-1610 · PRINTED LIVE FROM GITHUB", "jetbrains500", 9.6, fill=ink, ls=0.9, opacity=0.62))

    out.append('</g>')
    d.add("".join(out))

    if not still:
        d.style(
            ".pop{transform-box:fill-box;transform-origin:50% 50%;animation:pop .6s cubic-bezier(.2,1.7,.4,1) .45s both}"
            ".tw{animation:tw 3.6s ease-in-out infinite}"
            "@keyframes pop{0%{transform:scale(0) rotate(-20deg);opacity:0}70%{transform:scale(1.14) rotate(3deg);opacity:1}100%{transform:scale(1) rotate(0);opacity:1}}"
            "@keyframes tw{0%,100%{opacity:.25}50%{opacity:1}}"
        )

    title = f"{name} — Issue #00 cover"
    desc = ("Comic-book cover masthead. Huge block lettering spells ARADHY with a red offset shadow on cream paper, "
            "next to a red panel where a masked spider-hero swings on a silk thread in front of a halftone sun. "
            f"Tagline ribbon: {tagline}. {positioning} Many strands. One web.")
    return d.finish(title, desc)


# ---------------------------------------------------------------------------
# NOW strip (864 x 108)
# ---------------------------------------------------------------------------

def build_radar(t: dict, items: list[dict], still: bool = False) -> str:
    W, H = 864, 106
    d = Doc(t, W, H, still)
    accent_of = {"cyan": "#28E6FF", "yellow": "#FFD23F", "magenta": "#FF3D9A",
                 "red": "#FF5066", "orange": "#FF9A3D", "purple": "#B08CFF", "blue": "#5B8CFF"}
    cream = "#FFE9C4"

    out: list[str] = []
    out.append(f'<rect x="7" y="7" width="852" height="92" rx="14" fill="{t["red"] if t["mode"] != "dark" else t["magenta"]}"/>')
    out.append(f'<rect x="3" y="3" width="852" height="92" rx="14" fill="{BLK}" stroke="{BLK}" stroke-width="3"/>')
    d.define('<clipPath id="radClip"><rect x="3" y="3" width="852" height="92" rx="14"/></clipPath>')
    out.append('<g clip-path="url(#radClip)">')
    out.append(corner_web(858, 98, 70, 4, 3, math.radians(184), math.radians(266), "#FFFFFF", 0.10, 1.4))

    col_w = 852 / 3
    for i, it in enumerate(items[:3]):
        x = 3 + i * col_w
        acc = accent_of.get(it.get("accent", "cyan"), "#28E6FF")
        if i > 0:
            out.append(f'<line x1="{x:.1f}" y1="16" x2="{x:.1f}" y2="82" stroke="{cream}" stroke-width="1.2" opacity=".22"/>')
        tx = x + 18
        if i == 0:
            dot_cls = ' class="radBlink"' if not still else ""
            out.append(f'<circle cx="{tx + 5:.1f}" cy="24.5" r="4.2" fill="{acc}"{dot_cls}/>')
            lx = tx + 17
        else:
            out.append(f'<circle cx="{tx + 5:.1f}" cy="24.5" r="4.2" fill="{acc}"/>')
            lx = tx + 17
        out.append(d.text(lx, 29.5, it["label"], "bangers", 17, fill=acc, ls=1.4))
        lines: list[str] = []
        size = 13.2
        while True:
            lines = wrap_text("spacegrotesk500", it["text"], size, col_w - 34)
            if len(lines) <= 3 or size <= 11.0:
                break
            size -= 0.4
        for li, ln in enumerate(lines[:3]):
            out.append(d.text(tx, 48 + li * 16.2, ln, "spacegrotesk500", size, fill=cream))

    out.append('</g>')
    d.add("".join(out))

    if not still:
        d.style(".radBlink{animation:radBlink 1.6s steps(1,end) infinite}"
                "@keyframes radBlink{0%,62%{opacity:1}63%,100%{opacity:.25}}")

    desc = "On the radar right now — " + " | ".join(f"{it['label']}: {it['text']}" for it in items[:3])
    return d.finish("On the radar — now strip", desc)


if __name__ == "__main__":
    from pathlib import Path

    from build_meta import load_profile

    outdir = Path(__file__).resolve().parent.parent / "preview"
    prof = load_profile()
    for mode in ("light", "dark"):
        tt = THEMES[mode]
        (outdir / f"_mh_{mode}.svg").write_text(build_masthead(tt, still=True, tagline=prof["tagline"], positioning=prof["positioning"]), encoding="utf-8")
        (outdir / f"_mh_a_{mode}.svg").write_text(build_masthead(tt, still=False, tagline=prof["tagline"], positioning=prof["positioning"]), encoding="utf-8")
        (outdir / f"_rad_{mode}.svg").write_text(build_radar(tt, prof["now"], still=True), encoding="utf-8")
    html = (
        '<!doctype html><html><body style="margin:0;background:#222;padding:10px">'
        '<img src="_mh_light.svg" style="width:864px;display:block;margin-bottom:10px">'
        '<img src="_mh_dark.svg" style="width:864px;display:block;margin-bottom:10px">'
        '<img src="_rad_light.svg" style="width:864px;display:block;margin-bottom:10px">'
        '<img src="_rad_dark.svg" style="width:864px;display:block;margin-bottom:10px">'
        "</body></html>"
    )
    (outdir / "_mh.html").write_text(html, encoding="utf-8")
    print("masthead preview written")
