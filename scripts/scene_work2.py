"""V2 selected-work scenes, drawn natively at 864 px.

- build_cover  : ISSUE #01 — MULTILINK comic cover (864 x 428)
- build_cover2 : ISSUE #02 — PASTEPIGEON comic cover (864 x 428)
- build_bench  : NEXT ARC — in-the-lab strip replacing the two old teasers (864 x 98)
"""
from __future__ import annotations

import math

import icons
from svgkit import Doc, THEMES, halftone_def, spider_emblem, burst_points, barcode, text_w, wrap_text, esc

BLK = "#0C0B16"


def _dev_icon(kind: str, cx: float, cy: float, size: float, col: str, sw: float = 2.1) -> str:
    """Tiny device glyphs (24x24 grid) for the PastePigeon cover."""
    s = size / 24.0
    if kind == "monitor":
        body = (f'<rect x="2" y="3.5" width="20" height="13.5" rx="2" fill="none" stroke="{col}" stroke-width="{sw}"/>'
                f'<path d="M12 17 V20.5 M7 20.5 H17" fill="none" stroke="{col}" stroke-width="{sw}" stroke-linecap="round"/>')
    elif kind == "phone":
        body = (f'<rect x="7" y="1.8" width="10" height="20.4" rx="2.4" fill="none" stroke="{col}" stroke-width="{sw}"/>'
                f'<path d="M10.4 5 H13.6" stroke="{col}" stroke-width="{sw}" stroke-linecap="round"/>'
                f'<circle cx="12" cy="18.4" r="1.1" fill="{col}"/>')
    else:  # terminal
        body = (f'<rect x="2" y="4" width="20" height="16" rx="2.2" fill="none" stroke="{col}" stroke-width="{sw}"/>'
                f'<path d="M6 9.4 L9.6 12 L6 14.6 M11.8 15 H16.6" fill="none" stroke="{col}" stroke-width="{sw}" '
                'stroke-linecap="round" stroke-linejoin="round"/>')
    return f'<g transform="translate({cx - size / 2:.2f} {cy - size / 2:.2f}) scale({s:.4f})">{body}</g>'


def _fit(key: str, s: str, max_w: float, start: float, min_size: float = 8.0) -> float:
    raw = text_w(key, s, 100)
    if raw <= 0:
        return start
    return max(min_size, min(start, max_w / raw * 100))


def _star(cx: float, cy: float, r: float, fill: str, op: float = 0.95) -> str:
    k = r * 0.28
    pts = [(cx, cy - r), (cx + k, cy - k), (cx + r, cy), (cx + k, cy + k),
           (cx, cy + r), (cx - k, cy + k), (cx - r, cy), (cx - k, cy - k)]
    return f'<polygon points="{" ".join(f"{x:.1f},{y:.1f}" for x, y in pts)}" fill="{fill}" opacity="{op}"/>'


# ---------------------------------------------------------------------------
# ISSUE #01 — MULTILINK cover (864 x 428)
# ---------------------------------------------------------------------------

def build_cover(t: dict, proj: dict, still: bool = False) -> str:
    W, H = 864, 428
    d = Doc(t, W, H, still)
    dark = t["mode"] == "dark"
    ink = t["ink"]
    paper = "#0B0A16" if dark else "#FFF6E4"
    cream = "#FFE9C4"
    shadow = t["magenta"] if dark else t["blue"]
    title_sh = "#28E6FF" if dark else "#E8233A"
    accent_tag = "#28E6FF" if dark else "#E8233A"

    d.define(
        '<linearGradient id="artSky" x1="0" y1="0" x2="1" y2="1">'
        '<stop offset="0" stop-color="#070617"/><stop offset=".5" stop-color="#160D3C"/>'
        '<stop offset="1" stop-color="#3A1263"/></linearGradient>'
        '<radialGradient id="gateGlow" cx=".5" cy=".5" r=".5">'
        '<stop offset="0" stop-color="#28E6FF" stop-opacity=".5"/><stop offset=".55" stop-color="#7B3CFF" stop-opacity=".25"/>'
        '<stop offset="1" stop-color="#7B3CFF" stop-opacity="0"/></radialGradient>'
    )
    d.define(halftone_def("htW", "#FFFFFF", 9, 2.0, 32, opacity=0.13))
    d.define('<clipPath id="cardClip"><rect x="3" y="3" width="852" height="416" rx="14"/></clipPath>')
    d.define('<clipPath id="artClip"><rect x="3" y="3" width="515" height="416"/></clipPath>')

    # --- pipe geometry ---
    pipes = [
        ("p1", "M3 170 C 78 170 104 252 164 252", "#28E6FF", "WI-FI", 14, 140),
        ("p2", "M3 212 C 70 212 104 252 164 252", "#FF3D9A", "USB TETHER A", 14, 180),
        ("p3", "M3 288 C 70 288 104 252 164 252", "#FFE14D", "ETHERNET", 14, 258),
        ("p4", "M3 326 C 84 326 104 252 164 252", "#4DFFA6", "USB TETHER B", 14, 294),
    ]
    for pid, pd, _col, _lab, _lx, _ly in pipes:
        d.define(f'<path id="{pid}" d="{pd}"/>')

    # output braid: 3 phase-shifted sine strands
    bx0, bx1, byc, amp, lam = 262, 406, 252, 9.5, 54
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

    out: list[str] = []
    # card + offset shadow
    out.append(f'<rect x="8" y="8" width="852" height="416" rx="14" fill="{shadow}"/>')
    out.append(f'<rect x="3" y="3" width="852" height="416" rx="14" fill="{paper}" stroke="{ink}" stroke-width="4.5"/>')

    out.append('<g clip-path="url(#cardClip)">')

    # ======================= ART PANEL =======================
    out.append('<g clip-path="url(#artClip)">')
    out.append('<rect x="3" y="3" width="515" height="416" fill="url(#artSky)"/>')
    # halftone corners + retro grid floor
    out.append('<polygon points="3,3 330,3 220,120 3,120" fill="url(#htW)"/>')
    out.append('<rect x="3" y="344" width="515" height="75" fill="url(#htW)" opacity=".7"/>')
    grid = []
    for i in range(6):
        yy = 344 + i * i * 2.3
        grid.append(f'<line x1="3" y1="{yy:.1f}" x2="518" y2="{yy:.1f}" stroke="#28E6FF" stroke-width="1.2" opacity=".22"/>')
    for gx in range(-4, 14):
        x_top = 258 + gx * 28
        x_bot = 258 + gx * 68
        grid.append(f'<line x1="{x_top}" y1="344" x2="{x_bot}" y2="419" stroke="#28E6FF" stroke-width="1.2" opacity=".2"/>')
    out.append("".join(grid))
    # watermark spider
    out.append('<g opacity=".075" class="wm">' + spider_emblem(262, 232, 300, "#FFFFFF", angle=-10, stroke_scale=1.0) + '</g>')
    # glow behind hub
    out.append('<circle cx="208" cy="252" r="128" fill="url(#gateGlow)"/>')

    # art headline
    out.append(d.text(26, 80, "MANY LINKS.", "bangers", 42, fill="#FFE14D", ls=1.2,
                      extra='stroke="#070617" stroke-width="5.5" paint-order="stroke" stroke-linejoin="round"'))
    out.append(d.text(28, 122, "ONE WEB.", "bangers", 42, fill="#FFFFFF", ls=1.2,
                      extra='stroke="#070617" stroke-width="5.5" paint-order="stroke" stroke-linejoin="round"'))
    out.append(f'<rect x="30" y="133" width="118" height="4.5" fill="#FF3D9A" transform="rotate(-2 30 133)"/>')

    # sparkles
    for i, (sx, sy, sr, col) in enumerate([(332, 52, 5.5, "#FFE14D"), (376, 118, 4.5, "#FFFFFF"),
                                            (318, 152, 4, "#28E6FF"), (330, 300, 4.5, "#FF3D9A")]):
        cls = ' class="tw"' if not still else ""
        style = f' style="animation-delay:{i * 0.5:.2f}s"' if not still else ""
        out.append(f'<g{cls}{style}>{_star(sx, sy, sr, col)}</g>')

    # input pipes
    for pid, _pd, col, _lab, _lx, _ly in pipes:
        out.append(f'<use href="#{pid}" xlink:href="#{pid}" fill="none" stroke="#05040F" stroke-width="12.5" stroke-linecap="round"/>')
        out.append(f'<use href="#{pid}" xlink:href="#{pid}" fill="none" stroke="{col}" stroke-width="6.6" stroke-linecap="round"/>')
        out.append(f'<use href="#{pid}" xlink:href="#{pid}" fill="none" stroke="#FFFFFF" stroke-width="2.4" stroke-linecap="round" stroke-dasharray="3 19" opacity=".9" class="flow"/>')
        if not still:
            out.append(f'<circle r="4.6" fill="#FFFFFF" stroke="#05040F" stroke-width="1.8"><animateMotion dur="2.2s" repeatCount="indefinite" begin="-{len(out) % 7 * 0.31:.2f}s"><mpath href="#{pid}" xlink:href="#{pid}"/></animateMotion></circle>')
    # pipe label pills
    for _pid, _pd, col, lab, lx, ly in pipes:
        lw = text_w("jetbrains700", lab, 10.8, 0.3) + 18
        out.append(f'<rect x="{lx}" y="{ly}" width="{lw:.1f}" height="20" rx="10" fill="#080718" stroke="{col}" stroke-width="1.8"/>')
        out.append(d.text(lx + lw / 2, ly + 13.8, lab, "jetbrains700", 10.8, fill=col, anchor="middle", ls=0.3))

    # bond gate (multipath hub)
    out.append('<g transform="translate(208 252)">')
    out.append('<circle r="46" fill="#0B0920" stroke="#28E6FF" stroke-width="3.5"/>')
    out.append('<circle r="36" fill="none" stroke="#FF3D9A" stroke-width="2.4" stroke-dasharray="7 6" class="spin"/>')
    out.append(spider_emblem(0, 0, 50, "#FFFFFF", angle=0))
    out.append('</g>')
    hub_txt = "MULTIPATH HUB"
    hub_w = text_w("jetbrains700", hub_txt, 9.8, 0.4) + 16
    out.append(f'<rect x="{208 - hub_w / 2:.1f}" y="304" width="{hub_w:.1f}" height="19" rx="4" fill="#080718" stroke="#28E6FF" stroke-width="1.5"/>')
    out.append(d.text(208, 317.3, hub_txt, "jetbrains700", 9.8, fill="#28E6FF", anchor="middle", ls=0.4))

    # output braid
    br_cols = ["#28E6FF", "#FF3D9A", "#FFFFFF"]
    for i, bd in enumerate(braid):
        out.append(f'<use href="#br{i}" xlink:href="#br{i}" fill="none" stroke="#05040F" stroke-width="9.5" stroke-linecap="round"/>')
    for i, bd in enumerate(braid):
        out.append(f'<use href="#br{i}" xlink:href="#br{i}" fill="none" stroke="{br_cols[i]}" stroke-width="4.4" stroke-linecap="round"/>')
    out.append('<use href="#br0" xlink:href="#br0" fill="none" stroke="#FFFFFF" stroke-width="2" stroke-linecap="round" stroke-dasharray="3 16" class="flow" opacity=".95"/>')
    out.append('<line x1="254" y1="252" x2="264" y2="252" stroke="#05040F" stroke-width="9.5" stroke-linecap="round"/>')
    out.append('<line x1="254" y1="252" x2="264" y2="252" stroke="#28E6FF" stroke-width="4.4" stroke-linecap="round"/>')

    # internet globe
    out.append('<g transform="translate(442 252)">')
    if not still:
        for rr, beg in [(28, "0s"), (28, "1.3s")]:
            out.append(f'<circle r="{rr}" fill="none" stroke="#28E6FF" stroke-width="2.6" opacity="0"><animate attributeName="r" values="28;54" dur="2.6s" begin="{beg}" repeatCount="indefinite"/><animate attributeName="opacity" values=".85;0" dur="2.6s" begin="{beg}" repeatCount="indefinite"/></circle>')
    out.append('<circle r="27" fill="#0B0920" stroke="#FFFFFF" stroke-width="3.5"/>')
    out.append('<ellipse rx="11.5" ry="25.5" fill="none" stroke="#28E6FF" stroke-width="1.8"/>')
    out.append('<path d="M-25 0 H25 M-21 -13 H21 M-21 13 H21" fill="none" stroke="#28E6FF" stroke-width="1.8"/>')
    out.append('</g>')
    chip_txt = "ONE BONDED LINK"
    chip_w = text_w("jetbrains700", chip_txt, 9.8, 0.4) + 16
    out.append(f'<rect x="{442 - chip_w / 2:.1f}" y="296" width="{chip_w:.1f}" height="19" rx="4" fill="#080718" stroke="#FFFFFF" stroke-width="1.3" opacity=".95"/>')
    out.append(d.text(442, 309.3, chip_txt, "jetbrains700", 9.8, fill="#FFFFFF", anchor="middle", ls=0.4))

    # open source burst sticker
    out.append('<g transform="rotate(10 452 66)">')
    out.append(f'<polygon points="{burst_points(452, 66, 41, 28, 13, seed=3, jitter=0.12)}" fill="#05040F" transform="translate(3.5 3.5)"/>')
    out.append(f'<polygon points="{burst_points(452, 66, 41, 28, 13, seed=3, jitter=0.12)}" fill="#FFE14D" stroke="#05040F" stroke-width="3.5" stroke-linejoin="round"/>')
    out.append(d.text(452, 64.5, "OPEN", "bangers", 15.5, fill=BLK, anchor="middle", ls=0.8))
    out.append(d.text(452, 79.5, "SOURCE", "bangers", 15.5, fill="#E8233A", anchor="middle", ls=0.8))
    out.append('</g>')

    # bottom strip inside art
    out.append('<rect x="16" y="378" width="488" height="28" rx="4" fill="#070615" opacity=".92" stroke="#FFFFFF" stroke-width="1.2" stroke-opacity=".35"/>')
    strip_txt = "WINDOWS 11 · WINTUN L3  →  ENCRYPTED UDP PATHS  →  LINUX TUN/NAT SERVER"
    ssize = _fit("jetbrains700", strip_txt, 464, 10.5, 8)
    out.append(d.text(260, 396.3, strip_txt, "jetbrains700", ssize, fill="#E9E5FF", anchor="middle", ls=0.2))
    out.append('</g>')  # art clip
    out.append(f'<line x1="518" y1="3" x2="518" y2="419" stroke="{ink}" stroke-width="4.5"/>')

    # ======================= INFO PANEL =======================
    x0, x1 = 536, 839
    pw = x1 - x0

    # issue tab + small meta
    txx, tyy = x0 - 4, 18
    out.append(f'<polygon points="{txx + 4},{tyy + 3} {txx + 102},{tyy + 3} {txx + 95},{tyy + 30} {txx - 3},{tyy + 30}" fill="{BLK}"/>')
    out.append(f'<polygon points="{txx},{tyy} {txx + 98},{tyy} {txx + 91},{tyy + 27} {txx - 7},{tyy + 27}" fill="{t["yellow"] if not dark else t["yellow"]}" stroke="{BLK}" stroke-width="3" stroke-linejoin="round"/>')
    out.append(d.text(txx + 45, tyy + 19.6, f'ISSUE #{proj["issue"]}', "bangers", 18.5, fill=BLK, anchor="middle", ls=1.0))
    out.append(d.text(x1, 30, "TWINION16 COMICS", "jetbrains700", 9.6, fill=ink, anchor="end", ls=0.8, opacity=.85))
    out.append(d.text(x1, 44, "EARTH-1610 · OPEN SOURCE", "jetbrains500", 8.8, fill=t["muted"], anchor="end", ls=0.6))

    # title
    title = proj["title"]
    tsize = _fit("anton", title, pw, 78, 40)
    nbase = 128
    out.append(d.text(x0 + 4, nbase + 4, title, "anton", tsize, fill=title_sh, ls=0.6))
    out.append(d.text(x0, nbase, title, "anton", tsize, fill=ink, ls=0.6))

    # tagline
    tag = proj["tagline"]
    tags = _fit("bangers", tag, pw, 23.5, 13)
    out.append(d.text(x0, 157, tag, "bangers", tags, fill=accent_tag, ls=1.0))

    # rules
    out.append(f'<line x1="{x0}" y1="170" x2="{x1}" y2="170" stroke="{ink}" stroke-width="3"/>')
    out.append(f'<line x1="{x0}" y1="175" x2="{x1}" y2="175" stroke="{ink}" stroke-width="1.1" opacity=".6"/>')

    # bullets — auto-shrink a touch if needed so they always clear the stats bar
    cy = 198.0
    bsize = 14.8
    lh = 19.2
    while True:
        wrapped = [wrap_text("spacegrotesk500", b, bsize, pw - 17) for b in proj["bullets"]]
        if sum(len(w) for w in wrapped) <= 6 or bsize <= 12.6:
            break
        bsize -= 0.2
    lh = round(bsize * 1.3, 1)
    accs = [t["red"] if not dark else t["cyan"], t["blue"] if not dark else t["magenta"], t["yellow2"] if not dark else t["yellow"]]
    for i, b in enumerate(proj["bullets"]):
        lines = wrapped[i]
        out.append(f'<circle cx="{x0 + 4.5}" cy="{cy - bsize * 0.33:.1f}" r="4.4" fill="{accs[i % len(accs)]}" stroke="{ink}" stroke-width="1.8"/>')
        for li, ln in enumerate(lines):
            out.append(d.text(x0 + 17, cy + li * lh, ln, "spacegrotesk500", bsize, fill=ink))
        cy += len(lines) * lh + 6.5

    # stats bar
    bar_y = min(342, max(326, cy + 4))
    out.append(f'<rect x="{x0}" y="{bar_y:.1f}" width="{pw}" height="28" rx="4" fill="{BLK}"/>')
    st = proj["stats_line"]
    ssz = _fit("jetbrains700", st, pw - 18, 10.6, 8)
    out.append(d.text(x0 + pw / 2, bar_y + 18.4, st, "jetbrains700", ssz, fill=cream, anchor="middle", ls=0.3))

    # barcode + meta footer
    out.append(barcode(x0, 390, 104, 22, ink, seed=11))
    out.append(d.text(x0 + 116, 398, f'TWINION16/{proj["repo"].upper()}', "jetbrains700", 10.4, fill=ink, ls=0.4))
    note = "OPEN SOURCE · " + proj.get("stats_note", "").upper()
    out.append(d.text(x0 + 116, 412, note, "jetbrains500", 9.2, fill=t["muted"], ls=0.5))

    out.append('</g>')  # card clip
    d.add("".join(out))

    if not still:
        d.style(
            ".flow{animation:flow 1.05s linear infinite}"
            "@keyframes flow{to{stroke-dashoffset:-22}}"
            ".spin{transform-box:fill-box;transform-origin:50% 50%;animation:spin 14s linear infinite}"
            "@keyframes spin{to{transform:rotate(360deg)}}"
            ".wm{animation:wmPulse 6.5s ease-in-out infinite}"
            "@keyframes wmPulse{0%,100%{opacity:.06}50%{opacity:.1}}"
            ".tw{animation:tw 3.6s ease-in-out infinite}"
            "@keyframes tw{0%,100%{opacity:.3}50%{opacity:1}}"
        )

    title_txt = f'MultiLink — Issue #{proj["issue"]} comic cover'
    desc = ("Comic-book cover: four coloured network links (Wi-Fi, USB tether A, Ethernet, USB tether B) "
            "flow into a multipath hub spider emblem and braid into one bonded strand to the internet. "
            f"Cover text: {proj['title']} — {proj['tagline']}. " + " ".join(proj["bullets"]) + " " + proj["stats_line"])
    return d.finish(title_txt, desc)


# ---------------------------------------------------------------------------
# ISSUE #02 — PASTEPIGEON cover (864 x 428)
# ---------------------------------------------------------------------------

def build_cover2(t: dict, proj: dict, still: bool = False) -> str:
    W, H = 864, 428
    d = Doc(t, W, H, still)
    dark = t["mode"] == "dark"
    ink = t["ink"]
    paper = "#0B0A16" if dark else "#FFF6E4"
    cream = "#FFE9C4"
    shadow = t["magenta"] if dark else t["blue"]
    title_sh = "#FFE14D" if dark else "#E6297F"       # warm yellow in the dark, comic magenta in the light
    tab_fill = "#28E6FF" if dark else "#00B4D8"
    art_bg = "#05101F"

    d.define(
        '<linearGradient id="pSky" x1="0" y1="0" x2="1" y2="1">'
        '<stop offset="0" stop-color="#05101F"/><stop offset=".5" stop-color="#0C2547"/>'
        '<stop offset="1" stop-color="#34135E"/></linearGradient>'
        '<radialGradient id="pGlow" cx=".5" cy=".5" r=".5">'
        '<stop offset="0" stop-color="#28E6FF" stop-opacity=".5"/><stop offset=".55" stop-color="#FF3D9A" stop-opacity=".22"/>'
        '<stop offset="1" stop-color="#FF3D9A" stop-opacity="0"/></radialGradient>'
    )
    d.define(halftone_def("htP", "#FFFFFF", 9, 2.0, 32, opacity=0.13))
    d.define('<clipPath id="cardClip"><rect x="3" y="3" width="852" height="416" rx="14"/></clipPath>')
    d.define('<clipPath id="artClip"><rect x="3" y="3" width="515" height="416"/></clipPath>')

    # three wires fanning out of the encrypted channel to the three device rows
    lock_x, lock_y = 216, 236
    rows = [
        ("monitor", "WINDOWS", "tray · auto-capture", "#28E6FF", 120),
        ("phone", "ANDROID", "scaffold · no sync", "#FF3D9A", 206),
        ("terminal", "PIGEON CLI", "headless · LAN sync", "#FFE14D", 292),
    ]
    row_x, row_w, row_h = 338, 166, 54
    wires = []
    for i, (_, _, _, _, ry) in enumerate(rows):
        cy = ry + row_h / 2
        if i == 1:
            wd = f"M{lock_x + 30} {lock_y} C 286 {lock_y} 292 {cy} {row_x} {cy}"
        else:
            wd = f"M{lock_x + 30} {lock_y} C 294 {lock_y} 286 {cy} {row_x} {cy}"
        wires.append(wd)
        d.define(f'<path id="pw{i}" d="{wd}"/>')

    out: list[str] = []
    out.append(f'<rect x="8" y="8" width="852" height="416" rx="14" fill="{shadow}"/>')
    out.append(f'<rect x="3" y="3" width="852" height="416" rx="14" fill="{paper}" stroke="{ink}" stroke-width="4.5"/>')
    out.append('<g clip-path="url(#cardClip)">')

    # ======================= ART PANEL =======================
    out.append('<g clip-path="url(#artClip)">')
    out.append('<rect x="3" y="3" width="515" height="416" fill="url(#pSky)"/>')
    out.append('<polygon points="3,3 330,3 220,120 3,120" fill="url(#htP)"/>')
    out.append('<rect x="3" y="344" width="515" height="75" fill="url(#htP)" opacity=".7"/>')
    grid = []
    for i in range(6):
        yy = 344 + i * i * 2.3
        grid.append(f'<line x1="3" y1="{yy:.1f}" x2="518" y2="{yy:.1f}" stroke="#28E6FF" stroke-width="1.2" opacity=".22"/>')
    for gx in range(-4, 14):
        x_top = 258 + gx * 28
        x_bot = 258 + gx * 68
        grid.append(f'<line x1="{x_top}" y1="344" x2="{x_bot}" y2="419" stroke="#28E6FF" stroke-width="1.2" opacity=".2"/>')
    out.append("".join(grid))
    # watermark spider (series identity)
    out.append('<g opacity=".075" class="wm">' + spider_emblem(262, 232, 300, "#FFFFFF", angle=-10, stroke_scale=1.0) + '</g>')
    out.append(f'<circle cx="{lock_x}" cy="{lock_y}" r="112" fill="url(#pGlow)"/>')

    # art headline
    out.append(d.text(26, 80, "COPY ONCE.", "bangers", 42, fill="#FFE14D", ls=1.2,
                      extra=f'stroke="{art_bg}" stroke-width="5.5" paint-order="stroke" stroke-linejoin="round"'))
    out.append(d.text(28, 122, "PASTE ANYWHERE.", "bangers", 42, fill="#FFFFFF", ls=1.2,
                      extra=f'stroke="{art_bg}" stroke-width="5.5" paint-order="stroke" stroke-linejoin="round"'))
    out.append(f'<rect x="30" y="133" width="118" height="4.5" fill="#FF3D9A" transform="rotate(-2 30 133)"/>')

    # sparkles
    for i, (sx, sy, sr, col) in enumerate([(330, 52, 5.5, "#FFE14D"), (376, 118, 4.5, "#FFFFFF"),
                                            (312, 166, 4, "#28E6FF"), (300, 300, 4.5, "#FF3D9A")]):
        cls = ' class="tw"' if not still else ""
        style = f' style="animation-delay:{i * 0.5:.2f}s"' if not still else ""
        out.append(f'<g{cls}{style}>{_star(sx, sy, sr, col)}</g>')

    # clipboard mock (left)
    out.append('<g transform="rotate(-4 100 236)">')
    out.append(f'<rect x="61" y="190" width="80" height="96" rx="9" fill="#0B0920" stroke="#28E6FF" stroke-width="3.2"/>')
    out.append(f'<rect x="84" y="180" width="34" height="17" rx="4" fill="#28E6FF" stroke="{art_bg}" stroke-width="2.4"/>')
    out.append(f'<line x1="93" y1="188.5" x2="109" y2="188.5" stroke="{art_bg}" stroke-width="2.4" stroke-linecap="round"/>')
    # three copied items: the top one is "copied" (filled), the rest sit in history
    out.append(f'<rect x="70" y="206" width="62" height="17" rx="3.5" fill="#28E6FF"/>')
    out.append(f'<rect x="76" y="211" width="36" height="2.6" rx="1.3" fill="{art_bg}"/><rect x="76" y="216" width="24" height="2.4" rx="1.2" fill="{art_bg}" opacity=".75"/>')
    out.append('<rect x="70" y="228" width="62" height="17" rx="3.5" fill="#0F1E40" stroke="#28E6FF" stroke-width="1"/>')
    out.append(f'<rect x="76" y="233" width="42" height="2.6" rx="1.3" fill="{cream}"/><rect x="76" y="238" width="28" height="2.4" rx="1.2" fill="{cream}" opacity=".7"/>')
    out.append('<rect x="70" y="250" width="62" height="17" rx="3.5" fill="#0F1E40" stroke="#FF3D9A" stroke-width="1"/>')
    out.append(f'<rect x="76" y="255" width="38" height="2.6" rx="1.3" fill="#FF9AC6"/><rect x="76" y="260" width="22" height="2.4" rx="1.2" fill="#FF9AC6" opacity=".7"/>')
    # copied check badge
    out.append(f'<circle cx="137" cy="196" r="9" fill="#FFE14D" stroke="{art_bg}" stroke-width="2.2"/>')
    out.append(f'<path d="M132.5 196.2 L135.8 199.4 L141.6 192.8" fill="none" stroke="{art_bg}" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>')
    out.append('</g>')
    clip_lab = "CLIPBOARD"
    clip_w = text_w("jetbrains700", clip_lab, 9.8, 0.4) + 16
    out.append(f'<rect x="{100 - clip_w / 2:.1f}" y="296" width="{clip_w:.1f}" height="19" rx="4" fill="#080718" stroke="#28E6FF" stroke-width="1.5"/>')
    out.append(d.text(100, 309.3, clip_lab, "jetbrains700", 9.8, fill="#28E6FF", anchor="middle", ls=0.4))

    # wires: lock -> devices
    wire_cols = ["#28E6FF", "#FF3D9A", "#FFE14D"]
    for i, wd in enumerate(wires):
        out.append(f'<use href="#pw{i}" xlink:href="#pw{i}" fill="none" stroke="#05040F" stroke-width="9.5" stroke-linecap="round"/>')
    for i, wd in enumerate(wires):
        out.append(f'<use href="#pw{i}" xlink:href="#pw{i}" fill="none" stroke="{wire_cols[i]}" stroke-width="4.4" stroke-linecap="round"/>')
        out.append(f'<use href="#pw{i}" xlink:href="#pw{i}" fill="none" stroke="#FFFFFF" stroke-width="2" stroke-linecap="round" stroke-dasharray="3 16" class="flow" opacity=".9"/>')
        if not still:
            out.append(f'<circle r="4.2" fill="#FFFFFF" stroke="#05040F" stroke-width="1.6"><animateMotion dur="1.9s" repeatCount="indefinite" begin="-{i * 0.45:.2f}s"><mpath href="#pw{i}" xlink:href="#pw{i}"/></animateMotion></circle>')

    # encrypted channel badge (Noise XX)
    out.append(f'<g transform="translate({lock_x} {lock_y})">')
    out.append(f'<circle r="31" fill="#0B0920" stroke="#FFE14D" stroke-width="3.4"/>')
    out.append('<circle r="23" fill="none" stroke="#FF3D9A" stroke-width="2.4" stroke-dasharray="7 6" class="spin"/>')
    out.append(icons.custom_icon("lock", 0, 0, 27, "#FFE14D", stroke_w=2.2))
    out.append('</g>')
    enc_lab = "NOISE XX · E2E"
    enc_w = text_w("jetbrains700", enc_lab, 9.8, 0.4) + 16
    out.append(f'<rect x="{lock_x - enc_w / 2:.1f}" y="276" width="{enc_w:.1f}" height="19" rx="4" fill="#080718" stroke="#FFE14D" stroke-width="1.5"/>')
    out.append(d.text(lock_x, 289.3, enc_lab, "jetbrains700", 9.8, fill="#FFE14D", anchor="middle", ls=0.4))

    # device rows
    for i, (kind, name, sub, col, ry) in enumerate(rows):
        cy = ry + row_h / 2
        out.append(f'<rect x="{row_x}" y="{ry}" width="{row_w}" height="{row_h}" rx="9" fill="#0B0920" stroke="{col}" stroke-width="2.2"/>')
        # icon tile
        ix, iy, ts = row_x + 9, ry + (row_h - 32) / 2, 32
        out.append(f'<rect x="{ix + 2.2}" y="{iy + 2.2}" width="{ts}" height="{ts}" rx="8" fill="#05040F" opacity=".9"/>')
        out.append(f'<rect x="{ix}" y="{iy}" width="{ts}" height="{ts}" rx="8" fill="{col}" stroke="{art_bg}" stroke-width="2"/>')
        out.append(_dev_icon(kind, ix + ts / 2, iy + ts / 2, 21, art_bg))
        tx = row_x + 50
        out.append(d.text(tx, ry + 24.5, name, "anton", 16.5, fill="#FFFFFF", ls=0.4))
        ssize = _fit("jetbrains700", sub, row_w - 50 - 9 - len(sub) * 0.3, 8.4, 7.2)
        out.append(d.text(tx, ry + 40.5, sub, "jetbrains700", ssize, fill=col, ls=0.3))

    # alpha burst sticker
    out.append('<g transform="rotate(10 452 66)">')
    out.append(f'<polygon points="{burst_points(452, 66, 41, 28, 13, seed=3, jitter=0.12)}" fill="#05040F" transform="translate(3.5 3.5)"/>')
    out.append(f'<polygon points="{burst_points(452, 66, 41, 28, 13, seed=3, jitter=0.12)}" fill="#FFE14D" stroke="#05040F" stroke-width="3.5" stroke-linejoin="round"/>')
    out.append(d.text(452, 64.5, "ALPHA", "bangers", 14.5, fill=BLK, anchor="middle", ls=0.8))
    out.append(d.text(452, 80, "v0.1", "bangers", 16.5, fill="#E8233A", anchor="middle", ls=0.8))
    out.append('</g>')

    # bottom strip inside art
    out.append('<rect x="16" y="378" width="488" height="28" rx="4" fill="#070615" opacity=".92" stroke="#FFFFFF" stroke-width="1.2" stroke-opacity=".35"/>')
    strip_txt = "COPY ONCE  →  NOISE XX ENCRYPTED  →  PASTE ON EVERY DEVICE"
    ssize = _fit("jetbrains700", strip_txt, 464, 10.5, 8)
    out.append(d.text(260, 396.3, strip_txt, "jetbrains700", ssize, fill="#E9E5FF", anchor="middle", ls=0.2))
    out.append('</g>')  # art clip
    out.append(f'<line x1="518" y1="3" x2="518" y2="419" stroke="{ink}" stroke-width="4.5"/>')

    # ======================= INFO PANEL =======================
    x0, x1 = 536, 839
    pw = x1 - x0

    # issue tab + small meta
    txx, tyy = x0 - 4, 18
    out.append(f'<polygon points="{txx + 4},{tyy + 3} {txx + 102},{tyy + 3} {txx + 95},{tyy + 30} {txx - 3},{tyy + 30}" fill="{BLK}"/>')
    out.append(f'<polygon points="{txx},{tyy} {txx + 98},{tyy} {txx + 91},{tyy + 27} {txx - 7},{tyy + 27}" fill="{tab_fill}" stroke="{BLK}" stroke-width="3" stroke-linejoin="round"/>')
    out.append(d.text(txx + 45, tyy + 19.6, f'ISSUE #{proj["issue"]}', "bangers", 18.5, fill=BLK, anchor="middle", ls=1.0))
    out.append(d.text(x1, 30, "TWINION16 COMICS", "jetbrains700", 9.6, fill=ink, anchor="end", ls=0.8, opacity=.85))
    out.append(d.text(x1, 44, "EARTH-1610 · OPEN SOURCE", "jetbrains500", 8.8, fill=t["muted"], anchor="end", ls=0.6))

    # title
    title = proj["title"]
    tsize = _fit("anton", title, pw - len(title) * 0.6, 78, 40)
    nbase = 128
    out.append(d.text(x0 + 4, nbase + 4, title, "anton", tsize, fill=title_sh, ls=0.6))
    out.append(d.text(x0, nbase, title, "anton", tsize, fill=ink, ls=0.6))

    # tagline
    tag = proj["tagline"]
    tags = _fit("bangers", tag, pw - len(tag) * 1.0, 23.5, 13)
    out.append(d.text(x0, 157, tag, "bangers", tags, fill=title_sh, ls=1.0))

    # rules
    out.append(f'<line x1="{x0}" y1="170" x2="{x1}" y2="170" stroke="{ink}" stroke-width="3"/>')
    out.append(f'<line x1="{x0}" y1="175" x2="{x1}" y2="175" stroke="{ink}" stroke-width="1.1" opacity=".6"/>')

    # bullets — auto-shrink a touch if needed so they always clear the stats bar
    cy = 198.0
    bsize = 14.8
    while True:
        wrapped = [wrap_text("spacegrotesk500", b, bsize, pw - 17) for b in proj["bullets"]]
        if sum(len(w) for w in wrapped) <= 6 or bsize <= 12.6:
            break
        bsize -= 0.2
    lh = round(bsize * 1.3, 1)
    accs = [t["red"] if not dark else t["cyan"], t["blue"] if not dark else t["magenta"], t["yellow2"] if not dark else t["yellow"]]
    for i, b in enumerate(proj["bullets"]):
        lines = wrapped[i]
        out.append(f'<circle cx="{x0 + 4.5}" cy="{cy - bsize * 0.33:.1f}" r="4.4" fill="{accs[i % len(accs)]}" stroke="{ink}" stroke-width="1.8"/>')
        for li, ln in enumerate(lines):
            out.append(d.text(x0 + 17, cy + li * lh, ln, "spacegrotesk500", bsize, fill=ink))
        cy += len(lines) * lh + 6.5

    # stats bar
    bar_y = min(342, max(326, cy + 4))
    out.append(f'<rect x="{x0}" y="{bar_y:.1f}" width="{pw}" height="28" rx="4" fill="{BLK}"/>')
    st = proj["stats_line"]
    ssz = _fit("jetbrains700", st, pw - 18, 10.6, 8)
    out.append(d.text(x0 + pw / 2, bar_y + 18.4, st, "jetbrains700", ssz, fill=cream, anchor="middle", ls=0.3))

    # barcode + meta footer
    out.append(barcode(x0, 390, 104, 22, ink, seed=23))
    out.append(d.text(x0 + 116, 398, f'TWINION16/{proj["repo"].upper()}', "jetbrains700", 10.4, fill=ink, ls=0.4))
    note = "OPEN SOURCE · " + proj.get("stats_note", "").upper()
    out.append(d.text(x0 + 116, 412, note, "jetbrains500", 9.2, fill=t["muted"], ls=0.5))

    out.append('</g>')  # card clip
    d.add("".join(out))

    if not still:
        d.style(
            ".flow{animation:flow 1.05s linear infinite}"
            "@keyframes flow{to{stroke-dashoffset:-19}}"
            ".spin{transform-box:fill-box;transform-origin:50% 50%;animation:spin 14s linear infinite}"
            "@keyframes spin{to{transform:rotate(360deg)}}"
            ".wm{animation:wmPulse 6.5s ease-in-out infinite}"
            "@keyframes wmPulse{0%,100%{opacity:.06}50%{opacity:.1}}"
            ".tw{animation:tw 3.6s ease-in-out infinite}"
            "@keyframes tw{0%,100%{opacity:.3}50%{opacity:1}}"
        )

    title_txt = f'PastePigeon — Issue #{proj["issue"]} comic cover'
    desc = ("Comic-book cover: a clipboard of copied items flows through a Noise XX encrypted channel with a padlock "
            "into three devices — a Windows tray app, an Android scaffold and the pigeon CLI. "
            f"Cover text: {proj['title']} — {proj['tagline']}. " + " ".join(proj["bullets"]) + " " + proj["stats_line"])
    return d.finish(title_txt, desc)


# ---------------------------------------------------------------------------
# NEXT ARC — in the lab bench strip (864 x 98)
# ---------------------------------------------------------------------------

def build_bench(t: dict, items: list[dict], still: bool = False) -> str:
    """items: [{issue, title, line}] — at most 2 rows."""
    W, H = 864, 98
    d = Doc(t, W, H, still)
    dark = t["mode"] == "dark"
    ink = t["ink"]
    paper = "#0B0A16" if dark else "#FFF6E4"
    cream = "#FFE9C4"
    shadow = t["magenta"] if dark else t["blue"]
    d.define('<clipPath id="benchClip"><rect x="3" y="3" width="852" height="86" rx="14"/></clipPath>')

    out: list[str] = []
    out.append(f'<rect x="8" y="8" width="852" height="86" rx="14" fill="{shadow}"/>')
    out.append(f'<rect x="3" y="3" width="852" height="86" rx="14" fill="{paper}" stroke="{ink}" stroke-width="4"/>')
    out.append('<g clip-path="url(#benchClip)">')

    # left black wedge
    out.append(f'<polygon points="3,3 136,3 120,89 3,89" fill="{BLK}"/>')
    out.append(d.text(63, 39, "NEXT ARC", "bangers", 25, fill=t["yellow"], anchor="middle", ls=1.3))
    out.append(f'<circle cx="34" cy="55" r="4" fill="#28E6FF"{" class=\"blink\"" if not still else ""}/>')
    out.append(d.text(46, 59, "IN THE LAB", "jetbrains700", 9.2, fill=cream, ls=1.3))

    y0 = 3
    row_h = 43
    chips = [t["blue"] if not dark else t["cyan"], t["red"] if not dark else t["magenta"]]
    for i, it in enumerate(items[:2]):
        cy = y0 + row_h * i + row_h / 2
        if i:
            out.append(f'<line x1="150" y1="{y0 + row_h}" x2="838" y2="{y0 + row_h}" stroke="{ink}" stroke-width="1.2" stroke-dasharray="3 5" opacity=".3"/>')
        # issue chip
        chip = f'ISSUE #{it["issue"]}'
        cw = text_w("jetbrains700", chip, 10.4, 0.5) + 18
        cx0 = 150
        out.append(f'<rect x="{cx0}" y="{cy - 11:.1f}" width="{cw:.1f}" height="22" rx="5" fill="{chips[i % 2]}" stroke="{ink}" stroke-width="2"/>')
        chip_txt_col = BLK if (i == 0 and dark) else "#FFFFFF"
        out.append(d.text(cx0 + cw / 2, cy + 3.9, chip, "jetbrains700", 10.4, fill=chip_txt_col, anchor="middle", ls=0.5))
        # title
        out.append(d.text(246, cy + 8.2, it["title"], "anton", 23.5, fill=ink, ls=0.4))
        # one-liner
        out.append(d.text(378, cy + 4.6, it["line"], "spacegrotesk500", 13.4, fill=ink, opacity=.92))
        # trailing arrow
        out.append(d.text(838, cy + 4.4, "→", "jetbrains700", 13.5, fill=chips[i % 2], anchor="end"))

    out.append('</g>')
    d.add("".join(out))

    if not still:
        d.style(".blink{animation:blink 1.4s steps(1,end) infinite}"
                "@keyframes blink{0%,60%{opacity:1}61%,100%{opacity:.2}}")

    desc = "Next arc — in the lab. " + " | ".join(f"Issue #{it['issue']} {it['title']}: {it['line']}" for it in items[:2])
    return d.finish("Next arc — in the lab", desc)


if __name__ == "__main__":
    from pathlib import Path
    from build_meta import load_profile

    outdir = Path(__file__).resolve().parent.parent / "preview"
    prof = load_profile()
    f = prof["featured"]
    proj = {"issue": f["issue"], "title": f["title"], "tagline": f["tagline"], "bullets": f["bullets"],
            "stats_line": f["stats_line"], "stats_note": f.get("stats_note", ""), "repo": f["repo"]}
    f2 = prof["featured2"]
    proj2 = {"issue": f2["issue"], "title": f2["title"], "tagline": f2["tagline"], "bullets": f2["bullets"],
             "stats_line": f2["stats_line"], "stats_note": f2.get("stats_note", ""), "repo": f2["repo"]}
    bench_items = prof.get("bench") or [{"issue": tz["issue"], "title": tz["title"], "line": tz.get("line", tz["subtitle"])} for tz in prof["teasers"]]
    for mode in ("light", "dark"):
        tt = THEMES[mode]
        (outdir / f"_cov2_{mode}.svg").write_text(build_cover(tt, proj, still=True), encoding="utf-8")
        (outdir / f"_cov2_a_{mode}.svg").write_text(build_cover(tt, proj, still=False), encoding="utf-8")
        (outdir / f"_cov2b_{mode}.svg").write_text(build_cover2(tt, proj2, still=True), encoding="utf-8")
        (outdir / f"_cov2b_a_{mode}.svg").write_text(build_cover2(tt, proj2, still=False), encoding="utf-8")
        (outdir / f"_bench_{mode}.svg").write_text(build_bench(tt, bench_items, still=True), encoding="utf-8")
    html = (
        '<!doctype html><html><body style="margin:0;background:#222;padding:10px">'
        '<img src="_cov2_light.svg" style="width:864px;display:block;margin-bottom:10px">'
        '<img src="_cov2_dark.svg" style="width:864px;display:block;margin-bottom:10px">'
        '<img src="_cov2b_a_light.svg" style="width:864px;display:block;margin-bottom:10px">'
        '<img src="_cov2b_a_dark.svg" style="width:864px;display:block;margin-bottom:10px">'
        '<img src="_bench_light.svg" style="width:864px;display:block;margin-bottom:10px">'
        '<img src="_bench_dark.svg" style="width:864px;display:block;margin-bottom:10px">'
        '</body></html>'
    )
    (outdir / "_work2.html").write_text(html, encoding="utf-8")
    print("work2 preview written")
