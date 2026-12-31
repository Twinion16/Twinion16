"""Smaller scenes: NOW radar strip, Daily Bugle headlines, silk divider, footer."""
from __future__ import annotations

import math
import random
from pathlib import Path

from scene_hero import swing_figure, skyline
from scene_work import fit_size
from svgkit import (
    Doc, THEMES, halftone_def, spider_emblem, spider_small, burst_points, barcode,
    text_w, wrap_text, esc,
)


# ---------------------------------------------------------------------------
# NOW strip (radar)
# ---------------------------------------------------------------------------

def build_radar(t: dict, items: list[dict], still: bool = False) -> str:
    W, H = 1150, 128
    d = Doc(t, W, H, still)
    dark = t["mode"] == "dark"
    ink = t["ink"]
    blk = "#0C0B16"
    cream = "#FFE9C4"
    shadow = t["magenta"] if dark else t["red"]
    accent_of = {"cyan": "#28E6FF" if dark else "#00C2E8", "yellow": "#FFE14D", "magenta": "#FF3D9A" if dark else "#F0338A",
                 "red": "#FF5066", "orange": "#FF9A3D", "purple": "#B08CFF"}

    d.define('<clipPath id="rClip"><rect x="8" y="8" width="1120" height="104" rx="12"/></clipPath>')
    d.define(halftone_def("htR", "#FFFFFF", 9, 1.8, 32, opacity=0.06))
    d.define(f'<radialGradient id="sweep" cx="0" cy="0" r="1"><stop offset="0" stop-color="#28E6FF" stop-opacity=".7"/>'
             '<stop offset="1" stop-color="#28E6FF" stop-opacity="0"/></radialGradient>')

    out = []
    out.append(f'<rect x="16" y="16" width="1120" height="100" rx="14" fill="{shadow}"/>')
    out.append(f'<rect x="8" y="8" width="1120" height="104" rx="12" fill="{blk}" stroke="{ink}" stroke-width="4"/>')
    out.append('<g clip-path="url(#rClip)">')
    out.append('<rect x="8" y="8" width="1120" height="104" fill="url(#htR)"/>')

    # radar disc
    cx, cy = 68, 60
    out.append(f'<circle cx="{cx}" cy="{cy}" r="35" fill="#0F2036" stroke="#28E6FF" stroke-width="2.4"/>')
    for r in (23, 11):
        out.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="#28E6FF" stroke-width="1.2" opacity=".45"/>')
    out.append(f'<path d="M{cx - 35} {cy} H{cx + 35} M{cx} {cy - 35} V{cy + 35}" stroke="#28E6FF" stroke-width="1" opacity=".35"/>')
    # sweep wedge
    wedge = ('<g><path d="M0 0 L0 -34 A34 34 0 0 1 21 -27 Z" fill="url(#sweep)" opacity=".9"/>'
             '<line x1="0" y1="0" x2="0" y2="-34" stroke="#7DF3FF" stroke-width="2" stroke-linecap="round"/></g>')
    if still:
        out.append(f'<g transform="translate({cx} {cy}) rotate(38)">{wedge}</g>')
    else:
        out.append(f'<g transform="translate({cx} {cy})"><g><animateTransform attributeName="transform" type="rotate" '
                   f'from="0" to="360" dur="4.2s" repeatCount="indefinite"/>{wedge}</g></g>')
    blips = [(16, -13, "#FFE14D", 0.0), (-19, 7, "#FF3D9A", 0.7), (7, 23, "#28E6FF", 1.3), (-8, -22, "#FFE14D", 1.8)]
    for bx, by, col, delay in blips:
        cls = "" if still else f' class="blip" style="animation-delay:{delay:.1f}s"'
        out.append(f'<circle cx="{cx + bx}" cy="{cy + by}" r="2.8" fill="{col}"{cls}/>')

    # items
    col_x = [126, 466, 806]
    col_w = 300
    for i, it in enumerate(items[:3]):
        col = accent_of.get(it.get("accent", "cyan"), accent_of["cyan"])
        x = col_x[i]
        if i:
            out.append(f'<line x1="{x - 22}" y1="26" x2="{x - 22}" y2="94" stroke="{cream}" stroke-width="1.2" stroke-dasharray="3 5" opacity=".35"/>')
        out.append(f'<circle cx="{x + 6}" cy="37.5" r="4.5" fill="{col}"/>')
        out.append(d.text(x + 18, 42, it["label"], "jetbrains700", 12.5, fill=col, ls=1.6))
        # fit text in <= 3 lines
        size = 16.2
        lines = wrap_text("spacegrotesk500", it["text"], size, col_w)
        while len(lines) > 3 and size > 12:
            size -= 0.8
            lines = wrap_text("spacegrotesk500", it["text"], size, col_w)
        for li, ln in enumerate(lines[:3]):
            out.append(d.text(x, 64 + li * 19.2, ln, "spacegrotesk500", size, fill=cream))

    out.append("</g>")  # clip
    d.add("".join(out))
    if not still:
        d.style(
            ".blip{animation:blip 2.4s ease-in-out infinite}"
            "@keyframes blip{0%,100%{opacity:.25}50%{opacity:1}}"
        )
    return d.finish(
        "On the radar right now",
        "Signal strip: " + "; ".join(f"{it['label']}: {it['text']}" for it in items[:3]),
    )


# ---------------------------------------------------------------------------
# THE DAILY BUGLE — live headlines
# ---------------------------------------------------------------------------

def build_bugle(t: dict, headlines: list[dict], ticker: str, still: bool = False) -> str:
    """headlines: 3 dicts {kicker, headline, accent?}; ticker: one long string."""
    W, H = 1150, 208
    d = Doc(t, W, H, still)
    dark = t["mode"] == "dark"
    ink = t["ink"]
    paper = t["paper"]
    blk = "#0C0B16"
    cream = "#FFE9C4"
    shadow = t["cyan"] if dark else t["red"]
    acc_default = ["#28E6FF" if dark else "#1E4FE0", "#FF3D9A" if dark else "#E8233A", "#FFE14D" if dark else "#B45309"]
    ticker_fill = "#070613"

    d.define('<clipPath id="bClip"><rect x="8" y="8" width="1128" height="182" rx="10"/></clipPath>')
    d.define(halftone_def("htD", ink, 10, 1.8, 32, opacity=0.07))

    out = []
    out.append(f'<rect x="16" y="16" width="1128" height="182" rx="12" fill="{shadow}"/>')
    out.append(f'<rect x="8" y="8" width="1128" height="182" rx="10" fill="{paper}" stroke="{ink}" stroke-width="4.5"/>')
    out.append('<g clip-path="url(#bClip)">')
    out.append('<rect x="8" y="8" width="1128" height="134" fill="url(#htD)"/>')

    # ---- masthead ----
    mx = 32
    out.append(d.text(mx, 36, "TWINION16 COMICS PRESENTS", "jetbrains700", 10.5, fill=t["muted"], ls=1.4))
    out.append(d.text(mx - 2, 72, "THE DAILY", "bangers", 36, fill=ink, ls=1.6))
    big = "BUGLE"
    out.append(d.text(mx - 2 + 4, 126 + 4, big, "bangers", 62, fill=t["yellow"] if dark else t["red"], ls=2.0,
                      extra=f'stroke="{blk}" stroke-width="7" paint-order="stroke" stroke-linejoin="round"'))
    out.append(d.text(mx - 2, 126, big, "bangers", 62, fill=t["yellow"] if dark else "#FFFFFF", ls=2.0,
                      extra=f'stroke="{blk}" stroke-width="3" paint-order="stroke" stroke-linejoin="round"'))
    # tiny spider on the masthead
    out.append(spider_small(mx + 188, 112, 30, ink, 0))
    out.append(f'<line x1="288" y1="24" x2="288" y2="134" stroke="{ink}" stroke-width="3"/>')

    # ---- columns ----
    x0s = [312, 578, 844]
    col_w = 250
    for i, h in enumerate(headlines[:3]):
        x = x0s[i]
        acc = h.get("accent") or acc_default[i % 3]
        if i:
            out.append(f'<line x1="{x - 16}" y1="24" x2="{x - 16}" y2="132" stroke="{ink}" stroke-width="1.2" stroke-dasharray="4 4" opacity=".45"/>')
        out.append(f'<circle cx="{x + 5}" cy="34.5" r="4.2" fill="{acc}"/>')
        out.append(d.text(x + 15, 38.5, h["kicker"].upper(), "jetbrains700", 10.6, fill=ink, ls=1.1, opacity=.9))
        out.append(f'<line x1="{x}" y1="45" x2="{x + col_w}" y2="45" stroke="{ink}" stroke-width="2.2"/>')
        text = h["headline"].upper()
        # fit in <= 3 lines
        size = 24.0
        lines = wrap_text("bangers", text, size, col_w, 0.6)
        while len(lines) > 3 and size > 15:
            size -= 1.2
            lines = wrap_text("bangers", text, size, col_w, 0.6)
        if len(lines) > 3:
            lines = lines[:3]
            last = lines[-1]
            while text_w("bangers", last + "…", size, 0.6) > col_w and len(last) > 4:
                last = last[:-1]
            lines[-1] = last.rstrip() + "…"
        for li, ln in enumerate(lines):
            out.append(d.text(x, 70 + li * 23.5, ln, "bangers", size, fill=ink, ls=0.6))

    # ---- ticker band ----
    ty0, ty1 = 142, 190
    out.append(f'<rect x="8" y="{ty0}" width="1128" height="{ty1 - ty0}" fill="{ticker_fill}"/>')
    out.append(f'<line x1="8" y1="{ty0}" x2="1136" y2="{ty0}" stroke="{t["yellow"]}" stroke-width="2.5"/>')
    # WIRE tag
    tag_w = 76
    d.define(f'<clipPath id="tClip"><rect x="{8 + tag_w + 14}" y="{ty0 + 2.5}" '
             f'width="{1128 - tag_w - 14}" height="{ty1 - ty0 - 2.5}"/></clipPath>')
    out.append(f'<rect x="8" y="{ty0 + 2.5}" width="{tag_w}" height="{ty1 - ty0 - 2.5}" fill="{t["yellow"]}"/>')
    out.append(f'<polygon points="{8 + tag_w},{ty0 + 2.5} {8 + tag_w + 14},{ty0 + 2.5} {8 + tag_w},{ty1} {8 - 6},{ty1}" fill="{t["yellow"]}"/>')
    out.append(d.text(8 + tag_w / 2, ty0 + 33, "WIRE", "bangers", 24, fill=blk, anchor="middle", ls=1.6))

    t_size = 13.6
    t_ls = 0.3
    w1 = text_w("jetbrains700", ticker, t_size, t_ls)
    ty = ty0 + 31
    tx0 = 8 + tag_w + 30
    t_extra = 'xml:space="preserve"'
    if still:
        out.append('<g clip-path="url(#tClip)">')
        out.append(f'<text x="{tx0}" y="{ty}" font-family="JetBrains Mono" font-weight="700" font-size="{t_size}" fill="{cream}" letter-spacing="{t_ls}">{esc(ticker)}</text>')
        d.usages.append(("jetbrains700", ticker))
        out.append('</g>')
    else:
        copies = max(2, math.ceil((1120 - tx0) / max(w1, 1)) + 2)
        out.append('<g clip-path="url(#tClip)"><g class="tick">')
        for j in range(copies):
            x = tx0 + j * w1
            out.append(d.text(x, ty, ticker, "jetbrains700", t_size, fill=cream, ls=t_ls))
        out.append('</g></g>')
        d.style(f".tick{{animation:tick {max(18.0, w1 / 46.0):.1f}s linear infinite}}"
                f"@keyframes tick{{from{{transform:translateX(0)}}to{{transform:translateX(-{w1:.1f}px)}}}}")

    out.append("</g>")  # clip
    out.append(f'<rect x="8" y="8" width="1128" height="182" rx="10" fill="none" stroke="{ink}" stroke-width="4.5"/>')
    d.add("".join(out))

    return d.finish(
        "The Daily Bugle — live headlines",
        "Newspaper strip with three headlines: " + " | ".join(h["kicker"] + ": " + h["headline"] for h in headlines[:3]),
    )


# ---------------------------------------------------------------------------
# Silk divider
# ---------------------------------------------------------------------------

def build_divider(t: dict, still: bool = False) -> str:
    W, H = 1150, 46
    d = Doc(t, W, H, still)
    ink = t["ink"]
    accent = t["red"] if t["mode"] == "light" else t["cyan"]
    thread = "M0 22 C 240 34 420 32 575 32 C 730 32 910 34 1150 22"
    d.define(f'<path id="silk" d="{thread}"/>')
    out = []
    out.append(f'<use href="#silk" xlink:href="#silk" fill="none" stroke="{ink}" stroke-width="2.2" opacity=".75"/>')
    out.append(f'<use href="#silk" xlink:href="#silk" fill="none" stroke="{accent}" stroke-width="1" stroke-dasharray="2 10" opacity=".9"/>')
    # dew drops / web knots
    for x in (150, 420, 730, 1000):
        out.append(f'<circle cx="{x}" cy="31" r="3" fill="{ink}" opacity=".8"/>')
    # spider: static or crawling along the thread
    sp = spider_small(0, -2, 26, ink, 0)
    if still:
        out.append(f'<g transform="translate(332 33)">{sp}</g>')
    else:
        out.append(f'<g>{sp}<animateMotion dur="26s" repeatCount="indefinite" keyPoints="0;1;0" keyTimes="0;0.5;1" '
                   f'calcMode="spline" keySplines="0.42 0 0.58 1;0.42 0 0.58 1"><mpath href="#silk" xlink:href="#silk"/></animateMotion></g>')
    d.add("".join(out))
    return d.finish("Silk thread divider", "A silk thread stretches across the page with a small spider crawling along it.")


# ---------------------------------------------------------------------------
# Footer — thanks for swinging by
# ---------------------------------------------------------------------------

def build_footer(t: dict, still: bool = False, footer_line: str = "NEXT ISSUE: WHATEVER WE BUILD TOGETHER",
                 footer_note: str = "Open to AI engineering roles, RAG/agent builds and open-source collabs.",
                 email: str = "aradhgoyal1604@gmail.com", handle: str = "Twinion16") -> str:
    W, H = 1150, 340
    d = Doc(t, W, H, still)
    dark = t["mode"] == "dark"
    ink = t["ink"]
    paper = t["paper"]
    blk = "#0C0B16"
    cream = "#FFE9C4"
    shadow = t["magenta"] if dark else t["red"]

    if dark:
        s0, s1, s2, horizon = "#05040F", "#170F3F", "#3A166E", "#7A2A8F"
        far_col, far_op = "#1B1145", 0.9
        tower_fill, tower_edge = "#080614", "#FFFFFF"
        orb1, orb2, orb_glow = "#FFFFFF", "#B7A6FF", "#8E6BFF"
        win_off = "#2A1F5E"
        window_cols = ["#FFE14D", "#28E6FF", "#FF3D9A", "#FFE9C4"]
        street = "#070513"
    else:
        s0, s1, s2, horizon = "#16166B", "#3E2FBE", "#C93F7C", "#FFA45C"
        far_col, far_op = "#2E2488", 0.86
        tower_fill, tower_edge = "#0A0820", "#FFFFFF"
        orb1, orb2, orb_glow = "#FFF3A6", "#FFB13B", "#FF8A1F"
        win_off = "#2C2468"
        window_cols = ["#FFD23F", "#FFE9A8", "#FF7A1A", "#FFFFFF", "#00D4F5"]
        street = "#080718"

    d.define(f'<linearGradient id="fSky" x1="0" y1="0" x2="0" y2="1">'
             f'<stop offset="0" stop-color="{s0}"/><stop offset=".5" stop-color="{s1}"/>'
             f'<stop offset=".85" stop-color="{s2}"/><stop offset="1" stop-color="{horizon}"/></linearGradient>')
    d.define(f'<radialGradient id="fOrb" cx=".4" cy=".35" r=".8"><stop offset="0" stop-color="{orb1}"/>'
             f'<stop offset="1" stop-color="{orb2}"/></radialGradient>')
    d.define(f'<radialGradient id="fOrbGlow" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="{orb_glow}" stop-opacity=".6"/>'
             f'<stop offset="1" stop-color="{orb_glow}" stop-opacity="0"/></radialGradient>')
    d.define(halftone_def("htF", "#FFFFFF", 10, 2.0, 32, opacity=0.09))
    d.define(halftone_def("htFO", orb2, 8, 2.2, 28, opacity=0.36))
    d.define('<clipPath id="fClip"><rect x="8" y="8" width="1134" height="324" rx="12"/></clipPath>')
    d.define('<clipPath id="fOrbClip"><circle cx="900" cy="150" r="98"/></clipPath>')
    d.define('<clipPath id="fCardClip"><rect x="38" y="42" width="628" height="212" rx="6"/></clipPath>')

    out = []
    out.append(f'<rect x="18" y="18" width="1130" height="316" rx="14" fill="{shadow}"/>')
    out.append(f'<rect x="8" y="8" width="1134" height="316" rx="12" fill="{street}" stroke="{ink}" stroke-width="4.5"/>')
    out.append('<g clip-path="url(#fClip)">')
    # sky
    out.append(f'<rect x="8" y="8" width="1134" height="316" fill="url(#fSky)"/>')
    out.append('<rect x="8" y="8" width="1134" height="110" fill="url(#htF)"/>')

    rnd = random.Random(99)
    if dark:
        for i in range(40):
            x = rnd.uniform(16, 1136)
            y = rnd.uniform(14, 250)
            if (x - 900) ** 2 + (y - 150) ** 2 < 125 ** 2:
                continue
            r = rnd.choice([0.9, 1.2, 1.5, 2.0])
            tw = "" if still else f' class="tw" style="animation-delay:{rnd.uniform(0, 3):.2f}s;animation-duration:{rnd.uniform(2.6, 4.6):.2f}s"'
            out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="#FFFFFF" opacity="{rnd.uniform(.35, .9):.2f}"{tw}/>')
    else:
        for cx, cy, sc, op in [(740, 84, 0.8, .55), (1060, 214, 0.7, .5), (560, 60, 0.55, .35)]:
            out.append(f'<g transform="translate({cx} {cy}) scale({sc})" fill="#FFE1D2" opacity="{op}">'
                       '<path d="M-62 16 a20 20 0 0 1 10 -36 a26 26 0 0 1 46 -14 a24 24 0 0 1 44 8 a19 19 0 0 1 22 26 a16 16 0 0 1 -10 16 Z"/></g>')

    # moon
    out.append(f'<circle cx="900" cy="150" r="190" fill="url(#fOrbGlow)" class="{"glow" if not still else ""}"/>')
    out.append(f'<circle cx="900" cy="150" r="98" fill="url(#fOrb)" stroke="{blk}" stroke-width="6"/>')
    out.append(f'<rect x="800" y="50" width="204" height="204" fill="url(#htFO)" clip-path="url(#fOrbClip)"/>')
    if dark:
        out.append('<g clip-path="url(#fOrbClip)" fill="#6F5DC0" opacity=".4"><circle cx="856" cy="112" r="19"/><circle cx="920" cy="182" r="27"/><circle cx="952" cy="106" r="11"/><circle cx="840" cy="196" r="12"/></g>')

    # far skyline
    rndf = random.Random(41)
    fx = 8
    far = []
    while fx < 1142:
        fw = rndf.randint(24, 54)
        fh = rndf.randint(30, 92)
        far.append(f'<rect x="{fx}" y="{310 - fh}" width="{fw}" height="{fh + 4}"/>')
        if rndf.random() < 0.3:
            far.append(f'<rect x="{fx + fw * 0.35:.0f}" y="{310 - fh - 10}" width="{fw * 0.3:.0f}" height="10"/>')
        fx += fw + rndf.randint(0, 7)
    out.append(f'<g fill="{far_col}" opacity="{far_op}">' + "".join(far) + "</g>")
    near_far = skyline(61, 8, 1142, 316, 22, 58, tower_fill, window_cols + [win_off, win_off], 0.16)
    out.append(f'<g opacity=".97">{near_far}</g>')
    # street
    out.append(f'<rect x="8" y="310" width="1134" height="22" fill="{street}"/>')
    out.append(f'<line x1="8" y1="310" x2="1142" y2="310" stroke="{"#28E6FF" if dark else "#FFE9C4"}" stroke-width="1.4" opacity=".4"/>')

    # ---- swinging hero into the moon ----
    pivot_x, pivot_y = 1016, -26
    hand_y = 118
    sc = 0.72
    web_col = "#F5F2FF" if dark else "#FFE9C4"
    tilt = ' rotate(14)' if still else ''
    out.append(f'<g transform="translate({pivot_x} {pivot_y}){tilt}">')
    if not still:
        out.append('<animateTransform attributeName="transform" type="rotate" additive="sum" '
                   'values="-9;9;-9" keyTimes="0;0.5;1" calcMode="spline" keySplines="0.42 0 0.58 1;0.42 0 0.58 1" '
                   'dur="4.8s" repeatCount="indefinite"/>')
    out.append(f'<line x1="0" y1="0" x2="0" y2="{hand_y}" stroke="{web_col}" stroke-width="3.6" stroke-linecap="round"/>')
    out.append(f'<path d="M-20 18 L-6 9 L0 0 L8 10 L21 20 M-11 3 L-17 -12 M12 8 L23 -4" fill="none" stroke="{web_col}" stroke-width="3.2" stroke-linecap="round"/>')
    out.append(f'<g transform="translate(0 {hand_y}) scale({sc})">{swing_figure(t, still)}</g>')
    out.append('</g>')

    # ---- caption card ----
    card_x, card_y, card_w, card_h = 38, 42, 628, 212
    out.append('<g transform="rotate(-1.1 352 148)">')
    out.append(f'<rect x="{card_x + 8}" y="{card_y + 8}" width="{card_w}" height="{card_h}" rx="8" fill="{shadow}"/>')
    out.append(f'<rect x="{card_x}" y="{card_y}" width="{card_w}" height="{card_h}" rx="6" fill="{paper}" stroke="{ink}" stroke-width="4.5"/>')
    out.append(f'<rect x="{card_x + 1}" y="{card_y + 1}" width="12" height="{card_h - 2}" fill="{t["red"] if not dark else t["cyan"]}"/>')
    cx = card_x + 34
    # tab
    tab = "THE END?"
    tw = text_w("bangers", tab, 21, 1.4) + 28
    out.append(f'<polygon points="{cx + 5},{card_y + 18} {cx + tw + 5},{card_y + 18} {cx + tw},{card_y + 49} {cx},{card_y + 49}" fill="{t["yellow"]}"/>')
    out.append(f'<polygon points="{cx + 3},{card_y + 14} {cx + tw + 3},{card_y + 14} {cx + tw - 3},{card_y + 44} {cx - 3},{card_y + 44}" fill="{blk}"/>')
    out.append(d.text(cx + tw / 2, card_y + 37, tab, "bangers", 21, fill=t["yellow"], anchor="middle", ls=1.4))
    out.append(d.text(cx + tw + 16, card_y + 36, "ISSUE #00 · SEE YOU NEXT TIME", "jetbrains700", 11, fill=t["muted"], ls=0.9))

    # big headline
    h1, h2 = "THANKS FOR", "SWINGING BY!"
    out.append(d.text(cx, card_y + 98, h1, "bangers", 46, fill=ink, ls=1.6))
    w_h1 = text_w("bangers", h1, 46, 1.6)
    out.append(d.text(cx + w_h1 + 14, card_y + 98, h2, "bangers", 46, fill=t["red"] if not dark else t["magenta"], ls=1.6,
                      extra=f'stroke="{blk}" stroke-width="4" paint-order="stroke" stroke-linejoin="round"' if dark else ""))
    out.append(f'<path d="M{cx} {card_y + 110} q {card_w - 80} 10 {card_w - 70} 0" fill="none" stroke="{t["yellow"] if dark else t["yellow2"]}" stroke-width="5" stroke-linecap="round"/>')

    out.append(d.text(cx, card_y + 138, footer_line, "spacegrotesk700", 17, fill=ink, ls=0.4))
    note_lines = wrap_text("spacegrotesk500", footer_note, 14.2, card_w - 72)
    for i, ln in enumerate(note_lines[:2]):
        out.append(d.text(cx, card_y + 160 + i * 18, ln, "spacegrotesk500", 14.2, fill=t["ink2"]))

    # contact chips
    chip_y = card_y + 182
    chip_h = 24
    e_txt = f"EMAIL · {email}"
    e_w = text_w("jetbrains700", e_txt, 12, 0.2) + 22
    g_txt = f"GITHUB · @{handle}"
    g_w = text_w("jetbrains700", g_txt, 12, 0.2) + 22
    out.append(f'<rect x="{cx}" y="{chip_y}" width="{e_w:.1f}" height="{chip_h}" rx="12" fill="{blk}"/>')
    out.append(d.text(cx + 11, chip_y + 16.2, e_txt, "jetbrains700", 12, fill=cream, ls=0.2))
    gx = cx + e_w + 10
    out.append(f'<rect x="{gx:.1f}" y="{chip_y}" width="{g_w:.1f}" height="{chip_h}" rx="12" fill="{blk}"/>')
    out.append(d.text(gx + 11, chip_y + 16.2, g_txt, "jetbrains700", 12, fill=t["yellow"], ls=0.2))
    out.append('</g>')  # card rotate

    # bottom-right credit strip
    cr_col = "#FFE9C4"
    out.append(d.text(1118, 304, "TWINION16 COMICS · ISSUE #00", "jetbrains700", 11.5, fill=cr_col, anchor="end", ls=0.9,
                      extra=f'stroke="{blk}" stroke-width="4" paint-order="stroke" stroke-linejoin="round"'))
    out.append(d.text(1118, 320, "PRINTED ON THE WEB · REFRESHED DAILY BY GITHUB ACTIONS", "jetbrains500", 10, fill=cr_col,
                      anchor="end", ls=0.5, opacity=0.92,
                      extra=f'stroke="{blk}" stroke-width="4" paint-order="stroke" stroke-linejoin="round"'))

    out.append("</g>")  # clip
    d.add("".join(out))
    if not still:
        d.style(
            ".tw{animation:tw 3.2s ease-in-out infinite}"
            "@keyframes tw{0%,100%{opacity:.25}50%{opacity:1}}"
            ".glow{animation:glow 5.5s ease-in-out infinite}"
            "@keyframes glow{0%,100%{opacity:.7}50%{opacity:1}}"
        )
    return d.finish(
        "Thanks for swinging by — footer",
        f"Sunset city footer: the hero swings into a giant moon above a skyline. Caption: {h1} {h2}. {footer_line}. {footer_note}. Contact: {email} · GitHub @{handle}.",
    )


if __name__ == "__main__":
    from build_meta import load_profile, load_data, compute_stats, fmt_day

    outdir = Path(__file__).resolve().parent.parent / "preview"
    prof = load_profile()
    gh, contrib = load_data()
    stats = compute_stats(contrib)
    heads = [
        {"kicker": "LATEST COMMIT · 0f59c6c · DEC 31", "headline": "Merge pull request #36 from Twinion16/fix/rtt-jump-speed-estimate"},
        {"kicker": "IN THE LAB · NEXT ARC", "headline": "RAG ENGINE + AGENTS: first look at what comes next"},
        {"kicker": "CITY DESK · CONTRIBUTIONS", "headline": f"{stats['total']} contributions, a {stats['streak']}-day streak and a 29-commit day"},
    ]
    tick = ("LATEST: 0f59c6c Merge pull request #36 from Twinion16/fix/rtt-jump-speed-estimate  ★  MULTILINK: 0 stars · 0 forks · "
            "last push Dec 31  ★  CITY DESK: 52 contributions in 369 days · 4-day streak  ★  NEXT ARC: RAG ENGINE + AGENTS in development  ★  "
            "SEND A SIGNAL: aradhgoyal1604@gmail.com  ★  REFRESHED DAILY BY GITHUB ACTIONS  ★  ")
    for mode in ("light", "dark"):
        t = THEMES[mode]
        (outdir / f"_radar_{mode}.svg").write_text(build_radar(t, prof["now"], still=True), encoding="utf-8")
        (outdir / f"_bugle_{mode}.svg").write_text(build_bugle(t, heads, tick, still=True), encoding="utf-8")
        (outdir / f"_bugle_a_{mode}.svg").write_text(build_bugle(t, heads, tick, still=False), encoding="utf-8")
        (outdir / f"_divider_{mode}.svg").write_text(build_divider(t, still=False), encoding="utf-8")
        (outdir / f"_divider_s_{mode}.svg").write_text(build_divider(t, still=True), encoding="utf-8")
        (outdir / f"_footer_{mode}.svg").write_text(build_footer(t, still=True, footer_line=prof["footer_line"], footer_note=prof["footer_note"], email=prof["email"], handle=prof["handle"]), encoding="utf-8")
        (outdir / f"_footer_a_{mode}.svg").write_text(build_footer(t, still=False, footer_line=prof["footer_line"], footer_note=prof["footer_note"], email=prof["email"], handle=prof["handle"]), encoding="utf-8")
    html = (
        '<!doctype html><html><body style="margin:0;background:#222;padding:10px">'
        '<img src="_radar_light.svg" style="width:1150px;display:block;margin-bottom:8px">'
        '<img src="_radar_dark.svg" style="width:1150px;display:block;margin-bottom:8px">'
        '<img src="_bugle_light.svg" style="width:1150px;display:block;margin-bottom:8px">'
        '<img src="_bugle_dark.svg" style="width:1150px;display:block;margin-bottom:8px">'
        '<img src="_footer_light.svg" style="width:1150px;display:block;margin-bottom:8px">'
        '<img src="_footer_dark.svg" style="width:1150px;display:block;margin-bottom:8px">'
        '<img src="_divider_light.svg" style="width:1150px;display:block;margin-bottom:8px">'
        '<img src="_divider_dark.svg" style="width:1150px;display:block;margin-bottom:8px">'
        '</body></html>'
    )
    (outdir / "_misc.html").write_text(html, encoding="utf-8")
    print("misc preview written")
