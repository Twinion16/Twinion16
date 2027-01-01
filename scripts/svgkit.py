"""Shared SVG toolkit + design system for the Spider-Verse profile build."""
from __future__ import annotations

import html
import math
import random
from functools import lru_cache
from pathlib import Path

from fontTools.ttLib import TTFont

import fonts as fontpipe

ROOT = Path(__file__).resolve().parent.parent

FAMILY = {
    "anton": ("Anton", 400),
    "bangers": ("Bangers", 400),
    "delagothic": ("Dela Gothic One", 400),
    "spacegrotesk500": ("Space Grotesk", 500),
    "spacegrotesk700": ("Space Grotesk", 700),
    "jetbrains500": ("JetBrains Mono", 500),
    "jetbrains700": ("JetBrains Mono", 700),
}

LIGHT = {
    "mode": "light",
    "bg0": "#8AD2FF", "bg1": "#FFE9C7", "bg2": "#FFC79A",
    "paper": "#FFF6E4", "paper2": "#FFE9C4",
    "ink": "#0C0B16", "ink2": "#2B2452", "muted": "#5C5478",
    "red": "#E8233A", "red2": "#B4112A", "blue": "#1E4FE0", "blue2": "#12308F",
    "cyan": "#00B4D8", "yellow": "#FFD23F", "yellow2": "#FFA51F",
    "magenta": "#E6297F", "purple": "#6C2BD9", "orange": "#FF7A1A",
    "white": "#FFFFFF",
    "line": "#0C0B16",
    "city": "#232359", "city2": "#3A3A99", "city3": "#15153A", "win": "#34347A",
    "web": "#0C0B16",
    "glow": "#FFE7A8",
}

DARK = {
    "mode": "dark",
    "bg0": "#06060D", "bg1": "#150D2E", "bg2": "#2C1052",
    "paper": "#0E0C1B", "paper2": "#18132E",
    "ink": "#F5F2FF", "ink2": "#C9C3E6", "muted": "#9B94BD",
    "red": "#FF2D46", "red2": "#B3122B", "blue": "#3F6BFF", "blue2": "#1B2E9E",
    "cyan": "#28E6FF", "yellow": "#FFE14D", "yellow2": "#FFA51F",
    "magenta": "#FF3D9A", "purple": "#9A6BFF", "orange": "#FF8A2B",
    "white": "#FFFFFF",
    "line": "#F5F2FF",
    "city": "#1B1238", "city2": "#2A1B57", "city3": "#0C0820", "win": "#33246B",
    "web": "#F5F2FF",
    "glow": "#28E6FF",
}

THEMES = {"light": LIGHT, "dark": DARK}


def esc(s: str) -> str:
    return html.escape(str(s), quote=False).replace('"', "&quot;")


@lru_cache(maxsize=None)
def _font(key: str) -> TTFont:
    return TTFont(str(fontpipe._ensure_source(key)))


@lru_cache(maxsize=20000)
def text_w(key: str, text: str, size: float, ls: float = 0.0) -> float:
    f = _font(key)
    cmap = f.getBestCmap()
    hmtx = f["hmtx"].metrics
    upm = f["head"].unitsPerEm
    total = 0.0
    default = upm * 0.5
    for ch in text:
        g = cmap.get(ord(ch))
        if g is None:
            total += default
        else:
            total += hmtx[g][0]
    w = total / upm * size
    return w + ls * max(0, len(text) - 1)


def wrap_text(key: str, text: str, size: float, max_w: float, ls: float = 0.0) -> list[str]:
    words = text.split()
    lines: list[str] = []
    cur = ""
    for w in words:
        cand = (cur + " " + w).strip()
        if cur and text_w(key, cand, size, ls) > max_w:
            lines.append(cur)
            cur = w
        else:
            cur = cand
    if cur:
        lines.append(cur)
    return lines


class Doc:
    """Accumulates defs/body and font usages, then renders a full SVG document."""

    def __init__(self, theme: dict, w: int, h: int, still: bool = False):
        self.t = theme
        self.w = w
        self.h = h
        self.still = still
        self.defs: list[str] = []
        self.body: list[str] = []
        self.usages: list[tuple[str, str]] = []
        self.css: list[str] = []

    # ---- accumulation -------------------------------------------------
    def define(self, s: str) -> None:
        self.defs.append(s)

    def add(self, *s: str) -> None:
        self.body.extend(s)

    def style(self, s: str) -> None:
        self.css.append(s)

    # ---- text ---------------------------------------------------------
    def text(
        self,
        x: float,
        y: float,
        s: str,
        key: str = "spacegrotesk500",
        size: float = 20,
        fill: str | None = None,
        anchor: str = "start",
        ls: float | None = None,
        opacity: float | None = None,
        extra: str = "",
    ) -> str:
        fam, wt = FAMILY[key]
        self.usages.append((key, s))
        attrs = [
            f'x="{x:g}"',
            f'y="{y:g}"',
            f'font-family="{fam}"',
            f'font-weight="{wt}"',
            f'font-size="{size:g}"',
            f'fill="{fill or self.t["ink"]}"',
        ]
        if anchor != "start":
            attrs.append(f'text-anchor="{anchor}"')
        if ls is not None:
            attrs.append(f'letter-spacing="{ls:g}"')
        if opacity is not None:
            attrs.append(f'opacity="{opacity:g}"')
        if extra:
            attrs.append(extra)
        return f'<text {" ".join(attrs)}>{esc(s)}</text>'

    def add_text(self, *a, **k) -> None:
        self.add(self.text(*a, **k))

    # ---- output -------------------------------------------------------
    def finish(self, title: str, desc: str, extra_head: str = "") -> str:
        # one @font-face subset per family for the whole document (not per text node)
        by_key: dict[str, str] = {}
        for key, text in self.usages:
            by_key[key] = by_key.get(key, "") + text
        faces = fontpipe.css_for(list(by_key.items()))
        css = faces + "".join(self.css)
        style = f"<style><![CDATA[{css}]]></style>" if css else ""
        return (
            f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
            f'width="{self.w}" height="{self.h}" viewBox="0 0 {self.w} {self.h}" '
            f'role="img" aria-labelledby="t d">'
            f'<title id="t">{esc(title)}</title><desc id="d">{esc(desc)}</desc>'
            f"{style}{extra_head}<defs>{''.join(self.defs)}</defs>{''.join(self.body)}</svg>"
        )


# ---------------------------------------------------------------------------
# Reusable artwork primitives
# ---------------------------------------------------------------------------

def halftone_def(pid: str, color: str, pitch: float = 10, r: float = 2.5, angle: float = 35,
                 cx: float | None = None, cy: float | None = None, opacity: float = 1.0) -> str:
    tf = f"translate({cx:g} {cy:g}) rotate({angle:g})" if cx is not None else f"rotate({angle:g})"
    return (
        f'<pattern id="{pid}" width="{pitch:g}" height="{pitch:g}" patternUnits="userSpaceOnUse" '
        f'patternTransform="{tf}"><circle cx="{pitch/2:g}" cy="{pitch/2:g}" r="{r:g}" fill="{color}" '
        f'opacity="{opacity:g}"/></pattern>'
    )


def spider_emblem(cx: float, cy: float, size: float, fill: str, angle: float = 0,
                  stroke_scale: float = 1.0, cls: str = "") -> str:
    """Classic 8-legged spider emblem, centred on (cx, cy); `size` = full height in px."""
    s = size / 100.0
    legs = []
    for sign in (1, -1):
        legs += [
            f"M{8*sign} -12 L{22*sign} -22 L{33*sign} -38",
            f"M{10*sign} -5 L{26*sign} -8 L{42*sign} -15",
            f"M{10*sign} 4 L{27*sign} 9 L{40*sign} 23",
            f"M{8*sign} 13 L{21*sign} 26 L{28*sign} 44",
        ]
    leg_path = " ".join(legs)
    sw = 6.6 * stroke_scale
    c = f'class="{cls}"' if cls else ""
    return (
        f'<g {c} transform="translate({cx:g} {cy:g}) rotate({angle:g}) scale({s:.4f})">'
        f'<path d="{leg_path}" fill="none" stroke="{fill}" stroke-width="{sw:g}" stroke-linecap="round"/>'
        f'<ellipse cx="0" cy="-17" rx="13" ry="17" fill="{fill}"/>'
        f'<ellipse cx="0" cy="10" rx="10" ry="13" fill="{fill}"/>'
        f"</g>"
    )


def spider_small(cx: float, cy: float, size: float, fill: str, angle: float = 0) -> str:
    """Compact spider silhouette for crawling along silk (returns group, no id)."""
    s = size / 40.0
    legs = []
    for sign in (1, -1):
        legs += [
            f"M{3*sign} -7 C{10*sign} -12 {14*sign} -16 {19*sign} -11",
            f"M{4*sign} -3 C{11*sign} -4 {16*sign} -5 {21*sign} -2",
            f"M{4*sign} 2 C{11*sign} 4 {16*sign} 7 {20*sign} 11",
            f"M{3*sign} 6 C{8*sign} 11 {10*sign} 16 {12*sign} 20",
        ]
    return (
        f'<g transform="translate({cx:g} {cy:g}) rotate({angle:g}) scale({s:.4f})">'
        f'<path d="{" ".join(legs)}" fill="none" stroke="{fill}" stroke-width="3.4" stroke-linecap="round"/>'
        f'<ellipse cx="0" cy="-4" rx="6.5" ry="8" fill="{fill}"/>'
        f'<ellipse cx="0" cy="6" rx="5" ry="6" fill="{fill}"/>'
        f"</g>"
    )


def burst_points(cx: float, cy: float, r_out: float, r_in: float, n: int, seed: int = 7,
                 jitter: float = 0.18) -> str:
    rnd = random.Random(seed)
    pts = []
    for i in range(n * 2):
        ang = (math.pi * i) / n - math.pi / 2
        r = r_out * (1 + rnd.uniform(-jitter, jitter)) if i % 2 == 0 else r_in * (1 + rnd.uniform(-jitter * 0.5, jitter * 0.5))
        pts.append(f"{cx + r * math.cos(ang):.1f},{cy + r * math.sin(ang):.1f}")
    return " ".join(pts)


def barcode(x: float, y: float, w: float, h: float, fill: str, seed: int = 3) -> str:
    rnd = random.Random(seed)
    bars = []
    cx = x
    while cx < x + w - 2:
        bw = rnd.choice([1.2, 1.8, 2.6, 3.4])
        gap = rnd.choice([1.4, 2.2, 3.0])
        if cx + bw > x + w:
            break
        bars.append(f'<rect x="{cx:.1f}" y="{y:g}" width="{bw:g}" height="{h:g}" fill="{fill}"/>')
        cx += bw + gap
    return "".join(bars)


def chunk_string(s: str) -> str:
    return s


def ease_skew_rect(x: float, y: float, w: float, h: float, skew: float, fill: str,
                   stroke: str | None = None, sw: float = 0, shadow: str | None = None,
                   shadow_dx: float = 5, shadow_dy: float = 5, rx: float = 0) -> str:
    """Skewed comic panel/box parallelogram."""
    p = [(x + skew, y), (x + w + skew, y), (x + w, y + h), (x, y + h)]
    pts = " ".join(f"{a:.1f},{b:.1f}" for a, b in p)
    out = ""
    if shadow:
        shadow_pts = " ".join(f"{a + shadow_dx:.1f},{b + shadow_dy:.1f}" for a, b in p)
        out += f'<polygon points="{shadow_pts}" fill="{shadow}"/>'
    out += f'<polygon points="{pts}" fill="{fill}"'
    if stroke:
        out += f' stroke="{stroke}" stroke-width="{sw:g}" stroke-linejoin="round"'
    out += "/>"
    return out
