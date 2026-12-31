"""HERO figure (hand-authored swinging hero) + the 'THE THWIP' masthead scene."""
from __future__ import annotations

import math
import random

from svgkit import (
    Doc, LIGHT, DARK, THEMES, halftone_def, spider_emblem, spider_small, burst_points,
    text_w, wrap_text, esc,
)


def _limb(d: str, color: str, w: float, cap: str = "round") -> str:
    return f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{w:g}" stroke-linecap="{cap}" stroke-linejoin="round"/>'


def swing_figure(t: dict, still: bool = False) -> str:
    """Swinging hero, local origin = the hand gripping the web line at (0,0).

    Symbiote (dark) suit vs classic red/blue suit (light) share the same pose.
    Total height about 265 units; character hangs down from the web hand.
    """
    dark = t["mode"] == "dark"
    ink = "#07060C" if dark else t["ink"]
    rim = "#F2EEFF" if dark else t["ink"]
    red = t["red"]
    blue = t["blue"]
    OW = 9  # outline extra width

    raised_arm = "M30 66 L15 36 L2 4"
    trail_arm = "M26 82 L-14 98 L-36 130"
    thigh_front = "M0 150 L-44 160 L-58 206"
    thigh_back = "M8 156 L46 184 L36 230"
    boots_front = "M-52 186 L-58 206"
    boots_back = "M41 210 L36 230"
    torso_pts = "6.6,60.7 57.4,79.3 17.0,157.5 -13.0,146.5"

    out = []
    # ---------------- outline layer ----------------
    out.append(f'<g fill="none" stroke="{rim}" stroke-linecap="round" stroke-linejoin="round">')
    out.append(f'<path d="{trail_arm}" stroke-width="{20 + OW}"/>')
    out.append(f'<path d="{thigh_back}" stroke-width="{26 + OW}"/>')
    out.append(f'<ellipse cx="28" cy="238" rx="18" ry="10" transform="rotate(18 28 238)" fill="{rim}" stroke-width="{OW}"/>')
    out.append(f'<ellipse cx="-38" cy="134" rx="12.5" ry="12.5" fill="{rim}" stroke-width="{OW}"/>')
    out.append(f'<polygon points="{torso_pts}" fill="{rim}" stroke-width="{OW}"/>')
    out.append(f'<path d="{thigh_front}" stroke-width="{26 + OW}"/>')
    out.append(f'<ellipse cx="-66" cy="214" rx="19" ry="10" transform="rotate(-24 -66 214)" fill="{rim}" stroke-width="{OW}"/>')
    out.append(f'<path d="{raised_arm}" stroke-width="{22 + OW}"/>')
    out.append(f'<ellipse cx="0" cy="2" rx="12" ry="12" fill="{rim}" stroke-width="{OW}"/>')
    out.append(f'<g transform="rotate(-18 40 24)"><ellipse cx="40" cy="24" rx="21" ry="25" fill="{rim}" stroke-width="{OW}"/></g>')
    out.append("</g>")

    # ---------------- colour layer ----------------
    if dark:
        body = "#0B0A15"
        out.append(f'<g fill="{body}" stroke="{body}" stroke-linecap="round" stroke-linejoin="round">')
        out.append(f'<path d="{trail_arm}" fill="none" stroke-width="20"/>')
        out.append(f'<path d="{thigh_back}" fill="none" stroke-width="26"/>')
        out.append(f'<ellipse cx="28" cy="238" rx="18" ry="10" transform="rotate(18 28 238)" stroke="none"/>')
        out.append(f'<ellipse cx="-38" cy="134" rx="12.5" ry="12.5" stroke="none"/>')
        out.append(f'<polygon points="{torso_pts}" stroke-width="3"/>')
        out.append(f'<path d="{thigh_front}" fill="none" stroke-width="26"/>')
        out.append(f'<ellipse cx="-66" cy="214" rx="19" ry="10" transform="rotate(-24 -66 214)" stroke="none"/>')
        out.append(f'<path d="{raised_arm}" fill="none" stroke-width="22"/>')
        out.append(f'<ellipse cx="0" cy="2" rx="12" ry="12" stroke="none"/>')
        out.append(f'<g transform="rotate(-18 40 24)"><ellipse cx="40" cy="24" rx="21" ry="25" stroke="none"/></g>')
        out.append("</g>")
        # subtle symbiote sheen along the torso
        out.append('<polygon points="12,66 22,69 0,148 -8,146" fill="#2B2A4A" opacity=".55"/>')
        # chest emblem (white, big)
        out.append(spider_emblem(21.5, 99, 46, "#F5F2FF", angle=-20))
        # eyes (big jagged white lenses)
        out.append('<g transform="rotate(-18 40 24)">')
        out.append(f'<path d="M21 5 C6 13 3 31 18 38 C29 31 32 16 21 5 Z" fill="#F5F2FF" stroke="{ink}" stroke-width="2.5" stroke-linejoin="round"/>')
        out.append(f'<path d="M53 5 C41 13 39 29 51 37 C65 31 66 14 53 5 Z" fill="#F5F2FF" stroke="{ink}" stroke-width="2.5" stroke-linejoin="round"/>')
        out.append("</g>")
    else:
        out.append('<g stroke-linecap="round" stroke-linejoin="round">')
        # trailing arm (red)
        out.append(_limb(trail_arm, red, 20))
        out.append(f'<ellipse cx="-38" cy="134" rx="12.5" ry="12.5" fill="{red}"/>')
        # back leg (blue) + red boot
        out.append(_limb(thigh_back, blue, 26))
        out.append(f'<ellipse cx="28" cy="238" rx="18" ry="10" transform="rotate(18 28 238)" fill="{red}"/>')
        out.append(_limb(boots_back, red, 25.5))
        # torso red + blue side panel
        out.append(f'<polygon points="{torso_pts}" fill="{red}" stroke="{red}" stroke-width="3"/>')
        out.append('<polygon points="57.4,79.3 47.8,74.8 8.6,152.4 17.0,157.5" fill="' + blue + '"/>')
        # front leg (blue) + red boot
        out.append(_limb(thigh_front, blue, 26))
        out.append(f'<ellipse cx="-66" cy="214" rx="19" ry="10" transform="rotate(-24 -66 214)" fill="{red}"/>')
        out.append(_limb(boots_front, red, 25.5))
        # raised arm (red)
        out.append(_limb(raised_arm, red, 22))
        out.append(f'<ellipse cx="0" cy="2" rx="12" ry="12" fill="{red}"/>')
        # head
        out.append('<g transform="rotate(-18 40 24)">')
        out.append(f'<ellipse cx="40" cy="24" rx="21" ry="25" fill="{red}"/>')
        # web lines on mask
        out.append(f'<path d="M40 3 L40 46 M29 7 Q24 24 30 41 M51 7 Q57 24 50 41" fill="none" stroke="{ink}" stroke-width="1.4" opacity=".65"/>')
        out.append(f'<path d="M27 17 Q40 12 53 17 M26 31 Q40 36 54 31" fill="none" stroke="{ink}" stroke-width="1.3" opacity=".55"/>')
        # lenses
        out.append(f'<path d="M22 11 C11 18 10 30 21 35 C28 29 29 19 22 11 Z" fill="#FFFFFF" stroke="{ink}" stroke-width="3.2" stroke-linejoin="round"/>')
        out.append(f'<path d="M51 10 C40 16 37 28 47 34 C58 29 59 17 51 10 Z" fill="#FFFFFF" stroke="{ink}" stroke-width="3.2" stroke-linejoin="round"/>')
        out.append("</g>")
        # web lines on torso + emblem
        out.append(f'<path d="M18 74 Q34 98 10 140 M30 78 Q46 100 22 132" fill="none" stroke="{ink}" stroke-width="1.4" opacity=".45"/>')
        out.append(spider_emblem(21.5, 99, 35, ink, angle=-20))
        out.append("</g>")
    return "".join(out)


# ---------------------------------------------------------------------------
# skyline helper
# ---------------------------------------------------------------------------

def skyline(seed: int, x0: int, x1: int, base_y: int, hmin: int, hmax: int, fill: str,
            win_cols: list[str] | None = None, win_ratio: float = 0.16) -> str:
    rnd = random.Random(seed)
    parts = []
    x = x0
    while x < x1:
        w = rnd.randint(28, 62)
        h = rnd.randint(hmin, hmax)
        top = base_y - h
        parts.append(f'<rect x="{x}" y="{top}" width="{w}" height="{h}" fill="{fill}"/>')
        r = rnd.random()
        if r < 0.28:
            parts.append(f'<rect x="{x + w*0.3:.0f}" y="{top - 9}" width="{w*0.4:.0f}" height="9" fill="{fill}"/>')
            parts.append(f'<line x1="{x + w*0.5:.0f}" y1="{top - 9}" x2="{x + w*0.5:.0f}" y2="{top - 30}" stroke="{fill}" stroke-width="2.5"/>')
        elif r < 0.48:
            parts.append(f'<rect x="{x + w*0.6:.0f}" y="{top - 8}" width="{w*0.22:.0f}" height="8" fill="{fill}"/>')
        if win_cols:
            cols = max(1, int((w - 8) // 9))
            rows = max(1, int((h - 10) // 11))
            for c in range(cols):
                for rr in range(rows):
                    if rnd.random() > win_ratio:
                        continue
                    colr = rnd.choice(win_cols)
                    parts.append(
                        f'<rect x="{x + 5 + c*9}" y="{top + 7 + rr*11}" width="4.5" height="5.5" fill="{colr}" opacity=".9"/>'
                    )
        x += w + rnd.randint(1, 6)
    return "".join(parts)


# ---------------------------------------------------------------------------
# HERO scene: "THE THWIP"
# ---------------------------------------------------------------------------

def build_hero(t: dict, still: bool = False, name: str = "ARADHY", tagline: str = "AI ENGINEER · RAG & AGENTS · SYSTEMS BUILDER",
               positioning: str = "Building MultiLink — multipath internet bonding in Rust.") -> str:
    W, H = 1150, 500
    d = Doc(t, W, H, still)
    dark = t["mode"] == "dark"
    ink = t["ink"]
    paper = t["paper"]

    # ---------------- defs ----------------
    d.define(
        f'<linearGradient id="sky" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0" stop-color="{t["bg0"]}"/><stop offset=".58" stop-color="{t["bg1"]}"/>'
        f'<stop offset="1" stop-color="{t["bg2"]}"/></linearGradient>'
    )
    if dark:
        d.define(
            '<radialGradient id="orbglow" cx=".5" cy=".5" r=".5">'
            '<stop offset="0" stop-color="#9A7BFF" stop-opacity=".55"/><stop offset=".55" stop-color="#7A3CFF" stop-opacity=".22"/>'
            '<stop offset="1" stop-color="#7A3CFF" stop-opacity="0"/></radialGradient>'
            '<radialGradient id="orb" cx=".38" cy=".34" r=".75">'
            '<stop offset="0" stop-color="#FFFFFF"/><stop offset=".6" stop-color="#DCD4FF"/><stop offset="1" stop-color="#9F8CFF"/></radialGradient>'
        )
    else:
        d.define(
            '<radialGradient id="orbglow" cx=".5" cy=".5" r=".5">'
            '<stop offset="0" stop-color="#FFE066" stop-opacity=".8"/><stop offset=".6" stop-color="#FFB13B" stop-opacity=".28"/>'
            '<stop offset="1" stop-color="#FFB13B" stop-opacity="0"/></radialGradient>'
            '<radialGradient id="orb" cx=".4" cy=".35" r=".8">'
            '<stop offset="0" stop-color="#FFF3A6"/><stop offset=".55" stop-color="#FFD23F"/><stop offset="1" stop-color="#FF8A1F"/></radialGradient>'
        )
    d.define(halftone_def("ht", ink, 11, 2.6, 32, opacity=0.30 if dark else 0.22))
    d.define(halftone_def("htw", "#FFFFFF", 9, 2.0, 32, opacity=0.10))
    d.define(f'<clipPath id="orbclip"><circle cx="1078" cy="122" r="112"/></clipPath>')
    d.define('<clipPath id="frame"><rect width="1150" height="500"/></clipPath>')

    out = []
    out.append('<g clip-path="url(#frame)">')
    # sky
    out.append(f'<rect width="{W}" height="{H}" fill="url(#sky)"/>')

    # halftone texture: big diagonal band + corner dots
    out.append(f'<polygon points="640,0 1150,0 1150,120 700,330" fill="url(#ht)" opacity="{0.55 if dark else 0.5}"/>')
    out.append(f'<rect x="0" y="330" width="1150" height="170" fill="url(#ht)" opacity="{0.35 if dark else 0.3}"/>')

    # orb (sun / moon) partially cropped at top-right
    out.append('<circle cx="1078" cy="122" r="260" fill="url(#orbglow)" class="pulseGlow"/>')
    out.append('<circle cx="1078" cy="122" r="112" fill="url(#orb)" stroke="' + ink + '" stroke-width="5"/>')
    # orb detail
    if dark:
        out.append('<g clip-path="url(#orbclip)" fill="#7C6BC4" opacity=".45">'
                   '<circle cx="1030" cy="86" r="20"/><circle cx="1062" cy="158" r="28"/><circle cx="1122" cy="98" r="13"/>'
                   '<circle cx="1104" cy="186" r="16"/></g>')
        out.append('<g clip-path="url(#orbclip)"><rect x="960" y="140" width="240" height="120" fill="url(#htw)"/></g>')
    else:
        out.append('<g clip-path="url(#orbclip)"><rect x="960" y="112" width="240" height="140" fill="url(#ht)" opacity=".8"/></g>')
        # sun rays
        for i, ang in enumerate(range(-150, 30, 24)):
            r1, r2 = 132, 158 + (i % 2) * 18
            x1 = 1078 + r1 * math.cos(math.radians(ang)); y1 = 122 + r1 * math.sin(math.radians(ang))
            x2 = 1078 + r2 * math.cos(math.radians(ang)); y2 = 122 + r2 * math.sin(math.radians(ang))
            out.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{ink}" stroke-width="5" stroke-linecap="round" opacity=".85"/>')

    # stars (dark) / clouds (light)
    if dark:
        stars = [(690, 44, 1.6), (746, 96, 1.2), (612, 70, 1.4), (980, 44, 1.8), (1118, 32, 1.4), (864, 34, 1.1),
                 (1052, 256, 1.3), (700, 190, 1.1), (1130, 300, 1.5), (900, 240, 1.2)]
        for i, (x, y, r) in enumerate(stars):
            out.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="#FFFFFF" opacity=".8" class="twinkle" style="animation-delay:{i * 0.6:.1f}s"/>')
    else:
        # comic clouds
        for cx, cy, sc in [(760, 70, 1.0), (1010, 250, 0.8), (640, 150, 0.65)]:
            out.append(
                f'<g transform="translate({cx} {cy}) scale({sc})" fill="{paper}" stroke="{ink}" stroke-width="4" opacity=".95" class="cloud">'
                '<path d="M-62 16 a20 20 0 0 1 10 -36 a26 26 0 0 1 46 -14 a24 24 0 0 1 44 8 a19 19 0 0 1 22 26 a16 16 0 0 1 -10 16 Z"/></g>'
            )

    # speed streaks behind hero
    for x1, y1, x2, y2, w, op in [(760, 120, 690, 190, 4, .5), (940, 200, 1000, 250, 3.5, .4), (700, 250, 660, 300, 3, .35)]:
        out.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{ink}" stroke-width="{w}" stroke-linecap="round" opacity="{op}"/>')

    # ---------------- skyline layers ----------------
    far_col = "#8E9BF2" if not dark else "#241650"
    mid_col = "#4347A8" if not dark else "#170F36"
    near_col = "#1D1C52" if not dark else "#08060F"
    near_win = [t["yellow"], "#FFD23F", "#FFE9A8"] if not dark else [t["cyan"], t["magenta"], t["yellow"]]
    out.append(f'<g class="driftFar">{skyline(11, -40, 1220, 500, 54, 96, far_col)}</g>')
    out.append(f'<g class="driftMid">{skyline(23, -40, 1220, 500, 40, 78, mid_col)}</g>')
    out.append(f'<g class="driftNear">{skyline(37, -40, 1220, 500, 26, 58, near_col, near_win, 0.13)}</g>')

    # ---------------- swinging hero ----------------
    pivot_x, pivot_y = 866, -30
    hand_y = 236
    web_in = "M-26 24 L-8 12 L0 0 L10 14 L28 26 M-14 4 L-22 -16 M16 10 L30 -6"
    tilt = ' rotate(-11)' if still else ''
    out.append(f'<g transform="translate({pivot_x} {pivot_y}){tilt}">')
    if not still:
        out.append('<animateTransform attributeName="transform" type="rotate" additive="sum" '
                   'values="-15.5;15.5;-15.5" keyTimes="0;0.5;1" calcMode="spline" '
                   'keySplines="0.42 0 0.58 1;0.42 0 0.58 1" dur="5.6s" repeatCount="indefinite"/>')
    # web strands
    web_col = "#F5F2FF" if dark else ink
    out.append(f'<line x1="0" y1="0" x2="0" y2="{hand_y}" stroke="{web_col}" stroke-width="4.5" stroke-linecap="round"/>')
    out.append(f'<line x1="3" y1="0" x2="10" y2="{hand_y - 20}" stroke="{web_col}" stroke-width="2" opacity=".55"/>')
    out.append(f'<path d="{web_in}" fill="none" stroke="{web_col}" stroke-width="4" stroke-linecap="round"/>')
    out.append(f'<g transform="translate(0 {hand_y}) scale(0.99)">{swing_figure(t, still)}</g>')
    out.append('</g>')

    # ---------------- title block ----------------
    blk = "#0C0B16"  # comic black, theme-independent
    cream = "#FFE9C4"

    # hanging letters of the name (sized to fit the left column)
    gaps = 13
    target_total = 636
    raw_w = {ch: text_w("delagothic", ch, 100) for ch in set(name)}
    k = sum(raw_w[ch] for ch in name)
    size = (target_total - gaps * (len(name) - 1)) / k * 100
    widths = [raw_w[ch] * size / 100 for ch in name]
    total = sum(widths) + gaps * (len(name) - 1)
    x = 62.0
    letter_offsets = [6, -14, 8, -8, 10, -12, 4, -6]
    anchors = []
    cx = x
    for i, ch in enumerate(name):
        w = widths[i]
        anchors.append((cx + w / 2, w, letter_offsets[i % len(letter_offsets)]))
        cx += w + gaps

    # top caption strip
    cap_l, cap_r = "TWINION16 COMICS", "ISSUE #00 · THE ORIGIN"
    wl = text_w("bangers", cap_l, 22, 1.5)
    wr = text_w("bangers", cap_r, 22, 1.2)
    cap_w = 28 + wl + 34 + wr + 16
    out.append(f'<g transform="translate(58 24)">'
               f'<polygon points="8,5 {cap_w + 8:.1f},5 {cap_w:.1f},39 0,39" fill="{t["red"]}"/>'
               f'<polygon points="6,0 {cap_w + 6:.1f},0 {cap_w - 2:.1f},34 -2,34" fill="{blk}" stroke="{blk}" stroke-width="3"/>'
               f'{d.text(18, 24, cap_l, "bangers", 22, fill=t["yellow"], ls=1.5)}'
               f'<line x1="{18 + wl + 14:.1f}" y1="8" x2="{18 + wl + 14:.1f}" y2="28" stroke="{cream}" stroke-width="2" opacity=".5"/>'
               f'{d.text(cap_w - 12, 24, cap_r, "bangers", 22, fill=cream, anchor="end", ls=1.2)}'
               '</g>')

    base_baseline = 238
    # threads + letters
    for i, (ch, (ax, w, off)) in enumerate(zip(name, anchors)):
        baseline = base_baseline + off
        top = baseline - size * 0.80  # approx cap top for thread end
        thread_to = top + 4
        sway = ""
        if not still:
            dur = 4.2 + (i % 3) * 0.55
            begin = 0.15 * i
            sway = (f'<animateTransform attributeName="transform" type="rotate" '
                    f'values="-1.5 {ax:.1f} 0;1.5 {ax:.1f} 0;-1.5 {ax:.1f} 0" keyTimes="0;0.5;1" '
                    f'calcMode="spline" keySplines="0.42 0 0.58 1;0.42 0 0.58 1" dur="{dur:.2f}s" '
                    f'begin="{begin:.2f}s" repeatCount="indefinite"/>')
        fade = "" if still else f' class="fadeIn" style="animation-delay:{0.18 + i * 0.11:.2f}s"'
        out.append(f'<g>{sway}<g{fade}>')
        out.append(f'<line x1="{ax:.1f}" y1="0" x2="{ax:.1f}" y2="{thread_to:.1f}" stroke="{ink}" stroke-width="2.6"/>')
        out.append(f'<circle cx="{ax:.1f}" cy="{thread_to:.1f}" r="4.2" fill="{ink}"/>')
        # print-misregistration shadow copy
        sh_col = t["red"] if not dark else t["magenta"]
        out.append(d.text(ax + 6, baseline + 6, ch, "delagothic", size, fill=sh_col, anchor="middle", opacity=0.9))
        out.append(d.text(ax, baseline, ch, "delagothic", size, fill=ink, anchor="middle"))
        out.append('</g></g>')

    # glitch twins (whole title)
    if not still:
        for cls, dx, dy, col in [("twinC", -7, -2, t["cyan"]), ("twinM", 7, 2, t["magenta"])]:
            out.append(f'<g class="{cls}" opacity="0" aria-hidden="true">')
            for ch, (ax, w, off) in zip(name, anchors):
                out.append(d.text(ax + dx, base_baseline + off + dy, ch, "delagothic", size, fill=col, anchor="middle"))
            out.append('</g>')

    # THWIP! burst
    bx, by = x + total + 44, 88
    out.append(f'<g transform="rotate(-9 {bx:.1f} {by})">')
    if not still:
        out.append('<g class="pop">')
    out.append(f'<polygon points="{burst_points(bx, by, 66, 42, 14, seed=5)}" fill="{blk}" transform="translate(5 6)"/>')
    out.append(f'<polygon points="{burst_points(bx, by, 66, 42, 14, seed=5)}" fill="{t["yellow"]}" stroke="{blk}" stroke-width="5" stroke-linejoin="round"/>')
    out.append(f'<polygon points="{burst_points(bx, by, 45, 30, 11, seed=9)}" fill="{t["red"]}" opacity=".95"/>')
    out.append(d.text(bx, by + 14, "THWIP!", "bangers", 44, fill="#FFFFFF", anchor="middle", ls=1.5,
                      extra=f'stroke="{blk}" stroke-width="5" paint-order="stroke" stroke-linejoin="round"'))
    if not still:
        out.append('</g>')
    out.append('</g>')

    # glitch bars flashing across the title
    if not still:
        out.append(f'<g class="gbar" opacity="0"><rect x="40" y="168" width="640" height="6" fill="{t["cyan"]}" transform="rotate(-2 40 168)"/>'
                   f'<rect x="90" y="266" width="560" height="4" fill="{t["magenta"]}" transform="rotate(-2 90 266)"/></g>')

    # tagline ribbon
    rib_y = 304
    tw = text_w("spacegrotesk700", tagline, 22, 1.2)
    rib_w = tw + 54
    rib_fill = t["yellow"] if dark else ink
    rib_txt = "#0C0B16" if dark else "#FFE9C4"
    rib_shadow = t["magenta"] if dark else t["red"]
    out.append(f'<g transform="translate(58 {rib_y})">')
    out.append(f'<polygon points="10,7 {rib_w + 10:.1f},7 {rib_w:.1f},52 0,52" fill="{rib_shadow}"/>')
    out.append(f'<polygon points="8,0 {rib_w + 8:.1f},0 {rib_w - 2:.1f},45 -2,45" fill="{rib_fill}" stroke="{ink}" stroke-width="3.5" stroke-linejoin="round"/>')
    out.append(f'<rect x="10" y="0" width="10" height="45" fill="{t["red"]}"/>')
    out.append(d.text(32, 31, tagline, "spacegrotesk700", 22, fill=rib_txt, ls=1.2))
    out.append('</g>')

    # positioning strip
    py = 372
    pw = 606
    out.append(f'<g transform="translate(58 {py})">')
    out.append(f'<rect x="5" y="6" width="{pw}" height="58" rx="2" fill="{ink}" opacity=".9"/>')
    out.append(f'<rect x="0" y="0" width="{pw}" height="58" rx="2" fill="{paper}" stroke="{ink}" stroke-width="3.5"/>')
    out.append(f'<rect x="0" y="0" width="8" height="58" fill="{t["red"]}"/>')
    out.append(d.text(24, 26, "MANY STRANDS. ONE WEB.", "bangers", 24, fill=t["red"] if not dark else t["cyan"], ls=1.2))
    out.append(d.text(24, 48, positioning, "spacegrotesk500", 18.5, fill=ink))
    out.append('</g>')

    out.append('</g>')  # frame clip
    d.add("".join(out))

    # liveness / pulse styles (animated cut only)
    if not still:
        d.style(
        ".driftFar{animation:driftA 30s ease-in-out infinite alternate}"
        ".driftMid{animation:driftB 24s ease-in-out infinite alternate}"
        ".driftNear{animation:driftC 19s ease-in-out infinite alternate}"
        ".pulseGlow{animation:glowPulse 5.5s ease-in-out infinite}"
        ".twinkle{animation:twinkle 3.4s ease-in-out infinite}"
        ".cloud{animation:driftD 26s ease-in-out infinite alternate}"
        ".fadeIn{animation:fadeUp .7s cubic-bezier(.2,.9,.3,1) both}"
        ".pop{transform-box:fill-box;transform-origin:50% 50%;animation:pop .65s cubic-bezier(.2,1.7,.4,1) .6s both}"
        ".twinC{animation:twinC 6.4s steps(1,end) 1.6s infinite}"
        ".twinM{animation:twinM 6.4s steps(1,end) 1.6s infinite}"
        ".gbar{animation:gbar 6.4s linear 1.6s infinite}"
        "@keyframes driftA{from{transform:translateX(-16px)}to{transform:translateX(14px)}}"
        "@keyframes driftB{from{transform:translateX(18px)}to{transform:translateX(-14px)}}"
        "@keyframes driftC{from{transform:translateX(-10px)}to{transform:translateX(10px)}}"
        "@keyframes glowPulse{0%,100%{opacity:.75}50%{opacity:1}}"
        "@keyframes twinkle{0%,100%{opacity:.25}50%{opacity:.95}}"
        "@keyframes driftD{from{transform:translateX(-12px)}to{transform:translateX(16px)}}"
        "@keyframes fadeUp{from{opacity:0;transform:translateY(-26px)}to{opacity:1;transform:translateY(0)}}"
        "@keyframes pop{0%{transform:scale(0) rotate(-20deg);opacity:0}70%{transform:scale(1.14) rotate(3deg);opacity:1}100%{transform:scale(1) rotate(0);opacity:1}}"
        "@keyframes twinC{0%,84%,100%{opacity:0;transform:translate(0,0)}85%{opacity:.85;transform:translate(-8px,3px)}87%{opacity:.6;transform:translate(6px,-4px)}89%{opacity:.9;transform:translate(-5px,2px)}92%{opacity:0}}"
        "@keyframes twinM{0%,85%,100%{opacity:0;transform:translate(0,0)}86%{opacity:.85;transform:translate(9px,-3px)}88%{opacity:.55;transform:translate(-7px,4px)}90%{opacity:.9;transform:translate(5px,-2px)}93%{opacity:0}}"
        "@keyframes gbar{0%,85%,100%{opacity:0}86%{opacity:.85}88%{opacity:0}91%{opacity:.7}92%{opacity:0}}"
        )

    title = f"{name} — Spider-Verse masthead"
    desc = ("Comic-book masthead: the hero swings on a silk line in front of a halftone sun and a parallax city skyline. "
            f"The name {name} hangs from silk threads like a marquee. Tagline: {tagline}. {positioning}")
    return d.finish(title, desc)


if __name__ == "__main__":
    from pathlib import Path

    outdir = Path(__file__).resolve().parent.parent / "preview"
    for mode in ("light", "dark"):
        t = THEMES[mode]
        (outdir / f"_hero_still_{mode}.svg").write_text(build_hero(t, still=True), encoding="utf-8")
        (outdir / f"_hero_{mode}.svg").write_text(build_hero(t, still=False), encoding="utf-8")
    html = (
        '<!doctype html><html><body style="margin:0;background:#111">'
        '<img src="_hero_still_light.svg" width="1150" style="display:block">'
        '<img src="_hero_still_dark.svg" width="1150" style="display:block;margin-top:10px">'
        "</body></html>"
    )
    (outdir / "_hero.html").write_text(html, encoding="utf-8")
    print("hero preview written", (outdir / "_hero_still_light.svg").stat().st_size, (outdir / "_hero_still_dark.svg").stat().st_size)
