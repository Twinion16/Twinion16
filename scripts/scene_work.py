"""Selected-work comic covers: MultiLink flagship cover + 'next arc' teasers."""
from __future__ import annotations

import math

from svgkit import (
    Doc, THEMES, halftone_def, spider_emblem, spider_small, burst_points, barcode,
    text_w, wrap_text, esc,
)


def fit_size(key: str, text: str, max_w: float, start: float = 90, min_size: float = 10) -> float:
    raw = text_w(key, text, 100)
    if raw <= 0:
        return start
    return max(min_size, min(start, max_w / raw * 100))


def _text_fit(d: Doc, x: float, y: float, s: str, key: str, max_w: float, start: float, fill: str,
              anchor: str = "start", ls: float | None = None, extra: str = "", min_size: float = 10) -> float:
    size = fit_size(key, s, max_w, start, min_size)
    d.add(d.text(x, y, s, key, size, fill=fill, anchor=anchor, ls=ls, extra=extra))
    return size


# ---------------------------------------------------------------------------
# ISSUE #01 — MULTILINK cover
# ---------------------------------------------------------------------------

def build_cover(t: dict, proj: dict, still: bool = False) -> str:
    W, H = 1150, 540
    d = Doc(t, W, H, still)
    dark = t["mode"] == "dark"
    ink = t["ink"]
    paper = t["paper"]
    blk = "#0C0B16"
    cream = "#FFE9C4"
    shadow = t["magenta"] if dark else t["red"]

    # ---------------- defs ----------------
    d.define(
        '<linearGradient id="artSky" x1="0" y1="0" x2="1" y2="1">'
        '<stop offset="0" stop-color="#070617"/><stop offset=".5" stop-color="#160D3C"/>'
        '<stop offset="1" stop-color="#3A1263"/></linearGradient>'
        '<radialGradient id="gateGlow" cx=".5" cy=".5" r=".5">'
        '<stop offset="0" stop-color="#28E6FF" stop-opacity=".5"/><stop offset=".55" stop-color="#7B3CFF" stop-opacity=".25"/>'
        '<stop offset="1" stop-color="#7B3CFF" stop-opacity="0"/></radialGradient>'
    )
    d.define(halftone_def("htW", "#FFFFFF", 10, 2.2, 32, opacity=0.13))
    d.define('<clipPath id="artClip"><rect x="22" y="22" width="664" height="496" rx="4"/></clipPath>')

    # pipe paths
    pipes = [
        ("p1", "M22 236 C132 236 150 330 288 330", "#28E6FF", "WI-FI"),
        ("p2", "M22 292 C112 292 168 330 288 330", "#FF3D9A", "USB TETHER A"),
        ("p3", "M22 400 C132 400 150 330 288 330", "#4DFFA6", "USB TETHER B"),
        ("p4", "M22 348 C112 348 168 330 288 330", "#FFE14D", "ETHERNET"),
    ]
    for pid, pd, col, _lab in pipes:
        d.define(f'<path id="{pid}" d="{pd}"/>')

    # braided output: 3 phase-shifted sine strands
    bx0, bx1, byc, amp, lam = 386, 600, 330, 11, 72
    braid = []
    for ph in (0, 2 * math.pi / 3, 4 * math.pi / 3):
        pts = []
        x = bx0
        while x <= bx1:
            y = byc + amp * math.sin(2 * math.pi * (x - bx0) / lam + ph)
            pts.append(f"{x},{y:.1f}")
            x += 6
        braid.append("M" + " L".join(pts))
    for i, bd in enumerate(braid):
        d.define(f'<path id="br{i}" d="{bd}"/>')
    # line from gate to braid start
    d.define('<path id="brIn" d="M386 330 L388 330"/>')

    out = []
    # ---------- outer card ----------
    out.append(f'<rect x="15" y="15" width="1128" height="516" rx="8" fill="{shadow}"/>')
    out.append(f'<rect x="6" y="6" width="1128" height="516" rx="8" fill="{paper}" stroke="{ink}" stroke-width="4.5"/>')

    # ---------- ART PANEL ----------
    out.append('<g clip-path="url(#artClip)">')
    out.append('<rect x="22" y="22" width="664" height="496" fill="url(#artSky)"/>')
    # halftone corners + retro grid floor
    out.append('<polygon points="22,22 380,22 250,140 22,140" fill="url(#htW)"/>')
    out.append('<rect x="22" y="420" width="664" height="98" fill="url(#htW)" opacity=".7"/>')
    grid = []
    for i in range(7):
        yy = 420 + i * i * 2.1
        grid.append(f'<line x1="22" y1="{yy:.1f}" x2="686" y2="{yy:.1f}" stroke="#28E6FF" stroke-width="1.3" opacity=".22"/>')
    for gx in range(-4, 16):
        x_top = 340 + gx * 36
        x_bot = 340 + gx * 86
        grid.append(f'<line x1="{x_top}" y1="420" x2="{x_bot}" y2="518" stroke="#28E6FF" stroke-width="1.3" opacity=".2"/>')
    out.append("".join(grid))
    # watermark spider
    out.append('<g opacity=".07" class="wm">' + spider_emblem(372, 286, 330, "#FFFFFF", angle=-10, stroke_scale=1.0) + '</g>')
    # glow behind gate
    out.append('<circle cx="322" cy="330" r="150" fill="url(#gateGlow)"/>')

    # art headline
    out.append(d.text(44, 108, "MANY LINKS.", "bangers", 60, fill="#FFE14D", ls=1.5,
                      extra='stroke="#070617" stroke-width="7" paint-order="stroke" stroke-linejoin="round"'))
    out.append(d.text(46, 166, "ONE WEB.", "bangers", 60, fill="#FFFFFF", ls=1.5,
                      extra='stroke="#070617" stroke-width="7" paint-order="stroke" stroke-linejoin="round"'))
    out.append(f'<rect x="46" y="180" width="150" height="5" fill="#FF3D9A" transform="rotate(-2 46 180)"/>')

    # input pipes
    for pid, pd, col, lab in pipes:
        out.append(f'<use href="#{pid}" xlink:href="#{pid}" fill="none" stroke="#05040F" stroke-width="15" stroke-linecap="round"/>')
        out.append(f'<use href="#{pid}" xlink:href="#{pid}" fill="none" stroke="{col}" stroke-width="8" stroke-linecap="round"/>')
        out.append(f'<use href="#{pid}" xlink:href="#{pid}" fill="none" stroke="#FFFFFF" stroke-width="3" stroke-linecap="round" stroke-dasharray="4 22" opacity=".9" class="flow"/>')
        # packets (motion only in the animated cut)
        if not still:
            out.append(f'<g><circle r="5.5" fill="#FFFFFF" stroke="#05040F" stroke-width="2"><animateMotion dur="2.2s" repeatCount="indefinite" begin="-{(len(out) % 7) * 0.31:.2f}s"><mpath href="#{pid}" xlink:href="#{pid}"/></animateMotion></circle></g>')
    # labels drawn separately (need text widths)
    lab_pos = {"p1": (40, 236 - 22), "p2": (40, 292 - 22), "p3": (40, 400 - 22), "p4": (40, 348 - 22)}
    for pid, pd, col, lab in pipes:
        lx, ly = lab_pos[pid]
        lw = text_w("jetbrains700", lab, 13.5) + 20
        out.append(f'<rect x="{lx}" y="{ly}" width="{lw:.1f}" height="22" rx="11" fill="#080718" stroke="{col}" stroke-width="2"/>')
        out.append(d.text(lx + lw / 2, ly + 15.5, lab, "jetbrains700", 13.5, fill=col, anchor="middle", ls=0.4))

    # bond gate
    out.append('<g transform="translate(322 330)">')
    out.append('<circle r="58" fill="#0B0920" stroke="#28E6FF" stroke-width="4"/>')
    out.append('<circle r="47" fill="none" stroke="#FF3D9A" stroke-width="3" stroke-dasharray="8 7" class="spin">'
               '<animateTransform attributeName="transform" type="rotate" from="0" to="360" dur="14s" repeatCount="indefinite"/></circle>' if not still else
               '<circle r="47" fill="none" stroke="#FF3D9A" stroke-width="3" stroke-dasharray="8 7"/>')
    out.append(spider_emblem(0, 0, 62, "#FFFFFF", angle=0))
    out.append('</g>')
    # gate caption
    out.append(f'<rect x="258" y="396" width="128" height="21" rx="4" fill="#080718" stroke="#28E6FF" stroke-width="1.6"/>')
    out.append(d.text(322, 411, "MULTIPATH HUB", "jetbrains700", 12.5, fill="#28E6FF", anchor="middle", ls=0.6))

    # output braid
    br_cols = ["#28E6FF", "#FF3D9A", "#FFFFFF"]
    for i, bd in enumerate(braid):
        out.append(f'<use href="#br{i}" xlink:href="#br{i}" fill="none" stroke="#05040F" stroke-width="11" stroke-linecap="round"/>')
    for i, bd in enumerate(braid):
        out.append(f'<use href="#br{i}" xlink:href="#br{i}" fill="none" stroke="{br_cols[i]}" stroke-width="5" stroke-linecap="round"/>')
    out.append(f'<use href="#br0" xlink:href="#br0" fill="none" stroke="#FFFFFF" stroke-width="2.4" stroke-linecap="round" stroke-dasharray="3 18" class="flow" opacity=".95"/>')

    # internet globe
    out.append('<g transform="translate(614 330)">')
    for rr, beg, op in [(34, "0s", ".8"), (34, "1.3s", ".7")]:
        if not still:
            out.append(f'<circle r="{rr}" fill="none" stroke="#28E6FF" stroke-width="3" opacity="0"><animate attributeName="r" values="34;62" dur="2.6s" begin="{beg}" repeatCount="indefinite"/><animate attributeName="opacity" values=".85;0" dur="2.6s" begin="{beg}" repeatCount="indefinite"/></circle>')
    out.append('<circle r="33" fill="#0B0920" stroke="#FFFFFF" stroke-width="4"/>')
    out.append('<ellipse rx="14" ry="31" fill="none" stroke="#28E6FF" stroke-width="2"/>')
    out.append('<path d="M-31 0 H31 M-26 -16 H26 M-26 16 H26" fill="none" stroke="#28E6FF" stroke-width="2"/>')
    out.append('</g>')
    chip_txt = "ONE BONDED LINK"
    chip_w = text_w("jetbrains700", chip_txt, 12, 0.5) + 22
    out.append(f'<rect x="{614 - chip_w / 2:.1f}" y="422" width="{chip_w:.1f}" height="21" rx="4" fill="#080718" stroke="#FFFFFF" stroke-width="1.4" opacity=".9"/>')
    out.append(d.text(614, 436.5, chip_txt, "jetbrains700", 12, fill="#FFFFFF", anchor="middle", ls=0.5))

    # open source burst sticker
    out.append('<g transform="rotate(11 636 84)">')
    out.append(f'<polygon points="{burst_points(636, 84, 50, 36, 13, seed=3, jitter=0.12)}" fill="#05040F" transform="translate(4 4)"/>')
    out.append(f'<polygon points="{burst_points(636, 84, 50, 36, 13, seed=3, jitter=0.12)}" fill="#FFE14D" stroke="#05040F" stroke-width="4" stroke-linejoin="round"/>')
    out.append(d.text(636, 80, "OPEN", "bangers", 19, fill=blk, anchor="middle", ls=1))
    out.append(d.text(636, 98, "SOURCE", "bangers", 19, fill="#E8233A", anchor="middle", ls=1))
    out.append('</g>')

    # bottom strip inside art
    out.append('<rect x="36" y="466" width="636" height="38" rx="4" fill="#070615" opacity=".92" stroke="#FFFFFF" stroke-width="1.3" stroke-opacity=".35"/>')
    out.append(d.text(354, 490, "WINDOWS 11 · WINTUN L3  →  ENCRYPTED UDP PATHS  →  LINUX TUN/NAT SERVER", "jetbrains700", 12.8, fill="#E9E5FF", anchor="middle", ls=0.2))
    out.append('</g>')  # art clip
    out.append('<rect x="22" y="22" width="664" height="496" rx="4" fill="none" stroke="#05040F" stroke-width="4"/>')

    # ---------- RIGHT CARD ----------
    out.append(f'<line x1="698" y1="22" x2="698" y2="518" stroke="{ink}" stroke-width="3.5" stroke-dasharray="1 0"/>')

    # issue tag
    out.append(f'<polygon points="726,44 856,44 848,84 718,84" fill="{blk}"/>')
    out.append(f'<polygon points="722,38 852,38 844,78 714,78" fill="{t["yellow"]}" stroke="{blk}" stroke-width="3.2" stroke-linejoin="round"/>')
    out.append(d.text(783, 64, f'ISSUE #{proj["issue"]}', "bangers", 25, fill=blk, anchor="middle", ls=1.2))
    out.append(d.text(1112, 56, "TWINION16 COMICS", "jetbrains700", 12.5, fill=ink, anchor="end", ls=0.8, opacity=.85))
    out.append(d.text(1112, 74, "EARTH-1610 · 2026", "jetbrains500", 11.5, fill=t["muted"], anchor="end", ls=0.6))

    # title
    tx, ty = 718, 142
    tsize = fit_size("delagothic", proj["title"], 350, 54)
    sh_col = t["magenta"] if dark else t["red"]
    out.append(d.text(tx + 5, ty + 5, proj["title"], "delagothic", tsize, fill=sh_col))
    out.append(d.text(tx, ty, proj["title"], "delagothic", tsize, fill=ink))

    # tagline (auto-fit inside the card's right column)
    tag = proj["tagline"]
    tag_size = 29.0
    while text_w("bangers", tag, tag_size, 1.5) > 366 and tag_size > 16:
        tag_size -= 0.5
    out.append(d.text(720, ty + 38, tag, "bangers", tag_size, fill=t["red"] if not dark else t["cyan"], ls=1.5))
    rule_y = ty + 54
    out.append(f'<line x1="718" y1="{rule_y}" x2="1112" y2="{rule_y}" stroke="{ink}" stroke-width="3"/>')
    out.append(f'<line x1="718" y1="{rule_y + 5}" x2="1112" y2="{rule_y + 5}" stroke="{ink}" stroke-width="1.2" opacity=".6"/>')

    # bullets
    cy = rule_y + 33
    accs = [t["red"] if not dark else t["cyan"], t["blue"] if not dark else t["magenta"], t["yellow2"] if not dark else t["yellow"], t["purple"] if not dark else t["purple"]]
    for i, b in enumerate(proj["bullets"]):
        lines = wrap_text("spacegrotesk500", b, 17, 356)
        out.append(f'<circle cx="{728}" cy="{cy - 5.5}" r="5" fill="{accs[i % len(accs)]}" stroke="{ink}" stroke-width="2"/>')
        for li, ln in enumerate(lines):
            out.append(d.text(744, cy + li * 21.5, ln, "spacegrotesk500", 17, fill=ink))
        cy += len(lines) * 21.5 + 9

    # stats bar
    bar_y = 438
    out.append(f'<rect x="716" y="{bar_y}" width="396" height="32" rx="4" fill="{blk}"/>')
    out.append(d.text(914, bar_y + 21, proj["stats_line"], "jetbrains700", 12.8, fill=cream, anchor="middle", ls=0.3))
    # barcode + footer
    out.append(barcode(718, 484, 128, 24, ink, seed=11))
    out.append(d.text(1112, 494, "TWINION16/MULTILINK", "jetbrains700", 12.5, fill=ink, anchor="end", ls=0.4))
    out.append(d.text(1112, 510, "FREE · OPEN SOURCE · RUST", "jetbrains500", 10.8, fill=t["muted"], anchor="end", ls=0.6))

    d.add("".join(out))
    if not still:
        d.style(
            ".flow{animation:flow 1.05s linear infinite}"
            "@keyframes flow{to{stroke-dashoffset:-26}}"
            ".spin{transform-box:fill-box;transform-origin:50% 50%;animation:spin 14s linear infinite}"
            "@keyframes spin{to{transform:rotate(360deg)}}"
            ".wm{animation:wmPulse 6.5s ease-in-out infinite}"
            "@keyframes wmPulse{0%,100%{opacity:.05}50%{opacity:.09}}"
        )
    title = f'MultiLink — Issue #{proj["issue"]} comic cover'
    desc = ("Comic-book cover: four coloured network links (Wi-Fi, USB tether A, USB tether B, Ethernet) "
            "flow into a multipath hub spider emblem and braid into one bonded strand to the internet. "
            f"Cover text: {proj['title']} — {proj['tagline']}. " + " ".join(proj["bullets"]) + " " + proj["stats_line"])
    return d.finish(title, desc)


# ---------------------------------------------------------------------------
# Teaser covers (next arc, in the lab)
# ---------------------------------------------------------------------------

def build_teaser(t: dict, kind: str, issue: str, title: str, subtitle: str, status: str = "IN DEVELOPMENT",
                 still: bool = False) -> str:
    W, H = 560, 300
    d = Doc(t, W, H, still)
    dark = t["mode"] == "dark"
    ink = t["ink"]
    paper = t["paper"]
    blk = "#0C0B16"
    accent = (t["cyan"] if dark else t["blue"]) if kind == "rag" else (t["magenta"] if dark else t["red"])
    accent2 = t["yellow"] if dark else t["yellow2"]
    shadow = accent

    d.define(halftone_def("htT", ink, 9, 1.9, 32, opacity=0.14))
    d.define(f'<clipPath id="tClip"><rect x="4" y="4" width="552" height="292" rx="10"/></clipPath>')

    out = []
    out.append(f'<rect x="13" y="13" width="540" height="280" rx="12" fill="{shadow}"/>')
    out.append(f'<rect x="4" y="4" width="540" height="280" rx="12" fill="{paper}" stroke="{ink}" stroke-width="4"/>')
    out.append('<g clip-path="url(#tClip)">')
    out.append(f'<polygon points="4,4 240,4 130,120 4,120" fill="url(#htT)"/>')
    out.append(f'<rect x="404" y="228" width="160" height="70" fill="url(#htT)" opacity=".8"/>')
    out.append('</g>')
    out.append(f'<rect x="14" y="14" width="520" height="260" rx="6" fill="none" stroke="{ink}" stroke-width="2" stroke-dasharray="8 7" opacity=".4"/>')

    # header
    out.append(f'<polygon points="30,26 122,26 116,56 24,56" fill="{blk}"/>')
    out.append(d.text(73, 47, f"ISSUE #{issue}", "bangers", 21, fill=t["yellow"], anchor="middle", ls=1))
    out.append(d.text(136, 47, "NEXT ARC", "jetbrains700", 13, fill=ink, ls=1.4, opacity=.85))
    # stamp
    out.append('<g transform="rotate(6 486 42)">')
    out.append(f'<rect x="436" y="28" width="102" height="28" rx="3" fill="none" stroke="{t["red"] if not dark else t["magenta"]}" stroke-width="2.6"/>')
    out.append(d.text(487, 47.5, "IN THE LAB", "bangers", 17, fill=t["red"] if not dark else t["magenta"], anchor="middle", ls=1.2))
    out.append('</g>')

    # ---------------- art ----------------
    if kind == "rag":
        # documents
        for i, (dx, dy, rot) in enumerate([(38, 168, -8), (74, 158, -2), (110, 170, 5)]):
            out.append(f'<g transform="rotate({rot} {dx + 34} {dy + 42})">')
            out.append(f'<rect x="{dx + 3}" y="{dy + 3}" width="68" height="86" rx="4" fill="{blk}" opacity=".85"/>')
            out.append(f'<rect x="{dx}" y="{dy}" width="68" height="86" rx="4" fill="#FFFFFF" stroke="{blk}" stroke-width="3"/>')
            for li in range(4):
                out.append(f'<line x1="{dx + 10}" y1="{dy + 18 + li * 13}" x2="{dx + 54 - (li % 2) * 12}" y2="{dy + 18 + li * 13}" stroke="{blk}" stroke-width="3" stroke-linecap="round" opacity=".55"/>')
            out.append('</g>')
            # highlight tick
            hx, hy = dx + 46, dy + 44
            out.append(f'<rect x="{hx}" y="{hy}" width="18" height="7" rx="2" fill="{accent}" opacity=".85"/>')
        # strands from docs to lens
        strands = ["M96 210 C150 196 160 180 186 164", "M132 206 C160 196 166 180 186 168", "M166 214 C178 196 180 184 190 172"]
        for i, sd in enumerate(strands):
            d.define(f'<path id="rs{i}" d="{sd}"/>')
            out.append(f'<use href="#rs{i}" xlink:href="#rs{i}" fill="none" stroke="{ink}" stroke-width="2.2" stroke-dasharray="5 5"{" class=\"flowS\"" if not still else ""} opacity=".8"/>')
            if not still:
                out.append(f'<circle r="3.6" fill="{accent}"><animateMotion dur="{1.5 + i * 0.4:.1f}s" repeatCount="indefinite" begin="-{i * 0.5:.1f}s"><mpath href="#rs{i}" xlink:href="#rs{i}"/></animateMotion></circle>')
        # lens
        out.append('<g transform="rotate(-14 230 158)">')
        out.append(f'<circle cx="230" cy="150" r="42" fill="#FFFFFF" fill-opacity=".08" stroke="{blk}" stroke-width="8"/>')
        out.append(f'<circle cx="230" cy="150" r="42" fill="#FFFFFF" fill-opacity=".92" stroke="{ink}" stroke-width="5"/>')
        out.append(f'<circle cx="230" cy="150" r="34" fill="none" stroke="{accent}" stroke-width="2.4" stroke-dasharray="5 5" opacity=".9"/>')
        out.append(spider_emblem(230, 150, 42, accent))
        out.append(f'<line x1="260" y1="182" x2="286" y2="212" stroke="{blk}" stroke-width="13" stroke-linecap="round"/>')
        out.append(f'<line x1="260" y1="182" x2="286" y2="212" stroke="{accent}" stroke-width="7" stroke-linecap="round"/>')
        out.append('</g>')
        # sparks
        for sx, sy, r in [(176, 104, 9), (288, 132, 6), (190, 226, 6)]:
            out.append(f'<path d="M{sx} {sy - r} L{sx + r * 0.28} {sy - r * 0.28} L{sx + r} {sy} L{sx + r * 0.28} {sy + r * 0.28} L{sx} {sy + r} L{sx - r * 0.28} {sy + r * 0.28} L{sx - r} {sy} L{sx - r * 0.28} {sy - r * 0.28} Z" fill="{accent2}"/>')
    else:
        # agent hub + satellites
        cx, cy = 160, 156
        sats = [(64, 96, "spark"), (262, 100, "wave"), (58, 218, "bolt"), (262, 218, "spark")]
        for i, (sx, sy, glyph) in enumerate(sats):
            d.define(f'<path id="as{i}" d="M{cx} {cy} L{sx} {sy}"/>')
            out.append(f'<use href="#as{i}" xlink:href="#as{i}" fill="none" stroke="{ink}" stroke-width="2.2" stroke-dasharray="5 5" opacity=".8"/>')
            if not still:
                out.append(f'<circle r="4.2" fill="{accent}"><animateMotion dur="{1.7 + i * 0.35:.1f}s" repeatCount="indefinite" begin="-{0.4 + i * 0.4:.1f}s"><mpath href="#as{i}" xlink:href="#as{i}"/></animateMotion></circle>')
        # orbit
        out.append(f'<ellipse cx="{cx}" cy="{cy}" rx="92" ry="34" fill="none" stroke="{accent}" stroke-width="2.4" stroke-dasharray="10 8" opacity=".8" transform="rotate(-18 {cx} {cy})"/>')
        # satellites
        for i, (sx, sy, glyph) in enumerate(sats):
            col = accent if i % 2 == 0 else accent2
            out.append(f'<circle cx="{sx + 3}" cy="{sy + 3}" r="21" fill="{blk}"/>')
            out.append(f'<circle cx="{sx}" cy="{sy}" r="21" fill="{paper}" stroke="{blk}" stroke-width="4"/>')
            if glyph == "spark":
                out.append(f'<path d="M{sx} {sy - 10} L{sx + 3} {sy - 3} L{sx + 10} {sy} L{sx + 3} {sy + 3} L{sx} {sy + 10} L{sx - 3} {sy + 3} L{sx - 10} {sy} L{sx - 3} {sy - 3} Z" fill="{col}"/>')
            elif glyph == "wave":
                out.append(f'<path d="M{sx - 11} {sy} q4 -10 8 0 t8 0 t8 0" fill="none" stroke="{col}" stroke-width="3.4" stroke-linecap="round"/>')
            else:
                out.append(f'<path d="M{sx + 2} {sy - 11} L{sx - 7} {sy + 1} H{sx} L{sx - 2} {sy + 11} L{sx + 7} {sy - 1} H{sx} Z" fill="{col}"/>')
        # center bot head
        out.append(f'<circle cx="{cx + 4}" cy="{cy + 4}" r="40" fill="{blk}"/>')
        out.append(f'<circle cx="{cx}" cy="{cy}" r="40" fill="{blk}" stroke="{accent}" stroke-width="4"/>')
        out.append('<g transform="translate(160 156)">')
        out.append(f'<path d="M0 -34 V-46" stroke="{accent}" stroke-width="5" stroke-linecap="round"/><circle cx="0" cy="-49" r="6" fill="{accent2}"/>')
        out.append(f'<rect x="-27" y="-14" width="54" height="36" rx="14" fill="#0B0A20" stroke="{accent}" stroke-width="4"/>')
        out.append(f'<path d="M-20 6 Q0 18 20 6" fill="none" stroke="{accent}" stroke-width="4" stroke-linecap="round"/>')
        out.append(f'<circle cx="-12" cy="2" r="6.5" fill="{accent2}"/><circle cx="12" cy="2" r="6.5" fill="{accent2}"/>')
        out.append(f'<path d="M-34 0 H-42 M34 0 H42" stroke="{accent}" stroke-width="4" stroke-linecap="round"/>')
        out.append('</g>')
        # capability chip, tucked under the hub between the satellites
        chip_txt = "TOOLS · MEMORY · PLANS"
        chip_w = text_w("jetbrains700", chip_txt, 9.6, 0.2) + 18
        out.append(f'<rect x="{160 - chip_w / 2:.1f}" y="223" width="{chip_w:.1f}" height="20" rx="10" fill="{blk}"/>')
        out.append(d.text(160, 236.6, chip_txt, "jetbrains700", 9.6, fill=t["yellow"], anchor="middle", ls=0.2))

    # ---------------- text block (right) ----------------
    rx = 312
    tsize = fit_size("delagothic", title, 208, 34)
    out.append(d.text(rx + 3, 116 + 3, title, "delagothic", tsize, fill=accent, opacity=.9))
    out.append(d.text(rx, 116, title, "delagothic", tsize, fill=ink))
    sub_lines = wrap_text("spacegrotesk500", subtitle, 15.4, 216)
    for i, ln in enumerate(sub_lines[:4]):
        out.append(d.text(rx, 146.5 + i * 20.4, ln, "spacegrotesk500", 15.4, fill=ink, opacity=.92))

    # ---------------- bottom status strip ----------------
    out.append(f'<line x1="24" y1="246" x2="536" y2="246" stroke="{ink}" stroke-width="2" opacity=".25"/>')
    out.append(d.text(26, 270, "STATUS", "jetbrains700", 12, fill=ink, opacity=.7, ls=1))
    # segmented progress
    for i in range(7):
        seg_col = accent if i < 3 else (accent2 if i == 3 else ink)
        op = 1 if i < 3 else (0.9 if i == 3 else 0.18)
        cls = ' class="blink"' if (i == 3 and not still) else ""
        out.append(f'<rect x="{82 + i * 22}" y="259" width="17" height="11" rx="2.5" fill="{seg_col}" opacity="{op}"{cls}/>')
    out.append(d.text(536, 270, status, "jetbrains700", 12.5, fill=ink, anchor="end", ls=0.8))

    d.add("".join(out))
    if not still:
        d.style(
            ".flowS{animation:flowS 1.1s linear infinite}"
            "@keyframes flowS{to{stroke-dashoffset:-20}}"
            ".blink{animation:blink 1.2s steps(1,end) infinite}"
            "@keyframes blink{0%,55%{opacity:.95}56%,100%{opacity:.2}}"
        )
    svg = d.finish(
        f"{title} — Issue #{issue} teaser cover",
        f"Upcoming issue teaser: {title}. {subtitle} Status: {status}. Part of the next arc, not yet released.",
    )
    return svg.replace('width="560" height="300"', 'width="392" height="210"', 1)


if __name__ == "__main__":
    from pathlib import Path
    from build_meta import sample_project

    outdir = Path(__file__).resolve().parent.parent / "preview"
    proj = sample_project()
    for mode in ("light", "dark"):
        t = THEMES[mode]
        (outdir / f"_cover_{mode}.svg").write_text(build_cover(t, proj, still=True), encoding="utf-8")
        (outdir / f"_cover_a_{mode}.svg").write_text(build_cover(t, proj, still=False), encoding="utf-8")
        for kind, iss, title, sub in [
            ("rag", "02", "RAG ENGINE", "Retrieval that reads between the lines — hybrid search, grounded answers, honest evals."),
            ("agents", "03", "AGENTS", "Tools that act on what they find — planning, memory and guarded actions."),
        ]:
            (outdir / f"_teaser_{kind}_{mode}.svg").write_text(
                build_teaser(t, kind, iss, title, sub, still=True), encoding="utf-8")
    html = (
        '<!doctype html><html><body style="margin:0;background:#222;padding:10px">'
        '<img src="_cover_light.svg" style="width:1150px;display:block;margin-bottom:10px">'
        '<img src="_cover_dark.svg" style="width:1150px;display:block;margin-bottom:10px">'
        '<div style="display:flex;gap:10px;flex-wrap:wrap">'
        '<img src="_teaser_rag_light.svg" style="width:560px"><img src="_teaser_agents_light.svg" style="width:560px">'
        '<img src="_teaser_rag_dark.svg" style="width:560px"><img src="_teaser_agents_dark.svg" style="width:560px">'
        '</div></body></html>'
    )
    (outdir / "_work.html").write_text(html, encoding="utf-8")
    print("work preview written")
