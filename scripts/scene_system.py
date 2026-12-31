"""Systems Lab scenes: THE BLUEPRINT (architecture flow) + THE DESIGN DOCTRINE (playbook)."""
from __future__ import annotations

import math
from pathlib import Path

import icons
from scene_web import corner_web
from scene_work import fit_size
from svgkit import Doc, THEMES, halftone_def, text_w, wrap_text

BLK = "#0C0B16"
CREAM = "#FFE9C4"

BP_BANDS = [("01", "EDGE"), ("02", "CONTROL"), ("03", "DATA"), ("04", "LEARN")]
# (y, h) of each band lane inside the 1150x620 blueprint card
BP_GEOM = [(94, 80), (184, 108), (302, 132), (444, 80)]
BP_STRIP = (536, 56)
BP_NOTE = "Shed load at the edge — backpressure + budgets beat a melted queue."

DOCTRINE_ACCENTS = {
    "light": ["#0B87A8", "#C08400", "#D6267A", "#E05A0C", "#6C2BD9", "#D3212F"],
    "dark": ["#28E6FF", "#FFE14D", "#FF3D9A", "#FF8A2B", "#9A6BFF", "#FF5066"],
}


# ---------------------------------------------------------------------------
# small colour / geometry helpers
# ---------------------------------------------------------------------------

def _lum(hexcol: str) -> float:
    h = hexcol.lstrip("#")
    r, g, b = (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def _ink_on(hexcol: str) -> str:
    return BLK if _lum(hexcol) > 0.55 else "#FFFFFF"


def _tri(tipx: float, tipy: float, ang: float, size: float) -> str:
    """Arrowhead triangle (polygon points) with its tip at (tipx, tipy), pointing along ang."""
    bx, by = tipx - math.cos(ang) * size, tipy - math.sin(ang) * size
    px, py = -math.sin(ang), math.cos(ang)
    hw = size * 0.54
    return f"{tipx:.1f},{tipy:.1f} {bx + px * hw:.1f},{by + py * hw:.1f} {bx - px * hw:.1f},{by - py * hw:.1f}"


def _bp_pal(t: dict) -> dict:
    if t["mode"] == "dark":
        return {
            "bg": "#081430", "grid": "#28E6FF", "g_minor": 0.13, "g_major": 0.26,
            "box": "#0F2258", "line": "#F5F2FF", "muted": "#A7BCEA",
            "band": ["#28E6FF", "#FFE14D", "#FF3D9A", "#4DFFA6"],
            "note": "#FFE14D", "note_ink": BLK, "lane": 0.10, "pulse": BLK,
        }
    return {
        "bg": "#E9F2FF", "grid": "#1E4FE0", "g_minor": 0.09, "g_major": 0.20,
        "box": "#FFFFFF", "line": "#0C0B16", "muted": "#4B5878",
        "band": ["#0B7FA8", "#B45309", "#C2185B", "#0A7F58"],
        "note": "#FFE14D", "note_ink": BLK, "lane": 0.07, "pulse": "#FFFFFF",
    }


# ---------------------------------------------------------------------------
# glyphs (24x24 grid)
# ---------------------------------------------------------------------------

def _glyph(kind: str, cx: float, cy: float, size: float, col: str, sw: float = 2.1) -> str:
    if kind in ("bolt", "lock", "spark", "agent", "rag"):
        return icons.custom_icon(kind, cx, cy, size, col, stroke_w=sw)
    s = size / 24.0
    st = f'fill="none" stroke="{col}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round"'
    if kind == "user":
        body = f'<circle cx="12" cy="8" r="3.6" {st}/><path d="M4.6 20 C4.6 15.2 8 13.2 12 13.2 S19.4 15.2 19.4 20" {st}/>'
    elif kind == "gate":
        body = f'<path d="M3.6 4.6 H20.4 L14 12.2 V19.4 L10 17.4 V12.2 Z" {st}/>'
    elif kind == "bubble":
        body = (
            f'<path d="M4.4 4.6 H19.6 A2 2 0 0 1 21.6 6.6 V14.6 A2 2 0 0 1 19.6 16.6 H11.2 L6.4 20.8 V16.6 H4.4 A2 2 0 0 1 2.4 14.6 V6.6 A2 2 0 0 1 4.4 4.6 Z" {st}/>'
            f'<path d="M7 9 H17 M7 12.4 H13.5" {st}/>'
        )
    elif kind == "db":
        body = (
            f'<ellipse cx="12" cy="5.4" rx="7.4" ry="2.9" {st}/>'
            f'<path d="M4.6 5.4 V18.6 C4.6 20.2 7.9 21.5 12 21.5 S19.4 20.2 19.4 18.6 V5.4" {st}/>'
            f'<path d="M4.6 12 C4.6 13.6 7.9 14.9 12 14.9 S19.4 13.6 19.4 12" {st}/>'
        )
    elif kind == "trim":
        body = f'<path d="M4 6 H20 M4 11 H15 M4 16 H10" {st}/><path d="M17.6 11 V19.6 M14.6 16.6 L17.6 19.6 L20.6 16.6" {st}/>'
    elif kind == "pulse":
        body = f'<path d="M2 12.4 H7 L9.4 5.6 L13.2 18.8 L15.6 12.4 H22" {st}/>'
    elif kind == "check":
        body = f'<rect x="4" y="4" width="16" height="16" rx="3.2" {st}/><path d="M8 12.2 L11 15.2 L16.2 9" {st}/>'
    elif kind == "shield":
        body = (
            f'<path d="M12 2.8 L20 6 V12 C20 16.8 16.8 20 12 21.6 C7.2 20 4 16.8 4 12 V6 Z" {st}/>'
            f'<path d="M8.4 12 L11 14.6 L15.8 9.4" {st}/>'
        )
    else:
        body = f'<circle cx="12" cy="12" r="8" {st}/>'
    return f'<g transform="translate({cx - size / 2:.2f} {cy - size / 2:.2f}) scale({s:.4f})">{body}</g>'


def _doc_icon(kind: str, cx: float, cy: float, size: float, col: str, sw: float = 2.1) -> str:
    st = f'fill="none" stroke="{col}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round"'
    if kind == "target":
        body = (f'<circle cx="12" cy="12" r="8.8" {st}/><circle cx="12" cy="12" r="4.7" {st}/>'
                f'<circle cx="12" cy="12" r="1.5" fill="{col}"/>')
    elif kind == "math":
        body = f'<path d="M18.4 5.6 H5.6 L12.6 12 L5.6 18.4 H18.4" {st}/>'
    elif kind == "trade":
        body = (
            f'<path d="M12 4.2 V19.8 M8 20.4 H16 M4.4 7.6 H19.6" {st}/>'
            f'<path d="M4.4 7.6 L1.5 13.4 H7.3 Z M19.6 7.6 L16.7 13.4 H22.5 Z" {st}/>'
        )
    elif kind == "fail":
        body = (f'<circle cx="12" cy="12" r="8.4" {st}/>'
                f'<path d="M13.6 4.4 L9.4 11.2 H13.6 L10.2 19.6" {st}/>')
    elif kind == "pulse":
        body = f'<path d="M2 12.6 H7 L9.4 5.8 L13.2 18.8 L15.6 12.6 H22" {st}/>'
    elif kind == "core":
        body = (
            f'<rect x="7.8" y="7.8" width="8.4" height="8.4" rx="1.6" {st}/>'
            f'<path d="M3.8 9 V3.8 H9 M20.2 9 V3.8 H15 M3.8 15 V20.2 H9 M20.2 15 V20.2 H15" {st}/>'
        )
    else:
        body = f'<circle cx="12" cy="12" r="8" {st}/>'
    s = size / 24.0
    return f'<g transform="translate({cx - size / 2:.2f} {cy - size / 2:.2f}) scale({s:.4f})">{body}</g>'


# ---------------------------------------------------------------------------
# blueprint drawing helpers
# ---------------------------------------------------------------------------

def _hwire(out: list[str], x1: float, x2: float, y: float, col: str, pulse: str | None = None, width: float = 2.7) -> None:
    sgn = 1 if x2 > x1 else -1
    end = x2 - sgn * 8.5
    out.append(f'<line x1="{x1:g}" y1="{y:g}" x2="{end:g}" y2="{y:g}" stroke="{col}" stroke-width="{width}" stroke-linecap="round"/>')
    if pulse:
        out.append(f'<line x1="{x1:g}" y1="{y:g}" x2="{end:g}" y2="{y:g}" stroke="{pulse}" stroke-width="2.3" '
                   f'stroke-linecap="round" stroke-dasharray="4 12" class="bpP"/>')
    out.append(f'<polygon points="{_tri(x2, y, 0 if sgn > 0 else math.pi, 10)}" fill="{col}"/>')


def _vwire(out: list[str], x: float, y1: float, y2: float, col: str, pulse: str | None = None, width: float = 2.7) -> None:
    sgn = 1 if y2 > y1 else -1
    end = y2 - sgn * 8.5
    out.append(f'<line x1="{x:g}" y1="{y1:g}" x2="{x:g}" y2="{end:g}" stroke="{col}" stroke-width="{width}" stroke-linecap="round"/>')
    if pulse:
        out.append(f'<line x1="{x:g}" y1="{y1:g}" x2="{x:g}" y2="{end:g}" stroke="{pulse}" stroke-width="2.3" '
                   f'stroke-linecap="round" stroke-dasharray="4 12" class="bpP"/>')
    ang = math.pi / 2 if sgn > 0 else -math.pi / 2
    out.append(f'<polygon points="{_tri(x, y2, ang, 10)}" fill="{col}"/>')


def _plate(out: list[str], d: Doc, cx: float, cy: float, txt: str, col: str, bg: str) -> None:
    w = text_w("jetbrains700", txt, 9.4, 0.7) + 16
    out.append(f'<rect x="{cx - w / 2:.1f}" y="{cy - 8:g}" width="{w:.1f}" height="16" rx="4" fill="{bg}" stroke="{col}" stroke-width="1.5"/>')
    out.append(d.text(cx, cy + 3.4, txt, "jetbrains700", 9.4, fill=col, anchor="middle", ls=0.7))


def _node(d: Doc, out: list[str], P: dict, *, x: float, y: float, w: float, h: float, title: str, band: str,
          icon_kind: str | None = None, sub: str | None = None, filled: bool = False,
          title_size: float = 15.5, sub_size: float = 10.2, pad: float = 12, tile: float = 28) -> None:
    line = P["line"]
    fill = band if filled else P["box"]
    txt = _ink_on(band) if filled else line
    sub_col = txt if filled else P["muted"]
    out.append(f'<rect x="{x + 4:g}" y="{y + 4:g}" width="{w:g}" height="{h:g}" rx="8" '
               f'fill="{"#05040F" if filled else band}" opacity="{0.78 if filled else 0.9}"/>')
    out.append(f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="8" fill="{fill}" stroke="{line}" stroke-width="2.8"/>')
    if icon_kind:
        tx, ty = x + pad, y + (h - tile) / 2
        tile_fill = BLK if filled else band
        ic_col = band if filled else _ink_on(band)
        out.append(f'<rect x="{tx:g}" y="{ty:g}" width="{tile:g}" height="{tile:g}" rx="7" fill="{tile_fill}" stroke="{line}" stroke-width="2"/>')
        out.append(_glyph(icon_kind, tx + tile / 2, ty + tile / 2, tile * 0.62, ic_col))
        tx0 = tx + tile + 10
    else:
        tx0 = x + pad
    avail = x + w - pad - tx0
    tsize = fit_size("delagothic", title, avail, title_size, 10)
    if sub:
        out.append(d.text(tx0, y + h / 2 - 4.5, title, "delagothic", tsize, fill=txt))
        ssize = fit_size("jetbrains500", sub, avail, sub_size, 8.2)
        out.append(d.text(tx0, y + h / 2 + 13.5, sub, "jetbrains500", ssize, fill=sub_col, opacity=0.95))
    else:
        out.append(d.text(tx0, y + h / 2 + tsize * 0.36, title, "delagothic", tsize, fill=txt))


# ---------------------------------------------------------------------------
# THE BLUEPRINT — systems lab architecture (1150 x 620)
# ---------------------------------------------------------------------------

def build_blueprint(t: dict, sd: dict, still: bool = False) -> str:
    W, H = 1150, 620
    d = Doc(t, W, H, still)
    P = _bp_pal(t)
    dark = t["mode"] == "dark"
    ink = t["ink"]
    blk = BLK
    shadow = t["magenta"] if dark else t["blue"]
    bands = P["band"]
    line = P["line"]

    d.define(f'<pattern id="bpGm" width="20" height="20" patternUnits="userSpaceOnUse">'
             f'<path d="M20 0 H0 V20" fill="none" stroke="{P["grid"]}" stroke-width=".8" opacity="{P["g_minor"]}"/></pattern>')
    d.define(f'<pattern id="bpGM" width="100" height="100" patternUnits="userSpaceOnUse">'
             f'<rect width="100" height="100" fill="url(#bpGm)"/>'
             f'<path d="M100 0 H0 V100" fill="none" stroke="{P["grid"]}" stroke-width="1.3" opacity="{P["g_major"]}"/></pattern>')
    d.define('<clipPath id="bpClip"><rect x="8" y="8" width="1128" height="604" rx="12"/></clipPath>')

    out: list[str] = []
    out.append(f'<rect x="18" y="18" width="1124" height="604" rx="14" fill="{shadow}"/>')
    out.append(f'<rect x="8" y="8" width="1128" height="604" rx="12" fill="{P["bg"]}" stroke="{ink}" stroke-width="4.5"/>')
    out.append('<g clip-path="url(#bpClip)">')
    out.append(f'<rect x="8" y="8" width="1128" height="604" fill="url(#bpGM)"/>')
    out.append(corner_web(1146, 18, 176, 6, 4, math.radians(96), math.radians(178), P["grid"], 0.17, 1.4))

    # ---- header ----
    hx, hy = 40, 58
    tab_txt = "SYSTEMS LAB"
    tab_w = text_w("bangers", tab_txt, 22, 1.4) + 30
    out.append(f'<polygon points="{hx + 7},{hy - 30} {hx + tab_w + 7},{hy - 30} {hx + tab_w},{hy + 6} {hx},{hy + 6}" '
               f'fill="{t["red"] if not dark else t["magenta"]}"/>')
    out.append(f'<polygon points="{hx + 4},{hy - 35} {hx + tab_w + 4},{hy - 35} {hx + tab_w - 4},{hy + 1} {hx - 4},{hy + 1}" fill="{blk}"/>')
    out.append(d.text(hx + tab_w / 2, hy - 11, tab_txt, "bangers", 22, fill=t["yellow"], anchor="middle", ls=1.2))

    title = "THE BLUEPRINT"
    tsize = 44
    tx = hx + tab_w + 26
    out.append(d.text(tx + 4, hy + 4, title, "delagothic", tsize, fill=shadow))
    out.append(d.text(tx, hy, title, "delagothic", tsize, fill=line))
    out.append(d.text(1110, 40, "BLUEPRINT · GROUNDED AI SYSTEMS", "jetbrains700", 13, fill=line, anchor="end", ls=1.0))
    meta2 = "HOW A GROUNDED AI SYSTEM STAYS UP"
    m2w = text_w("jetbrains500", meta2, 11.5, 0.7)
    out.append(d.text(1110, 58, meta2, "jetbrains500", 11.5, fill=P["muted"], anchor="end", ls=0.7))
    blink = ' class="bpBlink"' if not still else ""
    out.append(f'<circle cx="{1110 - m2w - 12:.1f}" cy="54" r="4" fill="{bands[3]}" stroke="{line}" stroke-width="1.5"{blink}/>')
    out.append(f'<line x1="40" y1="78" x2="1110" y2="78" stroke="{line}" stroke-width="3"/>')
    out.append(f'<line x1="40" y1="83" x2="800" y2="83" stroke="{line}" stroke-width="1.2" opacity=".55"/>')

    # ---- band lanes + label chips ----
    for i, ((y, h), (num, name)) in enumerate(zip(BP_GEOM, BP_BANDS)):
        col = bands[i]
        out.append(f'<rect x="124" y="{y}" width="1004" height="{h}" rx="10" fill="{col}" fill-opacity="{P["lane"]}" '
                   f'stroke="{col}" stroke-opacity=".42" stroke-width="1.5" stroke-dasharray="7 6"/>')
        out.append(f'<rect x="28" y="{y + 4}" width="92" height="{h}" rx="8" fill="{blk}" opacity=".28"/>')
        out.append(f'<rect x="24" y="{y}" width="92" height="{h}" rx="8" fill="{col}" stroke="{line}" stroke-width="2.8"/>')
        ink_on = _ink_on(col)
        cy = y + h / 2
        out.append(d.text(70, cy + 1, num, "bangers", 27, fill=ink_on, anchor="middle", ls=1.0))
        out.append(d.text(70, cy + 20, name, "jetbrains700", 12.5, fill=ink_on, anchor="middle", ls=1.4))

    pulse = P["pulse"]

    # ---- band 1: EDGE ----
    c = bands[0]
    _node(d, out, P, x=134, y=108, w=150, h=52, title="CLIENT", band=c, icon_kind="user", sub="web · mobile")
    _hwire(out, 284, 320, 134, c, pulse)
    _node(d, out, P, x=320, y=108, w=334, h=52, title="API GATEWAY", band=c, icon_kind="gate",
          sub="auth · rate limit · routing · streaming")
    out.append(f'<line x1="656" y1="134" x2="686" y2="134" stroke="{c}" stroke-width="2.4" stroke-dasharray="2 5" stroke-linecap="round"/>')
    # design-note callout
    out.append(f'<rect x="694" y="108" width="428" height="60" rx="8" fill="{blk}" opacity=".9"/>')
    out.append(f'<rect x="690" y="104" width="428" height="60" rx="8" fill="{P["note"]}" stroke="{blk}" stroke-width="2.8"/>')
    out.append(f'<rect x="702" y="119" width="30" height="30" rx="7" fill="{blk}"/>')
    out.append(_glyph("bolt", 717, 134, 19, P["note"]))
    out.append(d.text(742, 121, "DESIGN NOTE", "jetbrains700", 9.6, fill=P["note_ink"], ls=1.3))
    for li, ln in enumerate(wrap_text("spacegrotesk700", BP_NOTE, 13.8, 362)[:2]):
        out.append(d.text(742, 139 + li * 17.2, ln, "spacegrotesk700", 13.8, fill=P["note_ink"]))

    # ---- band 2: CONTROL ----
    c = bands[1]
    ox, oy, ow, oh = 134, 198, 254, 80
    out.append(f'<rect x="{ox + 4}" y="{oy + 4}" width="{ow}" height="{oh}" rx="8" fill="{c}" opacity=".9"/>')
    out.append(f'<rect x="{ox}" y="{oy}" width="{ow}" height="{oh}" rx="8" fill="{P["box"]}" stroke="{line}" stroke-width="2.8"/>')
    spin = ('<animateTransform attributeName="transform" type="rotate" from="0 0 0" to="360 0 0" dur="7s" repeatCount="indefinite"/>'
            if not still else "")
    out.append(
        f'<g transform="translate(162 222)">{spin}'
        f'<path d="M-8.46 -3.08 A9 9 0 0 1 8.46 -3.08" fill="none" stroke="{c}" stroke-width="2.7" stroke-linecap="round"/>'
        f'<polygon points="{_tri(9.8, 0.6, math.radians(70), 6.4)}" fill="{c}"/>'
        f'<path d="M8.46 3.08 A9 9 0 0 1 -8.46 3.08" fill="none" stroke="{c}" stroke-width="2.7" stroke-linecap="round"/>'
        f'<polygon points="{_tri(-9.8, -0.6, math.radians(250), 6.4)}" fill="{c}"/></g>'
    )
    out.append(d.text(180, 228, "ORCHESTRATOR", "delagothic", fit_size("delagothic", "ORCHESTRATOR", 190, 17.5, 12), fill=line))
    pills = ["PLAN", "ACT", "OBSERVE"]
    psize = 10.0
    pw = [text_w("jetbrains700", p, psize, 0.5) + 18 for p in pills]
    gap = 16
    px = ox + (ow - (sum(pw) + gap * 2)) / 2
    for i, (p, w_) in enumerate(zip(pills, pw)):
        out.append(f'<rect x="{px:.1f}" y="248" width="{w_:.1f}" height="22" rx="11" fill="{c}" fill-opacity=".16" stroke="{c}" stroke-width="1.8"/>')
        out.append(d.text(px + w_ / 2, 262.8, p, "jetbrains700", psize, fill=line, anchor="middle", ls=0.5))
        if i < 2:
            ax = px + w_ + gap / 2
            out.append(f'<polygon points="{ax + 3.5:.1f},259 {ax - 2.5:.1f},254.6 {ax - 2.5:.1f},263.4" fill="{c}"/>')
        px += w_ + gap

    _hwire(out, 388, 422, 238, c, pulse)
    _node(d, out, P, x=422, y=202, w=196, h=72, title="LLM GATEWAY", band=c, icon_kind="spark", sub="routing · fallbacks")
    _hwire(out, 618, 652, 238, c, pulse)
    _node(d, out, P, x=652, y=202, w=212, h=72, title="GUARDRAILS", band=c, icon_kind="lock", sub="PII · policy · citations")
    _hwire(out, 864, 898, 238, c, pulse)
    _node(d, out, P, x=898, y=202, w=220, h=72, title="ANSWER", band=c, icon_kind="bubble", sub="cited · streamed", filled=True)

    # ---- band 3: DATA ----
    c = bands[2]
    _node(d, out, P, x=134, y=352, w=225, h=64, title="TOOLS & ACTIONS", band=c, icon_kind="agent", sub="search · write · run")
    _node(d, out, P, x=387, y=352, w=225, h=64, title="HYBRID INDEX", band=c, icon_kind="db", sub="BM25 + vectors · metadata")
    _hwire(out, 612, 640, 384, c, pulse)
    _node(d, out, P, x=640, y=352, w=225, h=64, title="HYBRID RETRIEVAL", band=c, icon_kind="rag", sub="top-k fused from both")
    _hwire(out, 865, 893, 384, c, pulse)
    _node(d, out, P, x=893, y=352, w=225, h=64, title="RERANKER", band=c, icon_kind="trim", sub="cross-encoder rerank")

    # ---- cross-band wires: tools pair, retrieve, context (with a jumper hop over retrieve's drop) ----
    c2, c3 = bands[1], bands[2]
    _vwire(out, 158, 278, 352, c2, pulse)
    _vwire(out, 188, 352, 278, c3, pulse)

    # retrieve: ORCH drops to the retrieval node (drawn first, so the context jumper can bridge over it)
    d_c1 = "M360 278 V316 H752.5 V343.5"
    out.append(f'<path d="{d_c1}" fill="none" stroke="{c3}" stroke-width="2.7" stroke-linecap="round" stroke-linejoin="round"/>')
    out.append(f'<path d="{d_c1}" fill="none" stroke="{pulse}" stroke-width="2.3" stroke-linecap="round" stroke-dasharray="4 12" class="bpP"/>')
    out.append(f'<polygon points="{_tri(752.5, 352, math.pi / 2, 10)}" fill="{c3}"/>')

    # context: RERANKER returns to ORCH, hopping over the retrieve drop with a little jumper arc
    d_c4 = "M1005.5 352 V338 H761.5 A9 9 0 0 0 743.5 338 H250 V287"
    d_hop = "M774 338 H761.5 A9 9 0 0 0 743.5 338 H731"
    out.append(f'<path d="{d_hop}" fill="none" stroke="{P["bg"]}" stroke-width="10" stroke-linecap="butt"/>')
    out.append(f'<path d="{d_c4}" fill="none" stroke="{c3}" stroke-width="2.7" stroke-linecap="round" stroke-linejoin="round"/>')
    out.append(f'<path d="{d_c4}" fill="none" stroke="{pulse}" stroke-width="2.3" stroke-linecap="round" stroke-dasharray="4 12" class="bpP"/>')
    out.append(f'<polygon points="{_tri(250, 278, -math.pi / 2, 10)}" fill="{c3}"/>')

    _plate(out, d, 512, 316, "RETRIEVE", c3, P["bg"])
    _plate(out, d, 864, 338, "CONTEXT", c3, P["bg"])

    # ---- band 4: LEARN ----
    c = bands[3]
    _node(d, out, P, x=134, y=458, w=308, h=52, title="OBSERVABILITY", band=c, icon_kind="pulse",
          sub="traces · metrics · cost per query")
    _hwire(out, 442, 472, 484, c, pulse)
    _node(d, out, P, x=472, y=458, w=308, h=52, title="EVAL HARNESS", band=c, icon_kind="check",
          sub="golden set · faithfulness · regressions")
    _hwire(out, 780, 810, 484, c, pulse)
    _node(d, out, P, x=810, y=458, w=308, h=52, title="SHIP GATE", band=c, icon_kind="shield",
          sub="no green evals, no deploy", filled=True)

    # ---- bottom notes strip ----
    sy, sh = BP_STRIP
    out.append(f'<rect x="124" y="{sy}" width="1004" height="{sh}" rx="8" fill="{blk}"/>')
    out.append(f'<rect x="124" y="{sy}" width="1004" height="{sh}" rx="8" fill="none" stroke="{line}" stroke-width="2.4"/>')
    out.append(f'<polygon points="146,{sy + 9} 230,{sy + 9} 222,{sy + sh - 9} 138,{sy + sh - 9}" fill="{t["yellow"]}"/>')
    out.append(d.text(184, sy + sh / 2 + 7.4, "NOTES", "bangers", 21, fill=blk, anchor="middle", ls=1.4))
    notes = sd.get("notes", "")
    nsize = fit_size("spacegrotesk500", notes, 864, 15.2, 10.5)
    out.append(d.text(242, sy + sh / 2 + 5.4, notes, "spacegrotesk500", nsize, fill=CREAM))

    out.append("</g>")
    d.add("".join(out))

    if not still:
        d.style(
            ".bpP{animation:bpP 1.3s linear infinite}"
            "@keyframes bpP{to{stroke-dashoffset:-32}}"
            ".bpBlink{animation:bpBlink 1.5s steps(1,end) infinite}"
            "@keyframes bpBlink{0%,60%{opacity:1}61%,100%{opacity:.2}}"
        )

    flow = sd.get("flow", [])
    band_txt = "; ".join(f"{num} {name}: {flow[i]['text']}" for i, (num, name) in enumerate(BP_BANDS) if i < len(flow))
    desc = (
        "Systems-lab blueprint of a grounded AI system on grid paper. Four bands — "
        + band_txt
        + f" Design note: {BP_NOTE} Wires labelled retrieve and context connect the orchestrator to the retrieval stack. "
        + f"Notes strip: {notes}"
    )
    return d.finish("The Blueprint — systems lab architecture", desc)


# ---------------------------------------------------------------------------
# THE DESIGN DOCTRINE — six rules (1150 x 376)
# ---------------------------------------------------------------------------

def build_doctrine(t: dict, sd: dict, still: bool = False) -> str:
    W, H = 1150, 376
    d = Doc(t, W, H, still)
    dark = t["mode"] == "dark"
    ink = t["ink"]
    paper = t["paper"]
    blk = BLK
    items = sd.get("doctrine", [])[:6]
    accents = DOCTRINE_ACCENTS["dark" if dark else "light"]
    tile_bg = "#181430" if dark else "#FFFFFF"
    shadow = t["magenta"] if dark else t["blue"]

    d.define(halftone_def("htA", ink, 10, 2.2, 32, opacity=0.10))
    d.define(halftone_def("htB", t["yellow"], 9, 2.0, 32, opacity=0.45))
    d.define('<clipPath id="dClip"><rect x="8" y="8" width="1128" height="350" rx="12"/></clipPath>')

    out: list[str] = []
    out.append(f'<rect x="18" y="18" width="1124" height="350" rx="14" fill="{shadow}"/>')
    out.append(f'<rect x="8" y="8" width="1128" height="350" rx="12" fill="{paper}" stroke="{ink}" stroke-width="4.5"/>')
    out.append('<g clip-path="url(#dClip)">')
    out.append(corner_web(1146, 18, 230, 7, 5, math.radians(96), math.radians(178), ink, 0.10, 1.8))
    out.append(corner_web(20, 366, 190, 6, 4, math.radians(-84), math.radians(-6), ink, 0.08, 1.6))
    out.append(f'<rect x="8" y="8" width="1128" height="350" fill="url(#htA)" opacity=".5"/>')

    # header
    hx, hy = 40, 58
    tab_txt = "PLAYBOOK"
    tab_w = text_w("bangers", tab_txt, 22, 1.4) + 30
    out.append(f'<polygon points="{hx + 7},{hy - 30} {hx + tab_w + 7},{hy - 30} {hx + tab_w},{hy + 6} {hx},{hy + 6}" '
               f'fill="{t["red"] if not dark else t["magenta"]}"/>')
    out.append(f'<polygon points="{hx + 4},{hy - 35} {hx + tab_w + 4},{hy - 35} {hx + tab_w - 4},{hy + 1} {hx - 4},{hy + 1}" fill="{blk}"/>')
    out.append(d.text(hx + tab_w / 2, hy - 11, tab_txt, "bangers", 22, fill=t["yellow"], anchor="middle", ls=1.2))

    title = "THE DESIGN DOCTRINE"
    tx = hx + tab_w + 26
    tsize = fit_size("delagothic", title, 655, 42, 30)
    out.append(d.text(tx + 4, hy + 4, title, "delagothic", tsize, fill=shadow))
    out.append(d.text(tx, hy, title, "delagothic", tsize, fill=ink))
    out.append(d.text(1110, 40, "SIX RULES · ONE PLAYBOOK", "jetbrains700", 13, fill=ink, anchor="end", ls=1.0))
    out.append(d.text(1110, 58, "HOW I DRAW THE BOXES AND THE LINES", "jetbrains500", 11.5, fill=t["muted"], anchor="end", ls=0.7))
    out.append(f'<line x1="40" y1="74" x2="1110" y2="74" stroke="{ink}" stroke-width="3"/>')
    out.append(f'<line x1="40" y1="79" x2="800" y2="79" stroke="{ink}" stroke-width="1.2" opacity=".55"/>')

    # cards 3 x 2
    cw, ch = 344, 110
    gx, gy = 20, 14
    x0, y0 = 39, 88
    tilts = [-1.0, 0.7, -0.6, 0.8, -0.8, 0.6]
    for i, it in enumerate(items):
        r, c = divmod(i, 3)
        x = x0 + c * (cw + gx)
        y = y0 + r * (ch + gy)
        acc = accents[i % len(accents)]
        ink_on = _ink_on(acc)
        tilt = tilts[i % 6]
        out.append(f'<g transform="rotate({tilt} {x + cw / 2:.1f} {y + ch / 2:.1f})">')
        if not still:
            out.append(f'<g class="dIn" style="animation-delay:{0.06 + i * 0.07:.2f}s">')
        out.append(f'<rect x="{x + 5}" y="{y + 5}" width="{cw}" height="{ch}" rx="12" fill="{ink}" opacity=".9"/>')
        out.append(f'<rect x="{x}" y="{y}" width="{cw}" height="{ch}" rx="12" fill="{tile_bg}" stroke="{ink}" stroke-width="3.4"/>')
        out.append(f'<path d="M{x + cw - 58} {y + 3.4} H{x + cw - 14} A10 10 0 0 1 {x + cw - 3.4} {y + 14} V{y + 58} Z" '
                   f'fill="url(#htB)" opacity=".8"/>')
        # number chip
        out.append(f'<rect x="{x + 17}" y="{y + 15}" width="34" height="34" rx="8" fill="{blk}" opacity=".85"/>')
        out.append(f'<rect x="{x + 14}" y="{y + 12}" width="34" height="34" rx="8" fill="{acc}" stroke="{blk}" stroke-width="2.4"/>')
        out.append(d.text(x + 31, y + 36.4, f"{i + 1:02d}", "bangers", 20, fill=ink_on, anchor="middle", ls=0.8))
        # accent icon top-right
        out.append(_doc_icon(it.get("icon", "core"), x + cw - 30, y + 30, 26, acc))
        # title
        title_it = it["title"]
        tsz = fit_size("delagothic", title_it, cw - 58 - 62, 18.5, 11)
        out.append(d.text(x + 58, y + 37, title_it, "delagothic", tsz, fill=ink))
        # body
        body = it["text"]
        bsize = 13.6
        lines = wrap_text("spacegrotesk500", body, bsize, cw - 32)
        while len(lines) > 3 and bsize > 11:
            bsize -= 0.4
            lines = wrap_text("spacegrotesk500", body, bsize, cw - 32)
        for li, ln in enumerate(lines[:3]):
            out.append(d.text(x + 16, y + 64 + li * 18.2, ln, "spacegrotesk500", bsize, fill=ink, opacity=0.9))
        out.append("</g></g>" if not still else "</g>")

    # caption
    cap = "EVERY BOX IS A PROMISE · EVERY ARROW IS A CONTRACT · EVERY TRADE-OFF IS A DECISION"
    ccap = 11.8
    capw = text_w("jetbrains700", cap, ccap, 1.1)
    cy_cap = 346
    out.append(d.text(575, cy_cap, cap, "jetbrains700", ccap, fill=ink, anchor="middle", ls=1.1, opacity=.88))
    lx1 = 575 - capw / 2 - 18
    rx1 = 575 + capw / 2 + 18
    out.append(f'<line x1="{lx1 - 84:.1f}" y1="{cy_cap - 4}" x2="{lx1:.1f}" y2="{cy_cap - 4}" stroke="{ink}" stroke-width="2" opacity=".45"/>')
    out.append(f'<line x1="{rx1:.1f}" y1="{cy_cap - 4}" x2="{rx1 + 84:.1f}" y2="{cy_cap - 4}" stroke="{ink}" stroke-width="2" opacity=".45"/>')

    out.append("</g>")
    d.add("".join(out))

    if not still:
        d.style(
            ".dIn{animation:dIn .5s cubic-bezier(.2,.9,.3,1) both}"
            "@keyframes dIn{from{opacity:0;transform:translateY(10px)}to{opacity:1;transform:translateY(0)}}"
        )

    desc = ("Comic playbook card, THE DESIGN DOCTRINE, with six rules: "
            + "; ".join(f"{i + 1}. {it['title']} — {it['text']}" for i, it in enumerate(items)) + ".")
    return d.finish("The Design Doctrine — six system design rules", desc)


if __name__ == "__main__":
    from build_meta import load_profile

    outdir = Path(__file__).resolve().parent.parent / "preview"
    prof = load_profile()
    sd = prof["system_design"]
    for mode in ("light", "dark"):
        t = THEMES[mode]
        (outdir / f"_sys_bp_{mode}.svg").write_text(build_blueprint(t, sd, still=True), encoding="utf-8")
        (outdir / f"_sys_bp_a_{mode}.svg").write_text(build_blueprint(t, sd, still=False), encoding="utf-8")
        (outdir / f"_sys_doc_{mode}.svg").write_text(build_doctrine(t, sd, still=True), encoding="utf-8")
        (outdir / f"_sys_doc_a_{mode}.svg").write_text(build_doctrine(t, sd, still=False), encoding="utf-8")
    html = (
        '<!doctype html><html><body style="margin:0;background:#222;padding:10px">'
        '<img src="_sys_bp_light.svg" style="width:1150px;display:block;margin-bottom:10px">'
        '<img src="_sys_bp_dark.svg" style="width:1150px;display:block;margin-bottom:10px">'
        '<img src="_sys_doc_light.svg" style="width:1150px;display:block;margin-bottom:10px">'
        '<img src="_sys_doc_dark.svg" style="width:1150px;display:block;margin-bottom:10px">'
        '</body></html>'
    )
    (outdir / "_sys.html").write_text(html, encoding="utf-8")
    print("system preview written")
