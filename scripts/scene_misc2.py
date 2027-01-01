"""V2 misc scenes, drawn natively at 864 px.

- build_bugle2  : THE DAILY BUGLE — live headlines strip (864 x 176)
- build_footer2 : THANKS FOR SWINGING BY — sunset footer (864 x 300)
"""
from __future__ import annotations

import math
import random
from pathlib import Path

from scene_hero import skyline, swing_figure
from svgkit import Doc, THEMES, halftone_def, spider_small, text_w, wrap_text, esc

BLK = "#0C0B16"
CREAM = "#FFE9C4"


def _fit(key: str, s: str, max_w: float, start: float, min_size: float = 8.0) -> float:
    raw = text_w(key, s, 100)
    if raw <= 0:
        return start
    return max(min_size, min(start, max_w / raw * 100))


# ---------------------------------------------------------------------------
# THE DAILY BUGLE — live headlines (864 x 176)
# ---------------------------------------------------------------------------

def build_bugle2(t: dict, headlines: list[dict], ticker: str, still: bool = False) -> str:
    W, H = 864, 176
    d = Doc(t, W, H, still)
    dark = t["mode"] == "dark"
    ink = t["ink"]
    paper = "#0B0A16" if dark else "#FFF6E4"
    shadow = t["cyan"] if dark else t["red"]
    acc_default = ["#28E6FF" if dark else "#1E4FE0", "#FF3D9A" if dark else "#E8233A", "#FFE14D" if dark else "#B45309"]
    ticker_fill = "#070613"
    ty0, ty1 = 124, 165

    d.define('<clipPath id="bClip"><rect x="3" y="3" width="852" height="162" rx="14"/></clipPath>')
    d.define(halftone_def("htD", ink, 10, 1.8, 32, opacity=0.07))

    out: list[str] = []
    out.append(f'<rect x="8" y="8" width="852" height="162" rx="16" fill="{shadow}"/>')
    out.append(f'<rect x="3" y="3" width="852" height="162" rx="14" fill="{paper}" stroke="{ink}" stroke-width="4.5"/>')
    out.append('<g clip-path="url(#bClip)">')
    out.append(f'<rect x="3" y="3" width="852" height="116" fill="url(#htD)"/>')

    # ---------------- masthead ----------------
    mx = 18
    out.append(d.text(mx, 21, "TWINION16 COMICS PRESENTS", "jetbrains700", 8.6, fill=t["muted"], ls=1.2))
    out.append(d.text(mx - 1, 47, "THE DAILY", "bangers", 28, fill=ink, ls=1.4))
    big = "BUGLE"
    out.append(d.text(mx - 1 + 3.2, 97 + 3.2, big, "bangers", 48, fill=t["yellow"] if dark else t["red"], ls=2.0,
                      extra=f'stroke="{BLK}" stroke-width="6.5" paint-order="stroke" stroke-linejoin="round"'))
    out.append(d.text(mx - 1, 97, big, "bangers", 48, fill=t["yellow"] if dark else "#FFFFFF", ls=2.0,
                      extra=f'stroke="{BLK}" stroke-width="3" paint-order="stroke" stroke-linejoin="round"'))
    out.append(spider_small(mx + 148, 86, 24, ink, 0))
    out.append(f'<line x1="204" y1="14" x2="204" y2="110" stroke="{ink}" stroke-width="2.8"/>')

    # ---------------- columns ----------------
    x0s = [220, 433, 646]
    col_w = 190
    for i, h in enumerate(headlines[:3]):
        x = x0s[i]
        acc = acc_default[i % 3]
        if i:
            out.append(f'<line x1="{x - 12}" y1="14" x2="{x - 12}" y2="110" stroke="{ink}" stroke-width="1.1" stroke-dasharray="3 4" opacity=".4"/>')
        kicker = h["kicker"].upper()
        ksize = _fit("jetbrains700", kicker, col_w - 13 - len(kicker) * 0.8, 9.6, 7.8)
        out.append(f'<circle cx="{x + 5}" cy="18.3" r="4" fill="{acc}"/>')
        out.append(d.text(x + 13, 22, kicker, "jetbrains700", ksize, fill=ink, ls=0.8, opacity=.92))
        out.append(f'<line x1="{x}" y1="30" x2="{x + col_w}" y2="30" stroke="{ink}" stroke-width="2.2"/>')
        text = h["headline"].upper()
        size = 19.0
        lines = wrap_text("bangers", text, size, col_w, 0.5)
        while len(lines) > 4 and size > 13.6:
            size -= 0.8
            lines = wrap_text("bangers", text, size, col_w, 0.5)
        if len(lines) > 4:
            lines = lines[:4]
            last = lines[-1]
            while text_w("bangers", last + "…", size, 0.5) > col_w and len(last) > 4:
                last = last[:-1]
            lines[-1] = last.rstrip() + "…"
        lh = round(size * 1.02, 1)
        for li, ln in enumerate(lines):
            out.append(d.text(x, 48 + li * lh, ln, "bangers", size, fill=ink, ls=0.5))

    # ---------------- ticker band ----------------
    out.append(f'<rect x="3" y="{ty0}" width="852" height="{ty1 - ty0}" fill="{ticker_fill}"/>')
    out.append(f'<line x1="3" y1="{ty0}" x2="855" y2="{ty0}" stroke="{t["yellow"]}" stroke-width="2.2"/>')
    tag_w = 58
    d.define(f'<clipPath id="tClip"><rect x="{3 + tag_w + 13}" y="{ty0 + 2.2}" '
             f'width="{852 - tag_w - 13}" height="{ty1 - ty0 - 2.2}"/></clipPath>')
    out.append(f'<rect x="3" y="{ty0 + 2.2}" width="{tag_w}" height="{ty1 - ty0 - 2.2}" fill="{t["yellow"]}"/>')
    out.append(f'<polygon points="{3 + tag_w},{ty0 + 2.2} {3 + tag_w + 13},{ty0 + 2.2} {3 + tag_w},{ty1} {3 - 10},{ty1}" fill="{t["yellow"]}"/>')
    out.append(d.text(3 + tag_w / 2, ty0 + 27.5, "WIRE", "bangers", 19, fill=BLK, anchor="middle", ls=1.4))

    t_size = 11.6
    t_ls = 0.3
    w1 = text_w("jetbrains700", ticker, t_size, t_ls)
    tyb = ty0 + 26.5
    tx0 = 3 + tag_w + 25
    if still:
        out.append('<g clip-path="url(#tClip)">')
        out.append(f'<text x="{tx0}" y="{tyb}" font-family="JetBrains Mono" font-weight="700" font-size="{t_size}" fill="{CREAM}" letter-spacing="{t_ls}">{esc(ticker)}</text>')
        d.usages.append(("jetbrains700", ticker))
        out.append('</g>')
    else:
        copies = max(2, math.ceil((852 - tx0) / max(w1, 1)) + 2)
        out.append('<g clip-path="url(#tClip)"><g class="tick">')
        for j in range(copies):
            out.append(d.text(tx0 + j * w1, tyb, ticker, "jetbrains700", t_size, fill=CREAM, ls=t_ls))
        out.append('</g></g>')
        d.style(f".tick{{animation:tick {max(18.0, w1 / 42.0):.1f}s linear infinite}}"
                f"@keyframes tick{{from{{transform:translateX(0)}}to{{transform:translateX(-{w1:.1f}px)}}}}")

    out.append("</g>")  # clip
    out.append(f'<rect x="3" y="3" width="852" height="162" rx="14" fill="none" stroke="{ink}" stroke-width="4.5"/>')
    d.add("".join(out))

    return d.finish(
        "The Daily Bugle — live headlines",
        "Newspaper strip with three headlines: " + " | ".join(h["kicker"] + ": " + h["headline"] for h in headlines[:3]),
    )


# ---------------------------------------------------------------------------
# FOOTER — thanks for swinging by (864 x 300)
# ---------------------------------------------------------------------------

def build_footer2(t: dict, still: bool = False, footer_line: str = "NEXT ISSUE: WHATEVER WE BUILD TOGETHER",
                  footer_note: str = "Open to AI engineering roles, RAG/agent builds and open-source collabs.",
                  email: str = "aradhgoyal1604@gmail.com", handle: str = "Twinion16") -> str:
    W, H = 864, 300
    d = Doc(t, W, H, still)
    dark = t["mode"] == "dark"
    ink = t["ink"]
    paper = "#0B0A16" if dark else "#FFF6E4"
    shadow = t["magenta"] if dark else t["red"]

    if dark:
        s0, s1, s2, horizon = "#05040F", "#170F3F", "#3A166E", "#7A2A8F"
        far_col, far_op = "#1B1145", 0.9
        tower_fill, tower_edge = "#080614", "#FFFFFF"
        orb1, orb2, orb_glow = "#FFFFFF", "#B7A6FF", "#8E6BFF"
        win_off = "#2A1F5E"
        window_cols = ["#FFE14D", "#28E6FF", "#FF3D9A", "#FFE9C4"]
        street = "#070513"
        web_col = "#F5F2FF"
    else:
        s0, s1, s2, horizon = "#16166B", "#3E2FBE", "#C93F7C", "#FFA45C"
        far_col, far_op = "#2E2488", 0.86
        tower_fill, tower_edge = "#0A0820", "#FFFFFF"
        orb1, orb2, orb_glow = "#FFF3A6", "#FFB13B", "#FF8A1F"
        win_off = "#2C2468"
        window_cols = ["#FFD23F", "#FFE9A8", "#FF7A1A", "#FFFFFF", "#00D4F5"]
        street = "#080718"
        web_col = "#FFE9C4"

    STREET_Y = 260
    d.define(f'<linearGradient id="fSky" x1="0" y1="0" x2="0" y2="1">'
             f'<stop offset="0" stop-color="{s0}"/><stop offset=".5" stop-color="{s1}"/>'
             f'<stop offset=".85" stop-color="{s2}"/><stop offset="1" stop-color="{horizon}"/></linearGradient>')
    d.define(f'<radialGradient id="fOrb" cx=".4" cy=".35" r=".8"><stop offset="0" stop-color="{orb1}"/>'
             f'<stop offset="1" stop-color="{orb2}"/></radialGradient>')
    d.define(f'<radialGradient id="fOrbGlow" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="{orb_glow}" stop-opacity=".6"/>'
             f'<stop offset="1" stop-color="{orb_glow}" stop-opacity="0"/></radialGradient>')
    d.define(halftone_def("htF", "#FFFFFF", 10, 2.0, 32, opacity=0.09))
    d.define(halftone_def("htFO", orb2, 8, 2.0, 28, opacity=0.36))
    d.define('<clipPath id="fClip"><rect x="3" y="3" width="852" height="286" rx="14"/></clipPath>')
    d.define('<clipPath id="fOrbClip"><circle cx="652" cy="104" r="70"/></clipPath>')

    out: list[str] = []
    out.append(f'<rect x="8" y="8" width="852" height="286" rx="16" fill="{shadow}"/>')
    out.append(f'<rect x="3" y="3" width="852" height="286" rx="14" fill="{street}" stroke="{ink}" stroke-width="4.5"/>')
    out.append('<g clip-path="url(#fClip)">')
    out.append('<rect x="3" y="3" width="852" height="281" fill="url(#fSky)"/>')
    out.append('<rect x="3" y="3" width="852" height="96" fill="url(#htF)"/>')

    rnd = random.Random(99)
    if dark:
        for i in range(34):
            x = rnd.uniform(10, 856)
            y = rnd.uniform(8, 212)
            if (x - 652) ** 2 + (y - 104) ** 2 < 96 ** 2:
                continue
            r = rnd.choice([0.8, 1.0, 1.3, 1.7])
            tw = "" if still else f' class="tw" style="animation-delay:{rnd.uniform(0, 3):.2f}s;animation-duration:{rnd.uniform(2.6, 4.6):.2f}s"'
            out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="#FFFFFF" opacity="{rnd.uniform(.35, .9):.2f}"{tw}/>')
    else:
        for cx, cy, sc, op in [(470, 78, 0.6, .5), (792, 172, 0.52, .45), (420, 38, 0.4, .3)]:
            out.append(f'<g transform="translate({cx} {cy}) scale({sc})" fill="#FFE1D2" opacity="{op}">'
                       '<path d="M-62 16 a20 20 0 0 1 10 -36 a26 26 0 0 1 46 -14 a24 24 0 0 1 44 8 a19 19 0 0 1 22 26 a16 16 0 0 1 -10 16 Z"/></g>')

    # moon
    out.append(f'<circle cx="652" cy="104" r="136" fill="url(#fOrbGlow)" class="{"glow" if not still else ""}"/>')
    out.append(f'<circle cx="652" cy="104" r="70" fill="url(#fOrb)" stroke="{BLK}" stroke-width="5.5"/>')
    out.append('<rect x="578" y="30" width="148" height="148" fill="url(#htFO)" clip-path="url(#fOrbClip)"/>')
    if dark:
        out.append('<g clip-path="url(#fOrbClip)" fill="#6F5DC0" opacity=".4">'
                   '<circle cx="620" cy="77" r="14"/><circle cx="666" cy="128" r="19"/><circle cx="690" cy="73" r="8"/><circle cx="610" cy="138" r="9"/></g>')

    # far skyline
    rndf = random.Random(41)
    fx = 3
    far = []
    while fx < 858:
        fw = rndf.randint(18, 40)
        fh = rndf.randint(22, 68)
        far.append(f'<rect x="{fx}" y="{STREET_Y - fh}" width="{fw}" height="{fh + 4}"/>')
        if rndf.random() < 0.3:
            far.append(f'<rect x="{fx + fw * 0.35:.0f}" y="{STREET_Y - fh - 8}" width="{fw * 0.3:.0f}" height="8"/>')
        fx += fw + rndf.randint(0, 6)
    out.append(f'<g fill="{far_col}" opacity="{far_op}">' + "".join(far) + "</g>")
    near_far = skyline(61, 3, 855, STREET_Y + 6, 17, 42, tower_fill, window_cols + [win_off, win_off], 0.16)
    out.append(f'<g opacity=".97">{near_far}</g>')
    out.append(f'<rect x="3" y="{STREET_Y}" width="852" height="{H - 11 - STREET_Y}" fill="{street}"/>')
    out.append(f'<line x1="3" y1="{STREET_Y}" x2="855" y2="{STREET_Y}" stroke="{"#28E6FF" if dark else "#FFE9C4"}" stroke-width="1.3" opacity=".4"/>')

    # ---- swinging hero into the moon ----
    pivot_x, pivot_y = 770, -20
    hand_y = 86
    sc = 0.60
    tilt = ' rotate(14)' if still else ''
    out.append(f'<g transform="translate({pivot_x} {pivot_y}){tilt}">')
    if not still:
        out.append('<animateTransform attributeName="transform" type="rotate" additive="sum" '
                   'values="-9;9;-9" keyTimes="0;0.5;1" calcMode="spline" keySplines="0.42 0 0.58 1;0.42 0 0.58 1" '
                   'dur="4.8s" repeatCount="indefinite"/>')
    out.append(f'<line x1="0" y1="0" x2="0" y2="{hand_y}" stroke="{web_col}" stroke-width="3.2" stroke-linecap="round"/>')
    out.append(f'<path d="M-19 17 L-6 9 L0 0 L8 10 L20 19 M-11 3 L-16 -11 M11 8 L22 -4" fill="none" stroke="{web_col}" stroke-width="2.9" stroke-linecap="round"/>')
    out.append(f'<g transform="translate(0 {hand_y}) scale({sc})">{swing_figure(t, still)}</g>')
    out.append('</g>')

    # ---- caption card ----
    card_x, card_y, card_w, card_h = 28, 34, 478, 190
    out.append('<g transform="rotate(-1.1 267 129)">')
    out.append(f'<rect x="{card_x + 7}" y="{card_y + 7}" width="{card_w}" height="{card_h}" rx="8" fill="{shadow}"/>')
    out.append(f'<rect x="{card_x}" y="{card_y}" width="{card_w}" height="{card_h}" rx="6" fill="{paper}" stroke="{ink}" stroke-width="4.2"/>')
    out.append(f'<rect x="{card_x + 1}" y="{card_y + 1}" width="11" height="{card_h - 2}" fill="{t["red"] if not dark else t["cyan"]}"/>')
    cx = card_x + 28

    # tab
    tab = "THE END?"
    tw = text_w("bangers", tab, 17, 1.2) + 22
    out.append(f'<polygon points="{cx + 4},{card_y + 12} {cx + tw + 4:.1f},{card_y + 12} {cx + tw - 2:.1f},{card_y + 39} {cx - 2},{card_y + 39}" fill="{t["yellow"]}"/>')
    out.append(f'<polygon points="{cx + 2},{card_y + 9} {cx + tw + 2:.1f},{card_y + 9} {cx + tw - 3:.1f},{card_y + 36} {cx - 3},{card_y + 36}" fill="{BLK}"/>')
    out.append(d.text(cx + tw / 2, card_y + 27.6, tab, "bangers", 17, fill=t["yellow"], anchor="middle", ls=1.2))
    out.append(d.text(cx + tw + 12, card_y + 26, "ISSUE #00 · SEE YOU NEXT TIME", "jetbrains700", 8.8, fill=t["muted"], ls=0.7))

    # big headline
    h1, h2 = "THANKS FOR", "SWINGING BY!"
    out.append(d.text(cx, card_y + 80, h1, "bangers", 38, fill=ink, ls=1.2))
    w_h1 = text_w("bangers", h1, 38, 1.2)
    out.append(d.text(cx + w_h1 + 10, card_y + 80, h2, "bangers", 38, fill=t["red"] if not dark else t["magenta"], ls=1.2,
                      extra=f'stroke="{BLK}" stroke-width="3.6" paint-order="stroke" stroke-linejoin="round"' if dark else ""))
    out.append(f'<path d="M{cx} {card_y + 91} q {card_w - 100} 9 {card_w - 86} 0" fill="none" stroke="{t["yellow"] if dark else t["yellow2"]}" stroke-width="4.2" stroke-linecap="round"/>')

    out.append(d.text(cx, card_y + 113, footer_line, "spacegrotesk700", 15.5, fill=ink, ls=0.3))
    note_lines = wrap_text("spacegrotesk500", footer_note, 13.2, card_w - 56)
    for i, ln in enumerate(note_lines[:2]):
        out.append(d.text(cx, card_y + 134 + i * 16.4, ln, "spacegrotesk500", 13.2, fill=t["ink2"]))

    # contact chips
    chip_y = card_y + 160
    chip_h = 22
    e_txt = f"EMAIL · {email}"
    e_w = text_w("jetbrains700", e_txt, 10.8, 0.2) + 20
    g_txt = f"GITHUB · @{handle}"
    g_w = text_w("jetbrains700", g_txt, 10.8, 0.2) + 20
    out.append(f'<rect x="{cx}" y="{chip_y}" width="{e_w:.1f}" height="{chip_h}" rx="11" fill="{BLK}"/>')
    out.append(d.text(cx + 10, chip_y + 14.6, e_txt, "jetbrains700", 10.8, fill=CREAM, ls=0.2))
    gx = cx + e_w + 8
    out.append(f'<rect x="{gx:.1f}" y="{chip_y}" width="{g_w:.1f}" height="{chip_h}" rx="11" fill="{BLK}"/>')
    out.append(d.text(gx + 10, chip_y + 14.6, g_txt, "jetbrains700", 10.8, fill=t["yellow"], ls=0.2))
    out.append('</g>')  # card rotate

    # bottom-right credit strip
    out.append(d.text(838, 271, "TWINION16 COMICS · ISSUE #00", "jetbrains700", 9.8, fill=CREAM, anchor="end", ls=0.8,
                      extra=f'stroke="{BLK}" stroke-width="3.5" paint-order="stroke" stroke-linejoin="round"'))
    out.append(d.text(838, 284, "PRINTED ON THE WEB · REFRESHED DAILY BY GITHUB ACTIONS", "jetbrains500", 8.6, fill=CREAM,
                      anchor="end", ls=0.5, opacity=0.92,
                      extra=f'stroke="{BLK}" stroke-width="3.5" paint-order="stroke" stroke-linejoin="round"'))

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
    A, B, C = "✦", "·", "★"
    heads = [
        {"kicker": "LATEST COMMIT · 0f59c6c", "headline": "Merge PR #36: RTT jump speed estimate"},
        {"kicker": "IN THE LAB · NEXT ARC", "headline": "RAG ENGINE + AGENTS: first look at what comes next"},
        {"kicker": "CITY DESK · CONTRIBUTIONS", "headline": f"{stats['total']} contributions, a {stats['streak']}-day streak and a {stats['busiest']['count']}-commit day"},
    ]
    tick = ("LATEST: 0f59c6c Merge PR #36: RTT jump speed estimate  ★  MULTILINK: 0 stars · 0 forks · last push Dec 31  ★  "
            "CITY DESK: 88 contributions in 370 days · 4-day streak  ★  NEXT ARC: RAG ENGINE + AGENTS in development  ★  "
            "SEND A SIGNAL: aradhgoyal1604@gmail.com  ★  REFRESHED DAILY BY GITHUB ACTIONS  ★  ")
    for mode in ("light", "dark"):
        t = THEMES[mode]
        (outdir / f"_bug2_{mode}.svg").write_text(build_bugle2(t, heads, tick, still=True), encoding="utf-8")
        (outdir / f"_bug2_a_{mode}.svg").write_text(build_bugle2(t, heads, tick, still=False), encoding="utf-8")
        (outdir / f"_foot2_{mode}.svg").write_text(build_footer2(t, still=True, footer_line=prof["footer_line"], footer_note=prof["footer_note"], email=prof["email"], handle=prof["handle"]), encoding="utf-8")
        (outdir / f"_foot2_a_{mode}.svg").write_text(build_footer2(t, still=False, footer_line=prof["footer_line"], footer_note=prof["footer_note"], email=prof["email"], handle=prof["handle"]), encoding="utf-8")
    html = (
        '<!doctype html><html><body style="margin:0;background:#222;padding:10px">'
        '<img src="_bug2_light.svg" style="width:864px;display:block;margin-bottom:10px">'
        '<img src="_bug2_dark.svg" style="width:864px;display:block;margin-bottom:10px">'
        '<img src="_foot2_light.svg" style="width:864px;display:block;margin-bottom:10px">'
        '<img src="_foot2_dark.svg" style="width:864px;display:block;margin-bottom:10px">'
        '</body></html>'
    )
    (outdir / "_misc2.html").write_text(html, encoding="utf-8")
    print("misc2 preview written")
