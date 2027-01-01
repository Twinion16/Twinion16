"""V2 web scenes, drawn natively at 864 px.

- build_arsenal2 : WEB ARSENAL — 5 x 2 loadout cards (864 x 390)
- build_city2    : THE CITY NEVER SLEEPS — contribution skyline (864 x 372)
"""
from __future__ import annotations

import math
import random
from pathlib import Path

from scene_web import _draw_icon, corner_web
from scene_work import fit_size
from svgkit import Doc, THEMES, halftone_def, spider_small, text_w, wrap_text, esc

BLK = "#0C0B16"
CREAM = "#FFE9C4"

# 5-colour discipline: red, yellow, blue, cyan, magenta (then rotated)
ACCENTS2 = ["red", "yellow", "blue", "cyan", "magenta", "yellow", "blue", "cyan", "magenta", "red"]
INK_GLYPH = {"yellow", "cyan"}


def _fit(key: str, s: str, max_w: float, start: float, min_size: float = 8.0) -> float:
    raw = text_w(key, s, 100)
    if raw <= 0:
        return start
    return max(min_size, min(start, max_w / raw * 100))


# ---------------------------------------------------------------------------
# WEB ARSENAL (864 x 390)
# ---------------------------------------------------------------------------

def build_arsenal2(t: dict, stack: list[dict], still: bool = False) -> str:
    W, H = 864, 390
    d = Doc(t, W, H, still)
    dark = t["mode"] == "dark"
    ink = t["ink"]
    paper = "#0B0A16" if dark else "#FFF6E4"
    shadow = t["magenta"] if dark else t["blue"]
    tab_sh = t["red"] if not dark else t["magenta"]

    d.define(halftone_def("htA", ink, 10, 2.2, 32, opacity=0.09))
    d.define(halftone_def("htB", t["yellow"], 8, 1.9, 28, opacity=0.45))
    d.define('<clipPath id="aClip"><rect x="3" y="3" width="852" height="376" rx="14"/></clipPath>')

    out: list[str] = []
    out.append(f'<rect x="8" y="8" width="852" height="376" rx="16" fill="{shadow}"/>')
    out.append(f'<rect x="3" y="3" width="852" height="376" rx="14" fill="{paper}" stroke="{ink}" stroke-width="4.5"/>')
    out.append('<g clip-path="url(#aClip)">')
    out.append(corner_web(856, 4, 170, 7, 5, math.radians(98), math.radians(178), ink, 0.10, 1.5))
    out.append(corner_web(4, 380, 150, 6, 4, math.radians(-82), math.radians(-4), ink, 0.08, 1.4))
    out.append(f'<rect x="3" y="3" width="852" height="376" fill="url(#htA)" opacity=".5"/>')

    # ---------------- header ----------------
    hx, hy = 26, 14
    tab_txt = "LOADOUT"
    tab_w = text_w("bangers", tab_txt, 18.5, 1.3) + 24
    out.append(f'<polygon points="{hx + 5},{hy} {hx + tab_w + 5:.1f},{hy} {hx + tab_w:.1f},{hy + 28} {hx},{hy + 28}" fill="{tab_sh}"/>')
    out.append(f'<polygon points="{hx + 3},{hy - 3} {hx + tab_w + 3:.1f},{hy - 3} {hx + tab_w - 2:.1f},{hy + 25} {hx - 2},{hy + 25}" fill="{BLK}"/>')
    out.append(d.text(hx + 11, hy + 15.8, tab_txt, "bangers", 18.5, fill=t["yellow"], ls=1.3))

    title = "WEB ARSENAL"
    tx = hx + tab_w + 22
    tsize = 40
    out.append(d.text(tx + 4, hy + 36 + 4, title, "anton", tsize, fill=shadow, ls=0.8))
    out.append(d.text(tx, hy + 36, title, "anton", tsize, fill=ink, ls=0.8))

    out.append(d.text(842, 31, f"{len(stack)} STRANDS IN THE WEB", "jetbrains700", 10.8, fill=ink, anchor="end", ls=0.9))
    meta2 = "THE TOOLS BEHIND THE WEB-SLINGING"
    m2w = text_w("jetbrains500", meta2, 9.8, 0.6)
    out.append(d.text(842, 46.5, meta2, "jetbrains500", 9.8, fill=t["muted"], anchor="end", ls=0.6))
    blink = ' class="bpBlink"' if not still else ""
    out.append(f'<circle cx="{842 - m2w - 10:.1f}" cy="43" r="3.6" fill="{t["cyan"]}" stroke="{ink}" stroke-width="1.4"{blink}/>')
    out.append(f'<line x1="26" y1="64" x2="842" y2="64" stroke="{ink}" stroke-width="3"/>')
    out.append(f'<line x1="26" y1="69" x2="600" y2="69" stroke="{ink}" stroke-width="1.2" opacity=".55"/>')

    # ---------------- grid 5 x 2 ----------------
    cols = 5
    cw, ch = 151, 136
    gx, gy = 13, 12
    x0 = (W - (cols * cw + (cols - 1) * gx)) / 2      # 28.5
    y0 = 82
    tile_bg = "#181430" if dark else "#FFFFFF"
    tilts = [-0.9, 0.7, -0.5, 0.8, -0.7, 0.7, -0.8, 0.5, -0.6, 0.8]

    for i, item in enumerate(stack[:10]):
        r, c = divmod(i, cols)
        x = x0 + c * (cw + gx)
        y = y0 + r * (ch + gy)
        acc_key = ACCENTS2[i % len(ACCENTS2)]
        acc = t[acc_key]
        glyph = BLK if acc_key in INK_GLYPH else "#FFFFFF"
        tilt = tilts[i % 10]
        out.append(f'<g transform="rotate({tilt} {x + cw / 2:.1f} {y + ch / 2:.1f})">')
        if not still:
            out.append(f'<g class="cardIn" style="animation-delay:{0.08 + i * 0.05:.2f}s">')
        out.append(f'<rect x="{x + 4:.1f}" y="{y + 4:.1f}" width="{cw}" height="{ch}" rx="11" fill="{ink}" opacity=".9"/>')
        out.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{cw}" height="{ch}" rx="11" fill="{tile_bg}" stroke="{ink}" stroke-width="3.2"/>')
        out.append(f'<path d="M{x + cw - 46:.1f} {y + 3.2:.1f} H{x + cw - 12:.1f} A8.5 8.5 0 0 1 {x + cw - 3.2:.1f} {y + 12:.1f} V{y + 46:.1f} Z" fill="url(#htB)" opacity=".85"/>')
        out.append(d.text(x + cw - 10, y + 24.5, f"{i + 1:02d}", "bangers", 18, fill=ink, anchor="end", opacity=0.3))
        # icon tile
        ix, iy, ts = x + 11, y + 11, 42
        out.append(f'<rect x="{ix + 2.5:.1f}" y="{iy + 2.5:.1f}" width="{ts}" height="{ts}" rx="10" fill="{BLK}" opacity=".85"/>')
        out.append(f'<rect x="{ix:.1f}" y="{iy:.1f}" width="{ts}" height="{ts}" rx="10" fill="{acc}" stroke="{BLK}" stroke-width="2.4"/>')
        out.append(_draw_icon(item["icon"], ix + ts / 2, iy + ts / 2, 25, glyph))

        # name (Anton; wraps to two balanced lines when too long for one)
        name = item["name"]
        nw = cw - 22
        need = _fit("anton", name, nw - len(name) * 0.3, 21.5, 1)
        if need >= 17.5:
            out.append(d.text(x + 11 + 2.2, y + 86 + 2.2, name, "anton", need, fill=acc, opacity=0.6))
            out.append(d.text(x + 11, y + 86, name, "anton", need, fill=ink, ls=0.3))
        else:
            words = name.split()
            best = min(
                ((" ".join(words[:k]), " ".join(words[k:])) for k in range(1, len(words))),
                key=lambda pair: max(text_w("anton", pair[0], 1), text_w("anton", pair[1], 1)),
            )
            mx = max(text_w("anton", best[0], 1), text_w("anton", best[1], 1))
            nsize = min(19.5, (nw - 10) / mx)
            for li, ln in enumerate(best):
                base = y + 77 + li * 20.5
                out.append(d.text(x + 11 + 2, base + 2, ln, "anton", nsize, fill=acc, opacity=0.6))
                out.append(d.text(x + 11, base, ln, "anton", nsize, fill=ink, ls=0.25))

        role = item["role"].upper()
        rsize = _fit("jetbrains700", role, nw - len(role) * 0.4, 9.4, 8.2)
        out.append(d.text(x + 11, y + 121, role, "jetbrains700", rsize, fill=t["muted"], ls=0.4))
        out.append("</g></g>" if not still else "</g>")

    out.append("</g>")  # clip
    d.add("".join(out))

    if not still:
        d.style(
            ".cardIn{animation:cardIn .5s cubic-bezier(.2,.9,.3,1) both}"
            "@keyframes cardIn{from{opacity:0;transform:translateY(12px)}to{opacity:1;transform:translateY(0)}}"
            ".bpBlink{animation:bpBlink 1.5s steps(1,end) infinite}"
            "@keyframes bpBlink{0%,60%{opacity:1}61%,100%{opacity:.2}}"
        )

    return d.finish(
        "Web Arsenal — the tech stack",
        "Comic panel titled WEB ARSENAL with ten tool cards: "
        + ", ".join(f"{s['name']} ({s['role']})" for s in stack[:10]) + ".",
    )


# ---------------------------------------------------------------------------
# THE CITY NEVER SLEEPS (864 x 372)
# ---------------------------------------------------------------------------

def build_city2(t: dict, stats: dict, still: bool = False) -> str:
    W, H = 864, 372
    d = Doc(t, W, H, still)
    dark = t["mode"] == "dark"
    ink = t["ink"]

    if dark:
        s0, s1, s2, horizon = "#05040F", "#150D3C", "#341466", "#7A2A8F"
        far_col, far_op = "#1B1145", 0.9
        tower_fill, tower_edge = "#080614", "#FFFFFF"
        orb1, orb2, orb_glow = "#FFFFFF", "#B7A6FF", "#8E6BFF"
        star_col = "#FFFFFF"
        win_off = "#2A1F5E"
        window_cols = ["#FFE14D", "#28E6FF", "#FF3D9A", "#FFE9C4"]
        beam_col = "#DCCBFF"
        street = "#070513"
        grid_col = "#28E6FF"
    else:
        s0, s1, s2, horizon = "#16166B", "#3E2FBE", "#C93F7C", "#FFA45C"
        far_col, far_op = "#2E2488", 0.86
        tower_fill, tower_edge = "#0A0820", "#FFFFFF"
        orb1, orb2, orb_glow = "#FFF3A6", "#FFB13B", "#FF8A1F"
        star_col = "#FFF3D6"
        win_off = "#2C2468"
        window_cols = ["#FFD23F", "#FFE9A8", "#FF7A1A", "#FFFFFF", "#00D4F5"]
        beam_col = "#FFF0B8"
        street = "#080718"
        grid_col = "#FFE9C4"

    SKY_BOT = 324      # caption band starts
    BASE_Y = 288       # tower baseline / street top
    shadow = t["magenta"] if dark else t["red"]

    d.define(
        f'<linearGradient id="cSky" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0" stop-color="{s0}"/><stop offset=".48" stop-color="{s1}"/>'
        f'<stop offset=".82" stop-color="{s2}"/><stop offset="1" stop-color="{horizon}"/></linearGradient>'
        f'<radialGradient id="cHorizon" cx=".5" cy="1" r=".8">'
        f'<stop offset="0" stop-color="{horizon}" stop-opacity=".85"/><stop offset=".55" stop-color="{s2}" stop-opacity=".25"/>'
        f'<stop offset="1" stop-color="{s2}" stop-opacity="0"/></radialGradient>'
        f'<radialGradient id="cOrb" cx=".4" cy=".35" r=".8">'
        f'<stop offset="0" stop-color="{orb1}"/><stop offset="1" stop-color="{orb2}"/></radialGradient>'
        f'<radialGradient id="cOrbGlow" cx=".5" cy=".5" r=".5">'
        f'<stop offset="0" stop-color="{orb_glow}" stop-opacity=".55"/><stop offset="1" stop-color="{orb_glow}" stop-opacity="0"/></radialGradient>'
        f'<linearGradient id="cBeam" x1="0" y1="1" x2="0" y2="0">'
        f'<stop offset="0" stop-color="{beam_col}" stop-opacity=".8"/><stop offset=".55" stop-color="{beam_col}" stop-opacity=".3"/>'
        f'<stop offset="1" stop-color="{beam_col}" stop-opacity="0"/></linearGradient>'
    )
    d.define(halftone_def("htC", star_col if dark else "#FFFFFF", 10, 2.2, 32, opacity=0.10))
    d.define(halftone_def("htO", orb2, 8, 2.0, 28, opacity=0.38))
    d.define('<clipPath id="cClip"><rect x="3" y="3" width="852" height="358" rx="14"/></clipPath>')
    d.define('<clipPath id="cOrbClip"><circle cx="614" cy="94" r="48"/></clipPath>')

    out: list[str] = []
    out.append(f'<rect x="8" y="8" width="852" height="358" rx="16" fill="{shadow}"/>')
    out.append(f'<rect x="3" y="3" width="852" height="358" rx="14" fill="{street}" stroke="{ink}" stroke-width="4.5"/>')
    out.append('<g clip-path="url(#cClip)">')

    # ---- sky ----
    out.append(f'<rect x="3" y="3" width="852" height="{SKY_BOT - 3}" fill="url(#cSky)"/>')
    out.append(f'<rect x="3" y="120" width="852" height="{SKY_BOT - 120}" fill="url(#cHorizon)"/>')
    out.append(f'<rect x="3" y="3" width="852" height="108" fill="url(#htC)"/>')

    rnd = random.Random(77)
    if dark:
        for i in range(44):
            x = rnd.uniform(10, 856)
            y = rnd.uniform(10, 220)
            if (x - 614) ** 2 + (y - 94) ** 2 < 84 ** 2:
                continue
            r = rnd.choice([0.8, 1.0, 1.2, 1.5, 1.9])
            tw = "" if still else f' class="tw" style="animation-delay:{rnd.uniform(0, 3):.2f}s;animation-duration:{rnd.uniform(2.6, 4.6):.2f}s"'
            out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{star_col}" opacity="{rnd.uniform(.35, .9):.2f}"{tw}/>')
    else:
        for i, (cx, cy, sc, op) in enumerate([(140, 102, 0.72, .78), (396, 76, 0.55, .5), (770, 150, 0.62, .55), (508, 172, 0.42, .38)]):
            drift = "" if still else f' class="cloud{i % 2}"'
            out.append(
                f'<g transform="translate({cx} {cy}) scale({sc})" fill="#FFE1D2" opacity="{op}"{drift}>'
                '<path d="M-62 16 a20 20 0 0 1 10 -36 a26 26 0 0 1 46 -14 a24 24 0 0 1 44 8 a19 19 0 0 1 22 26 a16 16 0 0 1 -10 16 Z"/></g>'
            )

    # orb
    out.append(f'<circle cx="614" cy="94" r="112" fill="url(#cOrbGlow)" class="{"glow" if not still else ""}"/>')
    out.append(f'<circle cx="614" cy="94" r="48" fill="url(#cOrb)" stroke="{BLK}" stroke-width="4.5"/>')
    out.append('<rect x="562" y="42" width="104" height="104" fill="url(#htO)" clip-path="url(#cOrbClip)"/>')
    if dark:
        out.append('<g clip-path="url(#cOrbClip)" fill="#6F5DC0" opacity=".42">'
                   '<circle cx="594" cy="78" r="10"/><circle cx="623" cy="111" r="14"/><circle cx="641" cy="74" r="6.5"/></g>')

    # ---- far decorative skyline ----
    rndf = random.Random(5)
    fx = 3
    far = []
    while fx < 858:
        fw = rndf.randint(17, 38)
        fh = rndf.randint(20, 66)
        far.append(f'<rect x="{fx}" y="{BASE_Y - fh}" width="{fw}" height="{fh + 4}"/>')
        if rndf.random() < 0.3:
            far.append(f'<rect x="{fx + fw * 0.35:.0f}" y="{BASE_Y - fh - 8}" width="{fw * 0.3:.0f}" height="8"/>')
        if rndf.random() < 0.25:
            far.append(f'<line x1="{fx + fw * 0.5:.0f}" y1="{BASE_Y - fh}" x2="{fx + fw * 0.5:.0f}" y2="{BASE_Y - fh - 17}" stroke="{far_col}" stroke-width="1.8"/>')
        fx += fw + rndf.randint(0, 6)
    out.append(f'<g fill="{far_col}" opacity="{far_op}">' + "".join(far) + "</g>")
    rndw = random.Random(15)
    for i in range(72):
        wx = rndw.uniform(10, 852)
        wy = rndw.uniform(BASE_Y - 54, BASE_Y - 7)
        out.append(f'<rect x="{wx:.1f}" y="{wy:.1f}" width="2.1" height="2.6" fill="{rndw.choice(window_cols)}" opacity="{rndw.uniform(.18, .5):.2f}"/>')

    # ---- data towers: one per week ----
    weeks = stats.get("weeks", [])
    n = len(weeks)
    X_L, X_R = 40, 826
    slot = (X_R - X_L) / max(1, n)
    tw = min(13.2, slot - 1.4)
    max_week = max([w["count"] for w in weeks] + [1])
    top_i = max(range(n), key=lambda i: (weeks[i]["count"], i)) if weeks else 0

    towers: list[str] = []
    tall_x = None
    tall_top = None
    for i, wk in enumerate(weeks):
        cx = X_L + slot * i + (slot - tw) / 2
        cnt = wk["count"]
        rnd_i = random.Random(500 + i)
        if cnt > 0:
            h = 10 + 166 * (cnt / max_week) ** 0.7
        else:
            h = rnd_i.randint(9, 20)
        top = BASE_Y - h
        fill = tower_fill
        if cnt > 0:
            towers.append(f'<rect x="{cx:.1f}" y="{top:.1f}" width="{tw:.1f}" height="{h:.1f}" fill="{fill}" stroke="{tower_edge}" stroke-opacity=".16" stroke-width="1"/>')
        else:
            towers.append(f'<rect x="{cx:.1f}" y="{top:.1f}" width="{tw:.1f}" height="{h:.1f}" fill="{fill}" opacity=".82"/>')
        if cnt > 0:
            mid = cx + tw / 2
            if rnd_i.random() < 0.55 or i == top_i:
                ant_h = 20 if i == top_i else rnd_i.randint(7, 12)
                towers.append(f'<line x1="{mid:.1f}" y1="{top:.1f}" x2="{mid:.1f}" y2="{top - ant_h:.1f}" stroke="{fill}" stroke-width="2"/>')
                towers.append(f'<circle cx="{mid:.1f}" cy="{top - ant_h - 2:.1f}" r="{2.8 if i == top_i else 2.0}" fill="{t["red"] if not dark else t["magenta"]}" class="{"blinkBeacon" if not still else ""}"/>')
            if i == top_i:
                towers.append(f'<rect x="{cx + 2:.1f}" y="{top - 5:.1f}" width="{tw - 4:.1f}" height="5" fill="{fill}"/>')
                out_glow = t["cyan"] if dark else t["yellow"]
                towers.append(f'<rect x="{cx - 1.5:.1f}" y="{top:.1f}" width="{tw + 3:.1f}" height="{h:.1f}" fill="none" stroke="{out_glow}" stroke-width="1.5" opacity=".85"/>')
                tall_x, tall_top = cx, top

            # windows: 2 columns
            cols = 2
            cell_w, cell_h, gap_x = 2.9, 2.7, 1.3
            pad_x = (tw - (cols * cell_w + gap_x)) / 2
            row_h = 5.2
            rows = int((h - 9) // row_h)
            cells = [(r, c) for r in range(rows) for c in range(cols)]
            rnd_i.shuffle(cells)
            lit = set(cells[: min(cnt, len(cells))])
            for r in range(rows):
                wy = top + 7 + r * row_h
                for c in range(cols):
                    wx = cx + pad_x + c * (cell_w + gap_x)
                    if (r, c) in lit:
                        col = window_cols[(r * 3 + c + i) % len(window_cols)]
                        towers.append(f'<rect x="{wx:.1f}" y="{wy:.1f}" width="{cell_w}" height="{cell_h}" fill="{col}"/>')
                    else:
                        towers.append(f'<rect x="{wx:.1f}" y="{wy:.1f}" width="{cell_w}" height="{cell_h}" fill="{win_off}" opacity=".55"/>')
    out.append('<g>' + "".join(towers) + '</g>')

    # ---- searchlight from the tallest tower ----
    if tall_x is not None:
        bx, by = tall_x + tw / 2, tall_top
        if still:
            out.append(f'<g transform="translate({bx:.1f} {by:.1f}) rotate(-19)">'
                       f'<polygon points="0,0 -22,-252 22,-252" fill="url(#cBeam)" opacity=".9"/></g>')
        else:
            out.append(f'<g transform="translate({bx:.1f} {by:.1f})">'
                       '<g><animateTransform attributeName="transform" type="rotate" values="-24;14;-24" '
                       'keyTimes="0;0.5;1" calcMode="spline" keySplines="0.42 0 0.58 1;0.42 0 0.58 1" dur="9s" repeatCount="indefinite"/>'
                       f'<polygon points="0,0 -22,-252 22,-252" fill="url(#cBeam)" opacity=".9"/></g></g>')
        out.append(f'<circle cx="{bx:.1f}" cy="{by - 17:.1f}" r="3.2" fill="none" stroke="{beam_col}" stroke-width="1.2" opacity=".8"/>')

    # ---- dangling spider on silk ----
    if tall_x is not None:
        sx = tall_x - 14
        bob = "" if still else (
            '<animateTransform attributeName="transform" type="translate" additive="sum" values="0 0;0 12;0 0" '
            'keyTimes="0;0.5;1" calcMode="spline" keySplines="0.42 0 0.58 1;0.42 0 0.58 1" dur="4.4s" repeatCount="indefinite"/>'
        )
        thread_h = 42.0
        # additive="sum" is essential: a plain translate would override the base transform and teleport the spider to x=0
        out.append(f'<g transform="translate({sx:.1f} 3)">{bob}'
                   f'<line x1="0" y1="0" x2="0" y2="{thread_h}" stroke="{CREAM}" stroke-width="1.5" opacity=".9"/>'
                   f'{spider_small(0, thread_h + 10, 24, "#F5F2FF", 180)}</g>')

    # ---- street band + month labels ----
    out.append(f'<rect x="3" y="{BASE_Y}" width="852" height="{SKY_BOT - BASE_Y}" fill="{street}"/>')
    out.append(f'<line x1="3" y1="{BASE_Y}" x2="856" y2="{BASE_Y}" stroke="{grid_col}" stroke-width="1.3" opacity=".45"/>')
    for wi, lab in stats.get("month_marks", []):
        mx = X_L + slot * wi + slot / 2
        out.append(f'<line x1="{mx - slot * 2 + 0.8:.1f}" y1="{BASE_Y}" x2="{mx - slot * 2 + 0.8:.1f}" y2="{BASE_Y + 5.4}" stroke="{grid_col}" stroke-width="1.2" opacity=".55"/>')
        if mx < 824:
            out.append(d.text(mx, BASE_Y + 17.5, lab, "jetbrains700", 9.6, fill=CREAM, anchor="middle", ls=0.9, opacity=0.9))

    # ---- top-left title block ----
    tab_txt = "CITY DESK"
    bx0, by0 = 22, 14
    tab_w = text_w("bangers", tab_txt, 16.5, 1.2) + 22
    out.append(f'<polygon points="{bx0 + 4},{by0} {bx0 + tab_w + 4:.1f},{by0} {bx0 + tab_w:.1f},{by0 + 25} {bx0},{by0 + 25}" fill="{t["red"] if not dark else t["magenta"]}"/>')
    out.append(f'<polygon points="{bx0 + 2},{by0 - 3} {bx0 + tab_w + 2:.1f},{by0 - 3} {bx0 + tab_w - 2:.1f},{by0 + 22} {bx0 - 2},{by0 + 22}" fill="{BLK}"/>')
    out.append(d.text(bx0 + tab_w / 2, by0 + 14, tab_txt, "bangers", 16.5, fill=t["yellow"], anchor="middle", ls=1.2))
    title = "THE CITY NEVER SLEEPS"
    tsize = 32
    tx, ty = bx0, by0 + 58        # baseline 72
    out.append(d.text(tx + 3.5, ty + 3.5, title, "anton", tsize, fill=shadow, ls=0.6,
                      extra=f'stroke="{BLK}" stroke-width="5" paint-order="stroke" stroke-linejoin="round"'))
    out.append(d.text(tx, ty, title, "anton", tsize, fill="#FFFFFF" if dark else "#FFF6E4", ls=0.6,
                      extra=f'stroke="{BLK}" stroke-width="5" paint-order="stroke" stroke-linejoin="round"'))
    out.append(d.text(bx0 + 1.5, ty + 15.5, "EVERY LIT WINDOW IS A CONTRIBUTION · ONE TOWER PER WEEK", "jetbrains700", 9.8,
                      fill=CREAM, ls=0.8,
                      extra=f'stroke="{BLK}" stroke-width="4.5" paint-order="stroke" stroke-linejoin="round"'))

    # ---- bottom caption band ----
    b = stats.get("busiest")
    chunks = [
        (f"{stats['total']}", "CONTRIBUTIONS"),
        (f"{stats['active_days']}", "ACTIVE DAYS"),
        (f"{stats['streak']}", "DAY STREAK"),
        (f"{b['count'] if b else 0}", "BUSIEST DAY · " + (b["date"][5:].replace("-", "/") if b else "—")),
        (f"{stats['days']}", "DAYS TRACKED"),
    ]
    out.append(f'<rect x="3" y="{SKY_BOT}" width="852" height="{361 - SKY_BOT}" fill="{BLK}"/>')
    cw = 852 / len(chunks)
    for i, (num, lab) in enumerate(chunks):
        cx = 3 + cw * i + 16
        out.append(d.text(cx, SKY_BOT + 25.5, num, "bangers", 23, fill=t["yellow"] if i == 0 else (t["cyan"] if dark else CREAM), ls=0.7))
        nw = text_w("bangers", num, 23, 0.7)
        avail_l = cw - 16 - nw - 7 - 12
        lsize = _fit("jetbrains700", lab, avail_l - len(lab) * 0.4, 9.3, 7.6)
        out.append(d.text(cx + nw + 7, SKY_BOT + 24, lab, "jetbrains700", lsize, fill=CREAM, ls=0.4, opacity=0.92))
        if i:
            out.append(f'<line x1="{3 + cw * i:.1f}" y1="{SKY_BOT + 10}" x2="{3 + cw * i:.1f}" y2="{SKY_BOT + 27}" stroke="{CREAM}" stroke-width="1" opacity=".28"/>')

    out.append("</g>")  # clip
    out.append(f'<rect x="3" y="3" width="852" height="358" rx="14" fill="none" stroke="{ink}" stroke-width="4.5"/>')
    d.add("".join(out))

    if not still:
        d.style(
            ".tw{animation:tw 3.2s ease-in-out infinite}"
            "@keyframes tw{0%,100%{opacity:.25}50%{opacity:1}}"
            ".glow{animation:glow 5.5s ease-in-out infinite}"
            "@keyframes glow{0%,100%{opacity:.7}50%{opacity:1}}"
            ".blinkBeacon{animation:beacon 1.4s steps(1,end) infinite}"
            "@keyframes beacon{0%,55%{opacity:1}56%,100%{opacity:.15}}"
            ".cloud0{animation:cloudA 26s ease-in-out infinite alternate}"
            ".cloud1{animation:cloudB 30s ease-in-out infinite alternate}"
            "@keyframes cloudA{from{transform:translateX(-12px)}to{transform:translateX(15px)}}"
            "@keyframes cloudB{from{transform:translateX(13px)}to{transform:translateX(-10px)}}"
        )

    desc = (
        "Comic-book night skyline where every building is one week of GitHub contributions. "
        f"{stats['total']} contributions across {stats['days']} days on {stats['active_days']} active days; "
        f"busiest day {b['date'] if b else 'n/a'} with {b['count'] if b else 0}; longest streak {stats['streak']} days. "
        "The tallest, glowing tower is the busiest week; a searchlight sweeps from its roof and a spider dangles on silk."
    )
    return d.finish("The City Never Sleeps — contribution skyline", desc)


if __name__ == "__main__":
    from build_meta import load_profile, load_data, compute_stats

    outdir = Path(__file__).resolve().parent.parent / "preview"
    prof = load_profile()
    gh, contrib = load_data()
    stats = compute_stats(contrib)
    print("weeks:", len(stats["weeks"]), "max week:", max(w["count"] for w in stats["weeks"]),
          "top idx:", max(range(len(stats["weeks"])), key=lambda i: stats["weeks"][i]["count"]) if stats["weeks"] else None,
          "busiest:", stats["busiest"])
    for mode in ("light", "dark"):
        t = THEMES[mode]
        (outdir / f"_ars2_{mode}.svg").write_text(build_arsenal2(t, prof["stack"], still=True), encoding="utf-8")
        (outdir / f"_ars2_a_{mode}.svg").write_text(build_arsenal2(t, prof["stack"], still=False), encoding="utf-8")
        (outdir / f"_city2_{mode}.svg").write_text(build_city2(t, stats, still=True), encoding="utf-8")
        (outdir / f"_city2_a_{mode}.svg").write_text(build_city2(t, stats, still=False), encoding="utf-8")
    html = (
        '<!doctype html><html><body style="margin:0;background:#222;padding:10px">'
        '<img src="_ars2_light.svg" style="width:864px;display:block;margin-bottom:10px">'
        '<img src="_ars2_dark.svg" style="width:864px;display:block;margin-bottom:10px">'
        '<img src="_city2_light.svg" style="width:864px;display:block;margin-bottom:10px">'
        '<img src="_city2_dark.svg" style="width:864px;display:block;margin-bottom:10px">'
        '</body></html>'
    )
    (outdir / "_web2.html").write_text(html, encoding="utf-8")
    print("web2 preview written")
