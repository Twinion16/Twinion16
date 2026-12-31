"""Web arsenal (tech stack) + 'The City Never Sleeps' (contribution skyline)."""
from __future__ import annotations

import math
import random
from pathlib import Path

import icons
from scene_work import fit_size
from svgkit import (
    Doc, THEMES, halftone_def, spider_emblem, spider_small, burst_points, barcode,
    text_w, wrap_text, esc,
)

ACCENTS = ["orange", "blue", "cyan", "yellow", "red", "purple", "magenta", "yellow2", "cyan", "red"]
DARK_GLYPH = {"orange", "cyan", "yellow", "yellow2"}


def _is_library_icon(name: str) -> bool:
    return (icons.ICON_DIR / f"{name}.svg").exists()


def _draw_icon(name: str, cx: float, cy: float, size: float, fill: str) -> str:
    if _is_library_icon(name):
        return icons.icon(name, cx, cy, size, fill)
    return icons.custom_icon(name, cx, cy, size, fill, stroke_w=2.0)


def corner_web(cx: float, cy: float, r_max: float, n_spokes: int, n_rings: int,
               angle0: float, angle1: float, color: str, opacity: float, sw: float = 1.6) -> str:
    """Fan of spiderweb spokes + sagging arcs from corner (cx, cy)."""
    angles = [angle0 + (angle1 - angle0) * i / max(1, n_spokes - 1) for i in range(n_spokes)]
    parts = [f'<g fill="none" stroke="{color}" stroke-width="{sw:g}" opacity="{opacity:g}" stroke-linecap="round">']
    for a in angles:
        parts.append(f'<line x1="{cx:.1f}" y1="{cy:.1f}" x2="{cx + r_max * math.cos(a):.1f}" y2="{cy + r_max * math.sin(a):.1f}"/>')
    for k in range(1, n_rings + 1):
        r = r_max * k / n_rings
        pts = [(cx + r * math.cos(a), cy + r * math.sin(a)) for a in angles]
        d = f"M{pts[0][0]:.1f} {pts[0][1]:.1f}"
        for i in range(1, len(pts)):
            mx, my = (pts[i - 1][0] + pts[i][0]) / 2, (pts[i - 1][1] + pts[i][1]) / 2
            qx, qy = cx + (mx - cx) * 0.9, cy + (my - cy) * 0.9
            d += f" Q{qx:.1f} {qy:.1f} {pts[i][0]:.1f} {pts[i][1]:.1f}"
        parts.append(f'<path d="{d}"/>')
    parts.append("</g>")
    return "".join(parts)


# ---------------------------------------------------------------------------
# ISSUE #03 — WEB ARSENAL
# ---------------------------------------------------------------------------

def build_arsenal(t: dict, stack: list[dict], still: bool = False) -> str:
    W, H = 1150, 470
    d = Doc(t, W, H, still)
    dark = t["mode"] == "dark"
    ink = t["ink"]
    paper = t["paper"]
    blk = "#0C0B16"
    cream = "#FFE9C4"
    shadow = t["magenta"] if dark else t["blue"]

    d.define(halftone_def("htA", ink, 10, 2.2, 32, opacity=0.10))
    d.define(halftone_def("htB", t["yellow"], 9, 2.0, 32, opacity=0.45))
    d.define('<clipPath id="aClip"><rect x="8" y="8" width="1128" height="446" rx="12"/></clipPath>')

    out = []
    # outer card
    out.append(f'<rect x="18" y="18" width="1124" height="444" rx="14" fill="{shadow}"/>')
    out.append(f'<rect x="8" y="8" width="1128" height="446" rx="12" fill="{paper}" stroke="{ink}" stroke-width="4.5"/>')
    out.append('<g clip-path="url(#aClip)">')
    # webs in opposite corners + halftone
    out.append(corner_web(1146, 18, 250, 7, 5, math.radians(96), math.radians(178), ink, 0.10, 1.8))
    out.append(corner_web(20, 462, 210, 6, 4, math.radians(-84), math.radians(-6), ink, 0.08, 1.6))
    out.append(f'<rect x="8" y="8" width="1128" height="446" fill="url(#htA)" opacity=".5"/>')

    # header
    hx = 40
    hy = 58
    tab_txt = "LOADOUT"
    tab_w = text_w("bangers", tab_txt, 22, 1.4) + 30
    out.append(f'<polygon points="{hx + 7},{hy - 30} {hx + tab_w + 7},{hy - 30} {hx + tab_w},{hy + 6} {hx},{hy + 6}" fill="{t["red"] if not dark else t["magenta"]}"/>')
    out.append(f'<polygon points="{hx + 4},{hy - 35} {hx + tab_w + 4},{hy - 35} {hx + tab_w - 4},{hy + 1} {hx - 4},{hy + 1}" fill="{blk}"/>')
    out.append(d.text(hx + tab_w / 2, hy - 11, tab_txt, "bangers", 22, fill=t["yellow"], anchor="middle", ls=1.2))

    title = "WEB ARSENAL"
    tsize = 44
    tx = hx + tab_w + 26
    out.append(d.text(tx + 4, hy + 4, title, "delagothic", tsize, fill=shadow))
    out.append(d.text(tx, hy, title, "delagothic", tsize, fill=ink))
    # right meta
    out.append(d.text(1110, 40, f"{len(stack)} STRANDS IN THE WEB", "jetbrains700", 13, fill=ink, anchor="end", ls=1.0))
    out.append(d.text(1110, 58, "THE TOOLS BEHIND THE WEB-SLINGING", "jetbrains500", 11.5, fill=t["muted"], anchor="end", ls=0.7))
    # double rule
    out.append(f'<line x1="40" y1="76" x2="1110" y2="76" stroke="{ink}" stroke-width="3"/>')
    out.append(f'<line x1="40" y1="81" x2="800" y2="81" stroke="{ink}" stroke-width="1.2" opacity=".55"/>')

    # grid 5 x 2
    cols = 5
    card_w, card_h = 200, 142
    gx, gy = 20, 16
    x0 = (W - (cols * card_w + (cols - 1) * gx)) / 2
    y0 = 100
    tile_bg = "#FFFFFF" if not dark else "#181430"
    for i, item in enumerate(stack[:10]):
        r, c = divmod(i, cols)
        cx = x0 + c * (card_w + gx)
        cy = y0 + r * (card_h + gy)
        acc_key = ACCENTS[i % len(ACCENTS)]
        acc = t[acc_key]
        glyph = blk if acc_key in DARK_GLYPH else "#FFFFFF"
        tilt = [-1.3, 0.9, -0.7, 1.2, -1.0, 1.1, -0.9, 0.8, -1.2, 1.0][i % 10]
        out.append(f'<g transform="rotate({tilt} {cx + card_w / 2:.1f} {cy + card_h / 2:.1f})">')
        if not still:
            out.append(f'<g class="cardIn" style="animation-delay:{0.08 + i * 0.055:.2f}s">')
        # shadow + card
        out.append(f'<rect x="{cx + 5:.1f}" y="{cy + 5:.1f}" width="{card_w}" height="{card_h}" rx="12" fill="{ink}" opacity=".9"/>')
        out.append(f'<rect x="{cx:.1f}" y="{cy:.1f}" width="{card_w}" height="{card_h}" rx="12" fill="{tile_bg}" stroke="{ink}" stroke-width="3.6"/>')
        # halftone corner + index
        out.append(f'<path d="M{cx + card_w - 62:.1f} {cy + 3.6:.1f} H{cx + card_w - 14:.1f} A10 10 0 0 1 {cx + card_w - 3.6:.1f} {cy + 14:.1f} V{cy + 62:.1f} Z" fill="url(#htB)" opacity=".9"/>')
        out.append(d.text(cx + card_w - 16, cy + 34, f"{i + 1:02d}", "bangers", 24, fill=ink, anchor="end", opacity=0.28))
        # icon tile
        ix, iy, ts = cx + 14, cy + 14, 56
        out.append(f'<rect x="{ix + 3:.1f}" y="{iy + 3:.1f}" width="{ts}" height="{ts}" rx="13" fill="{blk}" opacity=".85"/>')
        out.append(f'<rect x="{ix:.1f}" y="{iy:.1f}" width="{ts}" height="{ts}" rx="13" fill="{acc}" stroke="{blk}" stroke-width="3"/>')
        out.append(_draw_icon(item["icon"], ix + ts / 2, iy + ts / 2, 31, glyph))
        # name + role (long names wrap to two lines instead of shrinking past legibility)
        name = item["name"]
        nw = card_w - 30
        ny = cy + card_h - 40
        need = fit_size("delagothic", name, nw, 21, 1)
        shadow_col = acc if not dark else t["yellow"] if acc_key == "yellow2" else acc
        if need >= 13:
            out.append(d.text(cx + 15, ny + 2.5, name, "delagothic", need, fill=shadow_col, opacity=0.55))
            out.append(d.text(cx + 13, ny, name, "delagothic", need, fill=ink))
        else:
            words = name.split()
            best = min(
                ((" ".join(words[:k]), " ".join(words[k:])) for k in range(1, len(words))),
                key=lambda pair: max(text_w("delagothic", pair[0], 1), text_w("delagothic", pair[1], 1)),
            )
            nsize = min(16.0, nw / max(text_w("delagothic", best[0], 1), text_w("delagothic", best[1], 1)))
            for li, ln in enumerate(best):
                base = ny - 11 + li * 17.5
                out.append(d.text(cx + 15, base + 2.4, ln, "delagothic", nsize, fill=shadow_col, opacity=0.55))
                out.append(d.text(cx + 13, base, ln, "delagothic", nsize, fill=ink))
        role = item["role"].upper()
        out.append(d.text(cx + 14, cy + card_h - 16, role, "jetbrains700", 10.6, fill=t["muted"], ls=0.5))
        out.append("</g></g>" if not still else "</g>")

    out.append("</g>")  # clip
    d.add("".join(out))

    if not still:
        d.style(
            ".cardIn{animation:cardIn .5s cubic-bezier(.2,.9,.3,1) both}"
            "@keyframes cardIn{from{opacity:0;transform:translateY(12px)}to{opacity:1;transform:translateY(0)}}"
        )
    return d.finish(
        "Web Arsenal — the tech stack",
        "Comic panel titled WEB ARSENAL with ten tool cards: "
        + ", ".join(f"{s['name']} ({s['role']})" for s in stack[:10]) + ".",
    )


# ---------------------------------------------------------------------------
# ISSUE #04 — THE CITY NEVER SLEEPS (contribution skyline)
# ---------------------------------------------------------------------------

def build_city(t: dict, stats: dict, still: bool = False) -> str:
    W, H = 1150, 470
    d = Doc(t, W, H, still)
    dark = t["mode"] == "dark"
    ink = t["ink"]
    blk = "#0C0B16"
    cream = "#FFE9C4"
    shadow = t["magenta"] if dark else t["red"]

    # ---- sky palette (always a framed night/twilight scene) ----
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
    d.define(halftone_def("htC", star_col if dark else "#FFFFFF", 11, 2.4, 32, opacity=0.10))
    d.define(halftone_def("htO", orb2, 8, 2.2, 28, opacity=0.38))
    d.define('<clipPath id="cClip"><rect x="8" y="8" width="1128" height="448" rx="12"/></clipPath>')
    d.define('<clipPath id="cOrbClip"><circle cx="812" cy="118" r="62"/></clipPath>')

    out = []
    out.append(f'<rect x="18" y="18" width="1124" height="446" rx="14" fill="{shadow}"/>')
    out.append(f'<rect x="8" y="8" width="1128" height="448" rx="12" fill="{street}" stroke="{ink}" stroke-width="4.5"/>')
    out.append('<g clip-path="url(#cClip)">')

    # ---- sky ----
    SKY_BOT = 404  # street band starts
    BASE_Y = 356   # tower baseline
    out.append(f'<rect x="8" y="8" width="1128" height="{SKY_BOT - 8}" fill="url(#cSky)"/>')
    out.append(f'<rect x="8" y="150" width="1128" height="{SKY_BOT - 150}" fill="url(#cHorizon)"/>')
    out.append(f'<rect x="8" y="8" width="1128" height="130" fill="url(#htC)"/>')

    # stars / sparkles
    rnd = random.Random(77)
    if dark:
        for i in range(46):
            x = rnd.uniform(16, 1136)
            y = rnd.uniform(14, 280)
            if (x - 812) ** 2 + (y - 118) ** 2 < 100 ** 2:
                continue
            r = rnd.choice([0.9, 1.1, 1.4, 1.8, 2.2])
            tw = "" if still else f' class="tw" style="animation-delay:{rnd.uniform(0, 3):.2f}s;animation-duration:{rnd.uniform(2.6, 4.6):.2f}s"'
            out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{star_col}" opacity="{rnd.uniform(.35, .9):.2f}"{tw}/>')
    else:
        # comic clouds
        for i, (cx, cy, sc, op) in enumerate([(180, 128, 0.9, .8), (520, 92, 0.7, .55), (1010, 190, 0.8, .6), (660, 210, 0.55, .4)]):
            drift = "" if still else f' class="cloud{ i % 2 }"'
            out.append(
                f'<g transform="translate({cx} {cy}) scale({sc})" fill="#FFE1D2" opacity="{op}"{drift}>'
                '<path d="M-62 16 a20 20 0 0 1 10 -36 a26 26 0 0 1 46 -14 a24 24 0 0 1 44 8 a19 19 0 0 1 22 26 a16 16 0 0 1 -10 16 Z"/></g>'
            )

    # orb
    out.append(f'<circle cx="812" cy="118" r="140" fill="url(#cOrbGlow)" class="{"glow" if not still else ""}"/>')
    out.append(f'<circle cx="812" cy="118" r="62" fill="url(#cOrb)" stroke="{blk}" stroke-width="5"/>')
    out.append(f'<rect x="740" y="50" width="150" height="140" fill="url(#htO)" clip-path="url(#cOrbClip)"/>')
    if dark:
        out.append('<g clip-path="url(#cOrbClip)" fill="#6F5DC0" opacity=".42"><circle cx="786" cy="96" r="13"/><circle cx="824" cy="140" r="18"/><circle cx="848" cy="92" r="8"/></g>')

    # ---- far decorative skyline ----
    rndf = random.Random(5)
    fx = 8
    far = []
    while fx < 1140:
        fw = rndf.randint(22, 50)
        fh = rndf.randint(26, 88)
        far.append(f'<rect x="{fx}" y="{BASE_Y - fh}" width="{fw}" height="{fh + 4}"/>')
        if rndf.random() < 0.3:
            far.append(f'<rect x="{fx + fw * 0.35:.0f}" y="{BASE_Y - fh - 10}" width="{fw * 0.3:.0f}" height="10"/>')
        if rndf.random() < 0.25:
            far.append(f'<line x1="{fx + fw * 0.5:.0f}" y1="{BASE_Y - fh}" x2="{fx + fw * 0.5:.0f}" y2="{BASE_Y - fh - 22}" stroke="{far_col}" stroke-width="2"/>')
        fx += fw + rndf.randint(0, 8)
    out.append(f'<g fill="{far_col}" opacity="{far_op}">' + "".join(far) + "</g>")
    # tiny far windows
    rndw = random.Random(15)
    for i in range(90):
        wx = rndw.uniform(20, 1128)
        wy = rndw.uniform(BASE_Y - 70, BASE_Y - 8)
        op = rndw.uniform(.18, .5)
        out.append(f'<rect x="{wx:.1f}" y="{wy:.1f}" width="2.4" height="3" fill="{rndw.choice(window_cols)}" opacity="{op:.2f}"/>')

    # ---- data towers: one per week ----
    weeks = stats.get("weeks", [])
    n = len(weeks)
    X_L, X_R = 52, 1098
    slot = (X_R - X_L) / max(1, n)
    tw = min(18.0, slot - 2.2)
    max_week = max([w["count"] for w in weeks] + [1])
    top_i = max(range(n), key=lambda i: (weeks[i]["count"], i)) if weeks else 0

    towers = []
    beacon_pos = None
    tall_x = None
    tall_top = None
    for i, wk in enumerate(weeks):
        cx = X_L + slot * i + (slot - tw) / 2
        cnt = wk["count"]
        rnd_i = random.Random(500 + i)
        if cnt > 0:
            h = 12 + 216 * (cnt / max_week) ** 0.7
        else:
            h = rnd_i.randint(12, 26)
        top = BASE_Y - h
        fill = tower_fill
        stroke_w = 0
        if cnt > 0:
            towers.append(f'<rect x="{cx:.1f}" y="{top:.1f}" width="{tw:.1f}" height="{h:.1f}" fill="{fill}" stroke="{tower_edge}" stroke-opacity=".16" stroke-width="1.2"/>')
        else:
            towers.append(f'<rect x="{cx:.1f}" y="{top:.1f}" width="{tw:.1f}" height="{h:.1f}" fill="{fill}" opacity=".82"/>')
        # roof details
        if cnt > 0:
            mid = cx + tw / 2
            if rnd_i.random() < 0.55 or i == top_i:
                ant_h = 26 if i == top_i else rnd_i.randint(9, 16)
                towers.append(f'<line x1="{mid:.1f}" y1="{top:.1f}" x2="{mid:.1f}" y2="{top - ant_h:.1f}" stroke="{fill}" stroke-width="2.4"/>')
                beacon_pos = (mid, top - ant_h - 2)
                towers.append(f'<circle cx="{mid:.1f}" cy="{top - ant_h - 2:.1f}" r="{3.6 if i == top_i else 2.6}" fill="{t["red"] if not dark else t["magenta"]}" class="{"blinkBeacon" if not still else ""}"/>')
            if i == top_i:
                towers.append(f'<rect x="{cx + 2.5:.1f}" y="{top - 7:.1f}" width="{tw - 5:.1f}" height="7" fill="{fill}"/>')
                out_glow = t["cyan"] if dark else t["yellow"]
                towers.append(f'<rect x="{cx - 2:.1f}" y="{top:.1f}" width="{tw + 4:.1f}" height="{h:.1f}" fill="none" stroke="{out_glow}" stroke-width="1.8" opacity=".85"/>')
                tall_x, tall_top = cx, top

        # windows
        if cnt > 0:
            cols = 2
            cell_w, cell_h = 3.6, 3.4
            pad_x = (tw - (cols * cell_w + 2.2)) / 2
            rows = int((h - 12) // 6.6)
            cells = [(r, c) for r in range(rows) for c in range(cols)]
            rnd_i.shuffle(cells)
            lit = set(cells[: min(cnt, len(cells))])
            for r in range(rows):
                wy = top + 9 + r * 6.6
                for c in range(cols):
                    wx = cx + pad_x + c * (cell_w + 2.2)
                    if (r, c) in lit:
                        col = window_cols[(r * 3 + c + i) % len(window_cols)]
                        towers.append(f'<rect x="{wx:.1f}" y="{wy:.1f}" width="{cell_w}" height="{cell_h}" fill="{col}"/>')
                    else:
                        towers.append(f'<rect x="{wx:.1f}" y="{wy:.1f}" width="{cell_w}" height="{cell_h}" fill="{win_off}" opacity=".55"/>')
        if cnt > 0 and i == top_i:
            pass
    out.append('<g>' + "".join(towers) + '</g>')

    # ---- searchlight from the tallest tower ----
    if tall_x is not None:
        bx, by = tall_x + tw / 2, tall_top
        if still:
            out.append(f'<g transform="translate({bx:.1f} {by:.1f}) rotate(-19)">'
                       f'<polygon points="0,0 -30,-340 30,-340" fill="url(#cBeam)" opacity=".9"/></g>')
        else:
            out.append(f'<g transform="translate({bx:.1f} {by:.1f})">'
                       '<g><animateTransform attributeName="transform" type="rotate" values="-24;14;-24" '
                       'keyTimes="0;0.5;1" calcMode="spline" keySplines="0.42 0 0.58 1;0.42 0 0.58 1" dur="9s" repeatCount="indefinite"/>'
                       f'<polygon points="0,0 -30,-340 30,-340" fill="url(#cBeam)" opacity=".9"/></g></g>')
        out.append(f'<circle cx="{bx:.1f}" cy="{by - 22:.1f}" r="4" fill="none" stroke="{beam_col}" stroke-width="1.4" opacity=".8"/>')

    # ---- dangling spider on silk, left of the tall tower ----
    if tall_x is not None:
        sx = tall_x - 20
        bob = "" if still else (
            '<animateTransform attributeName="transform" type="translate" values="0 0;0 16;0 0" '
            'keyTimes="0;0.5;1" calcMode="spline" keySplines="0.42 0 0.58 1;0.42 0 0.58 1" dur="4.4s" repeatCount="indefinite"/>'
        )
        thread_h = 60.0
        out.append(f'<g transform="translate({sx:.1f} 8)">{bob}'
                   f'<line x1="0" y1="0" x2="0" y2="{thread_h}" stroke="{cream}" stroke-width="1.8" opacity=".9"/>'
                   f'{spider_small(0, thread_h + 13, 32, "#F5F2FF", 180)}</g>')

    # ---- street band + month labels ----
    out.append(f'<rect x="8" y="{BASE_Y}" width="1128" height="{SKY_BOT - BASE_Y}" fill="{street}"/>')
    out.append(f'<line x1="8" y1="{BASE_Y}" x2="1136" y2="{BASE_Y}" stroke="{grid_col}" stroke-width="1.5" opacity=".45"/>')
    for wi, lab in stats.get("month_marks", []):
        mx = X_L + slot * wi + slot / 2
        out.append(f'<line x1="{mx - slot * 2 + 1:.1f}" y1="{BASE_Y}" x2="{mx - slot * 2 + 1:.1f}" y2="{BASE_Y + 7}" stroke="{grid_col}" stroke-width="1.4" opacity=".55"/>')
        if mx < 1095:
            out.append(d.text(mx, BASE_Y + 22, lab, "jetbrains700", 11.5, fill=cream, anchor="middle", ls=1.0, opacity=0.9))

    # ---- top-left title block ----
    tab_txt = "CITY DESK"
    bx0, by0 = 36, 22
    tab_w = text_w("bangers", tab_txt, 22, 1.4) + 30
    out.append(f'<polygon points="{bx0 + 7},{by0} {bx0 + tab_w + 7},{by0} {bx0 + tab_w},{by0 + 36} {bx0},{by0 + 36}" fill="{t["red"] if not dark else t["magenta"]}"/>')
    out.append(f'<polygon points="{bx0 + 4},{by0 - 5} {bx0 + tab_w + 4},{by0 - 5} {bx0 + tab_w - 4},{by0 + 31} {bx0 - 4},{by0 + 31}" fill="{blk}"/>')
    out.append(d.text(bx0 + tab_w / 2, by0 + 19, tab_txt, "bangers", 22, fill=t["yellow"], anchor="middle", ls=1.2))
    title = "THE CITY NEVER SLEEPS"
    tsize = 40
    tx, ty = bx0, by0 + 80
    out.append(d.text(tx + 4, ty + 4, title, "delagothic", tsize, fill=shadow))
    out.append(d.text(tx, ty, title, "delagothic", tsize, fill="#FFFFFF" if dark else "#FFF6E4",
                      extra=f'stroke="{blk}" stroke-width="7" paint-order="stroke" stroke-linejoin="round"'))
    out.append(d.text(bx0 + 2, ty + 26, "EVERY LIT WINDOW IS A CONTRIBUTION · ONE TOWER PER WEEK", "jetbrains700", 12.5,
                      fill=cream, ls=1.1,
                      extra=f'stroke="{blk}" stroke-width="5" paint-order="stroke" stroke-linejoin="round"'))

    # ---- bottom caption band ----
    b = stats.get("busiest")
    cap = (
        f"{stats['total']} CONTRIBUTIONS IN {stats['days']} DAYS  ·  {stats['active_days']} ACTIVE DAYS  ·  "
        f"{stats['streak']}-DAY STREAK  ·  BUSIEST DAY {stats['busiest']['date'] if b else '—'}"
    )
    # keep it readable: build stat chunks
    chunks = [
        (f"{stats['total']}", "CONTRIBUTIONS"),
        (f"{stats['active_days']}", "ACTIVE DAYS"),
        (f"{stats['streak']}", "DAY STREAK"),
        (f"{b['count'] if b else 0}", "BUSIEST DAY · " + (b["date"][5:].replace("-", "/") if b else "—")),
        (f"{stats['days']}", "DAYS TRACKED"),
    ]
    out.append(f'<rect x="8" y="{SKY_BOT}" width="1128" height="52" fill="{blk}"/>')
    cw = 1128 / len(chunks)
    for i, (num, lab) in enumerate(chunks):
        cx = 8 + cw * i + 26
        out.append(d.text(cx, SKY_BOT + 33, num, "bangers", 27, fill=t["yellow"] if i == 0 else (t["cyan"] if dark else "#FFE9C4"), ls=0.8))
        nw = text_w("bangers", num, 27, 0.8)
        out.append(d.text(cx + nw + 9, SKY_BOT + 31, lab, "jetbrains700", 11, fill=cream, ls=0.6, opacity=0.92))
        if i:
            out.append(f'<line x1="{8 + cw * i:.1f}" y1="{SKY_BOT + 13}" x2="{8 + cw * i:.1f}" y2="{SKY_BOT + 39}" stroke="{cream}" stroke-width="1" opacity=".28"/>')

    out.append("</g>")  # clip
    out.append(f'<rect x="8" y="8" width="1128" height="448" rx="12" fill="none" stroke="{ink}" stroke-width="4.5"/>')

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
            "@keyframes cloudA{from{transform:translateX(-14px)}to{transform:translateX(18px)}}"
            "@keyframes cloudB{from{transform:translateX(16px)}to{transform:translateX(-12px)}}"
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
          "top idx:", max(range(len(stats["weeks"])), key=lambda i: stats["weeks"][i]["count"]))
    for mode in ("light", "dark"):
        t = THEMES[mode]
        (outdir / f"_arsenal_{mode}.svg").write_text(build_arsenal(t, prof["stack"], still=True), encoding="utf-8")
        (outdir / f"_city_{mode}.svg").write_text(build_city(t, stats, still=True), encoding="utf-8")
        (outdir / f"_city_a_{mode}.svg").write_text(build_city(t, stats, still=False), encoding="utf-8")
    html = (
        '<!doctype html><html><body style="margin:0;background:#222;padding:10px">'
        '<img src="_arsenal_light.svg" style="width:1150px;display:block;margin-bottom:10px">'
        '<img src="_arsenal_dark.svg" style="width:1150px;display:block;margin-bottom:10px">'
        '<img src="_city_light.svg" style="width:1150px;display:block;margin-bottom:10px">'
        '<img src="_city_dark.svg" style="width:1150px;display:block;margin-bottom:10px">'
        '</body></html>'
    )
    (outdir / "_web.html").write_text(html, encoding="utf-8")
    print("web preview written")
