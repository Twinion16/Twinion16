"""V2 Systems Lab scenes, drawn natively at 864 px.

- build_blueprint : THE BLUEPRINT — four-band architecture map (864 x 560)
- build_doctrine  : THE DESIGN DOCTRINE — six rules on a 3x2 playbook card (864 x 360)

Reuses glyphs / palette helpers from the v1 scene_system module; layout and
typography are rebuilt for 1:1 display in the GitHub README column.
"""
from __future__ import annotations

import math
from pathlib import Path

from scene_system import (
    BLK, CREAM, BP_NOTE, DOCTRINE_ACCENTS, _bp_pal, _doc_icon, _glyph, _hwire, _ink_on, _tri, _vwire,
)
from scene_web import corner_web
from scene_work import fit_size
from svgkit import Doc, THEMES, halftone_def, text_w, wrap_text, esc


# ---------------------------------------------------------------------------
# small helpers
# ---------------------------------------------------------------------------

def _plate2(out: list[str], d: Doc, cx: float, cy: float, txt: str, col: str, bg: str) -> None:
    w = text_w("jetbrains700", txt, 9.6, 0.7) + 16
    out.append(f'<rect x="{cx - w / 2:.1f}" y="{cy - 9:g}" width="{w:.1f}" height="18" rx="5" fill="{bg}" stroke="{col}" stroke-width="1.6"/>')
    out.append(d.text(cx, cy + 3.5, txt, "jetbrains700", 9.6, fill=col, anchor="middle", ls=0.7))


def _node2(d: Doc, out: list[str], P: dict, *, x: float, y: float, w: float, h: float, title: str, band: str,
           icon_kind: str | None = None, sub: str | None = None, filled: bool = False,
           title_size: float = 19.5, sub_size: float = 10.2, pad: float = 9, tile: float = 24, gap: float = 7) -> None:
    line = P["line"]
    fill = band if filled else P["box"]
    txt = _ink_on(band) if filled else line
    sub_col = txt if filled else P["muted"]
    out.append(f'<rect x="{x + 3.5:g}" y="{y + 3.5:g}" width="{w:g}" height="{h:g}" rx="8" '
               f'fill="{"#05040F" if filled else band}" opacity="{0.78 if filled else 0.9}"/>')
    out.append(f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="8" fill="{fill}" stroke="{line}" stroke-width="2.6"/>')
    if icon_kind:
        tx, ty = x + pad, y + (h - tile) / 2
        tile_fill = BLK if filled else band
        ic_col = band if filled else _ink_on(band)
        out.append(f'<rect x="{tx:g}" y="{ty:g}" width="{tile:g}" height="{tile:g}" rx="6" fill="{tile_fill}" stroke="{line}" stroke-width="1.8"/>')
        out.append(_glyph(icon_kind, tx + tile / 2, ty + tile / 2, tile * 0.62, ic_col, sw=2.2))
        tx0 = tx + tile + gap
    else:
        tx0 = x + pad
    avail = x + w - pad - tx0
    tsize = fit_size("anton", title, avail - len(title) * 0.4, title_size, 11)
    if sub:
        out.append(d.text(tx0, y + h / 2 - 2.6, title, "anton", tsize, fill=txt, ls=0.4))
        ssize = fit_size("jetbrains500", sub, avail, sub_size, 8.2)
        out.append(d.text(tx0, y + h / 2 + 13.4, sub, "jetbrains500", ssize, fill=sub_col, opacity=0.95))
    else:
        out.append(d.text(tx0, y + h / 2 + tsize * 0.36, title, "anton", tsize, fill=txt, ls=0.4))


# ---------------------------------------------------------------------------
# THE BLUEPRINT — grounded AI systems, four bands (864 x 560)
# ---------------------------------------------------------------------------

def build_blueprint(t: dict, sd: dict, still: bool = False) -> str:
    W, H = 864, 560
    d = Doc(t, W, H, still)
    P = _bp_pal(t)
    dark = t["mode"] == "dark"
    ink = t["ink"]
    shadow = t["magenta"] if dark else t["blue"]
    bands = P["band"]
    line = P["line"]
    pulse = P["pulse"]

    d.define(f'<pattern id="bpGm" width="18" height="18" patternUnits="userSpaceOnUse">'
             f'<path d="M18 0 H0 V18" fill="none" stroke="{P["grid"]}" stroke-width=".8" opacity="{P["g_minor"]}"/></pattern>')
    d.define(f'<pattern id="bpGM" width="90" height="90" patternUnits="userSpaceOnUse">'
             f'<rect width="90" height="90" fill="url(#bpGm)"/>'
             f'<path d="M90 0 H0 V90" fill="none" stroke="{P["grid"]}" stroke-width="1.3" opacity="{P["g_major"]}"/></pattern>')
    d.define('<clipPath id="bpClip"><rect x="3" y="3" width="852" height="544" rx="14"/></clipPath>')

    out: list[str] = []
    # card + offset shadow
    out.append(f'<rect x="8" y="8" width="852" height="544" rx="16" fill="{shadow}"/>')
    out.append(f'<rect x="3" y="3" width="852" height="544" rx="14" fill="{P["bg"]}" stroke="{ink}" stroke-width="4.5"/>')
    out.append('<g clip-path="url(#bpClip)">')
    out.append(f'<rect x="3" y="3" width="852" height="544" fill="url(#bpGM)"/>')
    out.append(corner_web(856, 4, 150, 6, 4, math.radians(98), math.radians(178), P["grid"], 0.18, 1.3))

    # ---------------- header ----------------
    hx, hy = 26, 14
    tab_txt = "SYSTEMS LAB"
    tab_w = text_w("bangers", tab_txt, 18.5, 1.3) + 24
    out.append(f'<polygon points="{hx + 5},{hy} {hx + tab_w + 5:.1f},{hy} {hx + tab_w:.1f},{hy + 28} {hx},{hy + 28}" '
               f'fill="{t["red"] if not dark else t["magenta"]}"/>')
    out.append(f'<polygon points="{hx + 3},{hy - 3} {hx + tab_w + 3:.1f},{hy - 3} {hx + tab_w - 2:.1f},{hy + 25} {hx - 2},{hy + 25}" fill="{BLK}"/>')
    out.append(d.text(hx + 11, hy + 15.8, tab_txt, "bangers", 18.5, fill=t["yellow"], ls=1.3))

    title = "THE BLUEPRINT"
    tx = hx + tab_w + 22
    tsize = 40
    out.append(d.text(tx + 4, hy + 36 + 4, title, "anton", tsize, fill=shadow, ls=0.8))
    out.append(d.text(tx, hy + 36, title, "anton", tsize, fill=line, ls=0.8))

    out.append(d.text(842, 31, "GROUNDED AI SYSTEMS · FIELD MANUAL", "jetbrains700", 10.8, fill=line, anchor="end", ls=0.9))
    meta2 = "HOW A GROUNDED AI SYSTEM STAYS UP"
    m2w = text_w("jetbrains500", meta2, 9.8, 0.6)
    out.append(d.text(842, 46.5, meta2, "jetbrains500", 9.8, fill=P["muted"], anchor="end", ls=0.6))
    blink = ' class="bpBlink"' if not still else ""
    out.append(f'<circle cx="{842 - m2w - 10:.1f}" cy="43" r="3.6" fill="{bands[3]}" stroke="{line}" stroke-width="1.4"{blink}/>')
    out.append(f'<line x1="26" y1="64" x2="842" y2="64" stroke="{line}" stroke-width="3"/>')
    out.append(f'<line x1="26" y1="69" x2="600" y2="69" stroke="{line}" stroke-width="1.2" opacity=".55"/>')

    # ---------------- lanes + label chips ----------------
    LX, LW = 92, 750          # lane x / width
    CX, CW = 24, 60           # chip x / width
    lanes = [
        # (y, h, num, name)
        (82, 64, "01", "EDGE"),
        (154, 92, "02", "CONTROL"),
        (254, 132, "03", "DATA"),
        (394, 70, "04", "LEARN"),
    ]
    for i, (y, h, num, name) in enumerate(lanes):
        col = bands[i]
        out.append(f'<rect x="{LX}" y="{y}" width="{LW}" height="{h}" rx="10" fill="{col}" fill-opacity="{P["lane"]}" '
                   f'stroke="{col}" stroke-opacity=".45" stroke-width="1.5" stroke-dasharray="7 6"/>')
        out.append(f'<rect x="{CX + 4}" y="{y + 4}" width="{CW}" height="{h}" rx="8" fill="{BLK}" opacity=".28"/>')
        out.append(f'<rect x="{CX}" y="{y}" width="{CW}" height="{h}" rx="8" fill="{col}" stroke="{line}" stroke-width="2.6"/>')
        ink_on = _ink_on(col)
        cy = y + h / 2
        out.append(d.text(CX + CW / 2, cy + 1, num, "bangers", 24, fill=ink_on, anchor="middle", ls=0.8))
        out.append(d.text(CX + CW / 2, cy + 18.5, name, "jetbrains700", 9.8, fill=ink_on, anchor="middle", ls=1.2))

    # ---------------- band 1: EDGE ----------------
    c = bands[0]
    by, bh = 82, 64
    ny1, nh1 = 89, 50
    _node2(d, out, P, x=100, y=ny1, w=126, h=nh1, title="CLIENT", band=c, icon_kind="user", sub="web · mobile")
    _hwire(out, 226, 248, 114, c, pulse, width=2.6)
    _node2(d, out, P, x=248, y=ny1, w=246, h=nh1, title="API GATEWAY", band=c, icon_kind="gate",
           sub="auth · rate limit · routing")
    out.append(f'<line x1="494" y1="114" x2="512" y2="114" stroke="{c}" stroke-width="2.4" stroke-dasharray="2 5" stroke-linecap="round"/>')
    # design-note callout
    out.append(f'<rect x="518" y="{ny1 + 4}" width="320" height="{nh1}" rx="8" fill="{BLK}" opacity=".9"/>')
    out.append(f'<rect x="514" y="{ny1}" width="320" height="{nh1}" rx="8" fill="{P["note"]}" stroke="{BLK}" stroke-width="2.6"/>')
    out.append(f'<rect x="523" y="{ny1 + 11}" width="28" height="28" rx="7" fill="{BLK}"/>')
    out.append(_glyph("bolt", 537, ny1 + 25, 18, P["note"], sw=2.0))
    out.append(d.text(560, ny1 + 17.5, "DESIGN NOTE", "jetbrains700", 9.2, fill=P["note_ink"], ls=1.2))
    for li, ln in enumerate(wrap_text("spacegrotesk700", BP_NOTE, 12.8, 262)[:2]):
        out.append(d.text(560, ny1 + 32 + li * 15.4, ln, "spacegrotesk700", 12.8, fill=P["note_ink"]))

    # ---------------- band 2: CONTROL ----------------
    c = bands[1]
    cy2 = 200                 # node centre line
    oh, ow = 72, 194
    ox, oy = 100, cy2 - oh / 2
    # orchestrator box
    out.append(f'<rect x="{ox + 3.5}" y="{oy + 3.5}" width="{ow}" height="{oh}" rx="8" fill="{c}" opacity=".9"/>')
    out.append(f'<rect x="{ox}" y="{oy}" width="{ow}" height="{oh}" rx="8" fill="{P["box"]}" stroke="{line}" stroke-width="2.6"/>')
    spin = ('<animateTransform attributeName="transform" type="rotate" additive="sum" from="0 0 0" to="360 0 0" dur="7s" repeatCount="indefinite"/>'
            if not still else "")
    out.append(
        f'<g transform="translate({ox + 25} {oy + 25})">{spin}'
        f'<path d="M-8.46 -3.08 A9 9 0 0 1 8.46 -3.08" fill="none" stroke="{c}" stroke-width="2.7" stroke-linecap="round"/>'
        f'<polygon points="{_tri(9.8, 0.6, math.radians(70), 6.4)}" fill="{c}"/>'
        f'<path d="M8.46 3.08 A9 9 0 0 1 -8.46 3.08" fill="none" stroke="{c}" stroke-width="2.7" stroke-linecap="round"/>'
        f'<polygon points="{_tri(-9.8, -0.6, math.radians(250), 6.4)}" fill="{c}"/></g>'
    )
    out.append(d.text(ox + 43, oy + 31, "ORCHESTRATOR", "anton", fit_size("anton", "ORCHESTRATOR", ow - 52, 20.5, 13), fill=line, ls=0.4))
    pills = ["PLAN", "ACT", "OBSERVE"]
    psize = 9.6
    pw = [text_w("jetbrains700", p, psize, 0.5) + 15 for p in pills]
    gap = 13
    px = ox + (ow - (sum(pw) + gap * 2)) / 2
    for i, (p, w_) in enumerate(zip(pills, pw)):
        out.append(f'<rect x="{px:.1f}" y="{oy + 42}" width="{w_:.1f}" height="21" rx="10.5" fill="{c}" fill-opacity=".18" stroke="{c}" stroke-width="1.8"/>')
        out.append(d.text(px + w_ / 2, oy + 56.2, p, "jetbrains700", psize, fill=line, anchor="middle", ls=0.5))
        if i < 2:
            ax = px + w_ + gap / 2
            out.append(f'<polygon points="{ax + 3.4:.1f},{oy + 52.5} {ax - 2.4:.1f},{oy + 48.3} {ax - 2.4:.1f},{oy + 56.7}" fill="{c}"/>')
        px += w_ + gap

    # control chain
    nh2 = 58
    ny2 = cy2 - nh2 / 2
    _hwire(out, 294, 316, cy2, c, pulse, width=2.6)
    _node2(d, out, P, x=316, y=ny2, w=164, h=nh2, title="LLM GATEWAY", band=c, icon_kind="spark",
           sub="routing · fallbacks")
    _hwire(out, 480, 502, cy2, c, pulse, width=2.6)
    _node2(d, out, P, x=502, y=ny2, w=174, h=nh2, title="GUARDRAILS", band=c, icon_kind="lock",
           sub="PII · policy · citations")
    _hwire(out, 676, 698, cy2, c, pulse, width=2.6)
    _node2(d, out, P, x=698, y=ny2, w=136, h=nh2, title="ANSWER", band=c, icon_kind="bubble",
           sub="cited · streamed", filled=True)

    # ---------------- band 3: DATA ----------------
    c = bands[2]
    ny3, nh3 = 320, 58
    n3 = [
        (100, 158, "TOOLS & ACTIONS", "agent", "search · write · run"),
        (278.7, 158, "HYBRID INDEX", "db", "BM25 + vectors"),
        (457.3, 196, "HYBRID RETRIEVAL", "rag", "top-k fused from both"),
        (674, 160, "RERANKER", "trim", "cross-encoder rerank"),
    ]
    for i, (x, w, title, ic, sub) in enumerate(n3):
        _node2(d, out, P, x=round(x, 1), y=ny3, w=w, h=nh3, title=title, band=c, icon_kind=ic, sub=sub, title_size=18.8)
        if i:
            px_end = n3[i - 1][0] + n3[i - 1][1]
            _hwire(out, round(px_end, 1), round(x, 1), ny3 + nh3 / 2, c, pulse, width=2.6)

    # ---------------- cross-band wires ----------------
    c2, c3 = bands[1], bands[2]
    orch_bot = oy + oh
    # tools pair (orchestrator <-> tools & actions)
    _vwire(out, 130, orch_bot, ny3, c2, pulse, width=2.6)
    _vwire(out, 155, ny3, orch_bot + 7, c3, pulse, width=2.6)

    # retrieve: ORCH bottom -> HYBRID RETRIEVAL top
    ret_cx = round(457.3 + 196 / 2, 1)          # 555.3
    y_ret, y_ctx = 286, 304
    d_ret = f"M252 {orch_bot} V{y_ret} H{ret_cx} V{ny3 - 8.5}"
    out.append(f'<path d="{d_ret}" fill="none" stroke="{c3}" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/>')
    out.append(f'<path d="{d_ret}" fill="none" stroke="{pulse}" stroke-width="2.2" stroke-linecap="round" stroke-dasharray="4 12" class="bpP"/>')
    out.append(f'<polygon points="{_tri(ret_cx, ny3, math.pi / 2, 10)}" fill="{c3}"/>')

    # context: RERANKER top -> ORCH bottom (hops over the retrieve drop)
    rr_cx = round(674 + 160 / 2, 1)             # 754
    arrival_x = 172
    d_ctx = f"M{rr_cx} {ny3} V{y_ctx} H{ret_cx + 8} A8 8 0 0 0 {ret_cx - 8} {y_ctx} H{arrival_x} V{orch_bot + 7}"
    d_hop = f"M{ret_cx + 19} {y_ctx} H{ret_cx + 8} A8 8 0 0 0 {ret_cx - 8} {y_ctx} H{ret_cx - 19}"
    out.append(f'<path d="{d_hop}" fill="none" stroke="{P["bg"]}" stroke-width="10" stroke-linecap="butt"/>')
    out.append(f'<path d="{d_ctx}" fill="none" stroke="{c3}" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/>')
    out.append(f'<path d="{d_ctx}" fill="none" stroke="{pulse}" stroke-width="2.2" stroke-linecap="round" stroke-dasharray="4 12" class="bpP"/>')
    out.append(f'<polygon points="{_tri(arrival_x, orch_bot, -math.pi / 2, 10)}" fill="{c3}"/>')

    _plate2(out, d, 404, y_ret, "RETRIEVE", c3, P["bg"])
    _plate2(out, d, 640, y_ctx, "CONTEXT", c3, P["bg"])

    # ---------------- band 4: LEARN ----------------
    c = bands[3]
    ny4, nh4 = 404, 52
    _node2(d, out, P, x=100, y=ny4, w=230, h=nh4, title="OBSERVABILITY", band=c, icon_kind="pulse",
           sub="traces · metrics · cost")
    _hwire(out, 330, 350, ny4 + nh4 / 2, c, pulse, width=2.6)
    _node2(d, out, P, x=350, y=ny4, w=232, h=nh4, title="EVAL HARNESS", band=c, icon_kind="check",
           sub="golden set · regressions")
    _hwire(out, 582, 602, ny4 + nh4 / 2, c, pulse, width=2.6)
    _node2(d, out, P, x=602, y=ny4, w=232, h=nh4, title="SHIP GATE", band=c, icon_kind="shield",
           sub="no green evals, no deploy", filled=True)

    # ---------------- notes strip ----------------
    sy, sh = 486, 40
    out.append(f'<rect x="{LX}" y="{sy}" width="{LW}" height="{sh}" rx="8" fill="{BLK}"/>')
    out.append(f'<rect x="{LX}" y="{sy}" width="{LW}" height="{sh}" rx="8" fill="none" stroke="{line}" stroke-width="2.2"/>')
    out.append(f'<polygon points="{LX + 12},{sy + 7} {LX + 80},{sy + 7} {LX + 74},{sy + sh - 7} {LX + 6},{sy + sh - 7}" fill="{t["yellow"]}"/>')
    out.append(d.text(LX + 44, sy + sh / 2 + 5.6, "NOTES", "bangers", 16.5, fill=BLK, anchor="middle", ls=1.3))
    notes = sd.get("notes", "")
    nsize = fit_size("spacegrotesk500", notes, 632, 12.8, 9.6)
    out.append(d.text(LX + 92, sy + sh / 2 + 4.4, notes, "spacegrotesk500", nsize, fill=CREAM))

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
    band_names = ["EDGE", "CONTROL", "DATA", "LEARN"]
    band_txt = "; ".join(f"{i + 1:02d} {nm}: {flow[i]['text']}" for i, nm in enumerate(band_names) if i < len(flow))
    desc = (
        "Systems-lab blueprint of a grounded AI system on grid paper. Four bands — "
        + band_txt
        + f" Design note: {BP_NOTE} Wires labelled retrieve and context connect the orchestrator to the retrieval stack. "
        + f"Notes strip: {notes}"
    )
    return d.finish("The Blueprint — systems lab architecture", desc)


# ---------------------------------------------------------------------------
# THE DESIGN DOCTRINE — six rules (864 x 360)
# ---------------------------------------------------------------------------

def build_doctrine(t: dict, sd: dict, still: bool = False) -> str:
    W, H = 864, 360
    d = Doc(t, W, H, still)
    dark = t["mode"] == "dark"
    ink = t["ink"]
    paper = "#0B0A16" if dark else "#FFF6E4"
    blk = BLK
    items = sd.get("doctrine", [])[:6]
    accents = DOCTRINE_ACCENTS["dark" if dark else "light"]
    tile_bg = "#181430" if dark else "#FFFFFF"
    shadow = t["magenta"] if dark else t["blue"]

    d.define(halftone_def("htA", ink, 9, 2.0, 32, opacity=0.10))
    d.define(halftone_def("htB", t["yellow"], 9, 2.0, 32, opacity=0.45))
    d.define('<clipPath id="dClip"><rect x="3" y="3" width="852" height="344" rx="14"/></clipPath>')

    out: list[str] = []
    out.append(f'<rect x="8" y="8" width="852" height="344" rx="16" fill="{shadow}"/>')
    out.append(f'<rect x="3" y="3" width="852" height="344" rx="14" fill="{paper}" stroke="{ink}" stroke-width="4.5"/>')
    out.append('<g clip-path="url(#dClip)">')
    out.append(corner_web(856, 4, 190, 7, 5, math.radians(98), math.radians(178), ink, 0.10, 1.6))
    out.append(corner_web(4, 350, 150, 6, 4, math.radians(-82), math.radians(-4), ink, 0.08, 1.4))
    out.append(f'<rect x="3" y="3" width="852" height="344" fill="url(#htA)" opacity=".5"/>')

    # header
    hx, hy = 26, 14
    tab_txt = "PLAYBOOK"
    tab_w = text_w("bangers", tab_txt, 18.5, 1.3) + 24
    out.append(f'<polygon points="{hx + 5},{hy} {hx + tab_w + 5:.1f},{hy} {hx + tab_w:.1f},{hy + 28} {hx},{hy + 28}" '
               f'fill="{t["red"] if not dark else t["magenta"]}"/>')
    out.append(f'<polygon points="{hx + 3},{hy - 3} {hx + tab_w + 3:.1f},{hy - 3} {hx + tab_w - 2:.1f},{hy + 25} {hx - 2},{hy + 25}" fill="{blk}"/>')
    out.append(d.text(hx + 11, hy + 15.8, tab_txt, "bangers", 18.5, fill=t["yellow"], ls=1.3))

    title = "THE DESIGN DOCTRINE"
    tx = hx + tab_w + 22
    tsize = 40
    out.append(d.text(tx + 4, hy + 36 + 4, title, "anton", tsize, fill=shadow, ls=0.8))
    out.append(d.text(tx, hy + 36, title, "anton", tsize, fill=ink, ls=0.8))
    out.append(d.text(842, 31, "SIX RULES · ONE PLAYBOOK", "jetbrains700", 10.8, fill=ink, anchor="end", ls=0.9))
    out.append(d.text(842, 46.5, "HOW I DRAW THE BOXES AND THE LINES", "jetbrains500", 9.8, fill=t["muted"], anchor="end", ls=0.6))
    out.append(f'<line x1="26" y1="64" x2="842" y2="64" stroke="{ink}" stroke-width="3"/>')
    out.append(f'<line x1="26" y1="69" x2="600" y2="69" stroke="{ink}" stroke-width="1.2" opacity=".55"/>')

    # cards 3 x 2
    cw, ch = 262, 106
    gx, gy = 15, 12
    x0, y0 = 24, 86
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
        out.append(f'<rect x="{x + 4.5}" y="{y + 4.5}" width="{cw}" height="{ch}" rx="12" fill="{ink}" opacity=".9"/>')
        out.append(f'<rect x="{x}" y="{y}" width="{cw}" height="{ch}" rx="12" fill="{tile_bg}" stroke="{ink}" stroke-width="3.2"/>')
        out.append(f'<path d="M{x + cw - 50} {y + 3.2} H{x + cw - 14} A10 10 0 0 1 {x + cw - 3.2} {y + 14} V{y + 50} Z" '
                   f'fill="url(#htB)" opacity=".8"/>')
        # number chip
        out.append(f'<rect x="{x + 15}" y="{y + 14}" width="29" height="29" rx="7" fill="{blk}" opacity=".85"/>')
        out.append(f'<rect x="{x + 12}" y="{y + 11}" width="29" height="29" rx="7" fill="{acc}" stroke="{blk}" stroke-width="2.2"/>')
        out.append(d.text(x + 26.5, y + 31.8, f"{i + 1:02d}", "bangers", 17.5, fill=ink_on, anchor="middle", ls=0.6))
        # accent icon top-right
        out.append(_doc_icon(it.get("icon", "core"), x + cw - 21, y + 25, 23, acc))
        # title
        title_it = it["title"]
        tsz = fit_size("anton", title_it, cw - 51 - 40 - len(title_it) * 0.3, 19.0, 12)
        out.append(d.text(x + 51, y + 32.5, title_it, "anton", tsz, fill=ink, ls=0.3))
        # body
        body = it["text"]
        bsize = 12.9
        lines = wrap_text("spacegrotesk500", body, bsize, cw - 26)
        while len(lines) > 3 and bsize > 10.8:
            bsize -= 0.3
            lines = wrap_text("spacegrotesk500", body, bsize, cw - 26)
        for li, ln in enumerate(lines[:3]):
            out.append(d.text(x + 13, y + 55 + li * 16.6, ln, "spacegrotesk500", bsize, fill=ink, opacity=0.9))
        out.append("</g></g>" if not still else "</g>")

    # caption
    cap = "EVERY BOX IS A PROMISE · EVERY ARROW IS A CONTRACT · EVERY TRADE-OFF IS A DECISION"
    ccap = 10.6
    capw = text_w("jetbrains700", cap, ccap, 1.1)
    cy_cap = 331
    out.append(d.text(432, cy_cap, cap, "jetbrains700", ccap, fill=ink, anchor="middle", ls=1.1, opacity=.88))
    lx1 = 432 - capw / 2 - 14
    rx1 = 432 + capw / 2 + 14
    out.append(f'<line x1="{lx1 - 70:.1f}" y1="{cy_cap - 3.5}" x2="{lx1:.1f}" y2="{cy_cap - 3.5}" stroke="{ink}" stroke-width="2" opacity=".45"/>')
    out.append(f'<line x1="{rx1:.1f}" y1="{cy_cap - 3.5}" x2="{rx1 + 70:.1f}" y2="{cy_cap - 3.5}" stroke="{ink}" stroke-width="2" opacity=".45"/>')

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
        (outdir / f"_bp2_{mode}.svg").write_text(build_blueprint(t, sd, still=True), encoding="utf-8")
        (outdir / f"_bp2_a_{mode}.svg").write_text(build_blueprint(t, sd, still=False), encoding="utf-8")
        (outdir / f"_doc2_{mode}.svg").write_text(build_doctrine(t, sd, still=True), encoding="utf-8")
        (outdir / f"_doc2_a_{mode}.svg").write_text(build_doctrine(t, sd, still=False), encoding="utf-8")
    html = (
        '<!doctype html><html><body style="margin:0;background:#222;padding:10px">'
        '<img src="_bp2_light.svg" style="width:864px;display:block;margin-bottom:10px">'
        '<img src="_bp2_dark.svg" style="width:864px;display:block;margin-bottom:10px">'
        '<img src="_doc2_light.svg" style="width:864px;display:block;margin-bottom:10px">'
        '<img src="_doc2_dark.svg" style="width:864px;display:block;margin-bottom:10px">'
        '</body></html>'
    )
    (outdir / "_sys2.html").write_text(html, encoding="utf-8")
    print("sys2 preview written")
