"""Load brand icon path data from simple-icons SVGs cached in scripts/icons/."""
from __future__ import annotations

import re
from functools import lru_cache
from pathlib import Path

ICON_DIR = Path(__file__).resolve().parent / "icons"


@lru_cache(maxsize=None)
def icon_path(name: str) -> str:
    p = ICON_DIR / f"{name}.svg"
    txt = p.read_text(encoding="utf-8")
    ds = re.findall(r'<path[^>]*\bd="([^"]+)"', txt)
    if not ds:
        raise RuntimeError(f"no path in {p}")
    return " ".join(ds)


def icon(name: str, cx: float, cy: float, size: float, fill: str) -> str:
    """Simple-icons glyph (24x24 viewBox) centred at (cx, cy)."""
    d = icon_path(name)
    s = size / 24.0
    tx = cx - size / 2
    ty = cy - size / 2
    return f'<path transform="translate({tx:.2f} {ty:.2f}) scale({s:.4f})" d="{d}" fill="{fill}"/>'


# ---- custom glyphs (24x24 grid, drawn with strokes) -----------------------

def custom_icon(kind: str, cx: float, cy: float, size: float, fill: str, stroke_w: float = 2.1) -> str:
    s = size / 24.0
    if kind == "network":
        body = (
            f'<circle cx="5" cy="12" r="2.6" fill="none" stroke="{fill}" stroke-width="{stroke_w}"/>'
            f'<circle cx="19" cy="5.5" r="2.6" fill="none" stroke="{fill}" stroke-width="{stroke_w}"/>'
            f'<circle cx="19" cy="18.5" r="2.6" fill="none" stroke="{fill}" stroke-width="{stroke_w}"/>'
            f'<path d="M7.3 10.9 L16.7 6.6 M7.3 13.1 L16.7 17.4 M19 8.3 L19 15.7" fill="none" stroke="{fill}" stroke-width="{stroke_w}" stroke-linecap="round"/>'
        )
    elif kind == "wave":
        body = (
            f'<path d="M2 9 C5 3 8 3 10 8 S15 14 17 9 S21 5 22 8" fill="none" stroke="{fill}" stroke-width="{stroke_w + 0.3}" stroke-linecap="round"/>'
            f'<path d="M2 16 C5 11 8 11 10 15 S15 20 17 16 S21 12 22 15" fill="none" stroke="{fill}" stroke-width="{stroke_w + 0.3}" stroke-linecap="round" opacity=".65"/>'
        )
    elif kind == "rag":
        body = (
            f'<rect x="4" y="3" width="12" height="15" rx="1.6" fill="none" stroke="{fill}" stroke-width="{stroke_w}"/>'
            f'<path d="M7 7 H13 M7 10.5 H13 M7 14 H11" fill="none" stroke="{fill}" stroke-width="{stroke_w - 0.3}" stroke-linecap="round"/>'
            f'<circle cx="16" cy="15" r="4.2" fill="none" stroke="{fill}" stroke-width="{stroke_w + 0.3}"/>'
            f'<path d="M19.2 18.2 L22 21" fill="none" stroke="{fill}" stroke-width="{stroke_w + 0.6}" stroke-linecap="round"/>'
        )
    elif kind == "agent":
        body = (
            f'<rect x="5" y="7" width="14" height="11" rx="3" fill="none" stroke="{fill}" stroke-width="{stroke_w}"/>'
            f'<path d="M12 7 V3.6" fill="none" stroke="{fill}" stroke-width="{stroke_w}" stroke-linecap="round"/>'
            f'<circle cx="12" cy="3" r="1.4" fill="{fill}"/>'
            f'<circle cx="9.2" cy="12" r="1.5" fill="{fill}"/><circle cx="14.8" cy="12" r="1.5" fill="{fill}"/>'
            f'<path d="M9 15.4 H15 M2.5 11 V14 M21.5 11 V14" fill="none" stroke="{fill}" stroke-width="{stroke_w}" stroke-linecap="round"/>'
        )
    elif kind == "spark":
        body = (
            f'<path d="M12 2 L14.2 9.8 L22 12 L14.2 14.2 L12 22 L9.8 14.2 L2 12 L9.8 9.8 Z" fill="{fill}"/>'
        )
    elif kind == "arch":
        body = (
            f'<rect x="8" y="2.4" width="8" height="5" rx="1.2" fill="none" stroke="{fill}" stroke-width="{stroke_w - 0.2}"/>'
            f'<path d="M12 7.4 V12 M4.6 12 H19.4 M4.6 12 V16.4 M19.4 12 V16.4" fill="none" stroke="{fill}" stroke-width="{stroke_w - 0.2}" stroke-linecap="round"/>'
            f'<rect x="1.6" y="16.4" width="6" height="5" rx="1.2" fill="none" stroke="{fill}" stroke-width="{stroke_w - 0.2}"/>'
            f'<rect x="16.4" y="16.4" width="6" height="5" rx="1.2" fill="none" stroke="{fill}" stroke-width="{stroke_w - 0.2}"/>'
        )
    elif kind == "mesh":
        body = (
            f'<path d="M12 4.4 L4.4 19 H19.6 Z" fill="none" stroke="{fill}" stroke-width="{stroke_w - 0.4}" stroke-linejoin="round"/>'
            f'<path d="M12 14.2 V6.4 M10.4 15.2 L6.2 17.6 M13.6 15.2 L17.8 17.6" fill="none" stroke="{fill}" stroke-width="{stroke_w - 0.6}" stroke-linecap="round"/>'
            f'<circle cx="12" cy="4.2" r="2.4" fill="{fill}"/><circle cx="4.3" cy="19.2" r="2.4" fill="{fill}"/>'
            f'<circle cx="19.7" cy="19.2" r="2.4" fill="{fill}"/><circle cx="12" cy="14.4" r="2.1" fill="{fill}"/>'
        )
    elif kind == "bolt":
        body = f'<path d="M13 2 L5 13.5 H11 L10 22 L19 9.5 H13 Z" fill="{fill}"/>'
    elif kind == "lock":
        body = (
            f'<rect x="4.5" y="10.5" width="15" height="11" rx="2.4" fill="none" stroke="{fill}" stroke-width="{stroke_w}"/>'
            f'<path d="M8 10.5 V7.6 a4 4 0 0 1 8 0 V10.5" fill="none" stroke="{fill}" stroke-width="{stroke_w}" stroke-linecap="round"/>'
            f'<circle cx="12" cy="15.6" r="1.9" fill="{fill}"/><path d="M12 17 V19" stroke="{fill}" stroke-width="{stroke_w}" stroke-linecap="round"/>'
        )
    else:
        body = f'<circle cx="12" cy="12" r="8" fill="none" stroke="{fill}" stroke-width="{stroke_w}"/>'
    return f'<g transform="translate({cx - size / 2:.2f} {cy - size / 2:.2f}) scale({s:.4f})">{body}</g>'
