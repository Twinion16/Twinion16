"""Font pipeline: download Google Fonts woff2 sources once, subset per SVG, embed as base64."""
from __future__ import annotations

import base64
import io
import re
import urllib.parse
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "fonts" / "src"

GF = {
    "anton": ("Anton", 400),
    "bangers": ("Bangers", 400),
    "delagothic": ("Dela Gothic One", 400),
    "spacegrotesk500": ("Space Grotesk", 500),
    "spacegrotesk700": ("Space Grotesk", 700),
    "jetbrains500": ("JetBrains Mono", 500),
    "jetbrains700": ("JetBrains Mono", 700),
}

UA = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/126.0 Safari/537.36"
)

_cache: dict[tuple[str, str], str] = {}


def _ensure_source(key: str) -> Path:
    family, weight = GF[key]
    path = SRC / f"{key}.woff2"
    if path.exists() and path.stat().st_size > 500:
        return path
    SRC.mkdir(parents=True, exist_ok=True)
    fam = urllib.parse.quote(family)
    url = f"https://fonts.googleapis.com/css2?family={fam}:wght@{weight}&display=swap"
    css = requests.get(url, headers={"User-Agent": UA}, timeout=30).text
    # take the last (latin) block
    blocks = re.findall(r"/\*\s*([\w-]+)\s*\*/\s*@font-face\s*\{([^}]+)\}", css)
    chosen = None
    for name, body in blocks:
        if name == "latin":
            chosen = body
            break
    if chosen is None and blocks:
        chosen = blocks[-1][1]
    if chosen is None:
        raise RuntimeError(f"no @font-face for {family} {weight}: {css[:200]}")
    m = re.search(r"url\((https://[^)]+\.woff2)\)", chosen)
    if not m:
        raise RuntimeError(f"no woff2 url for {family} {weight}")
    data = requests.get(m.group(1), headers={"User-Agent": UA}, timeout=30).content
    path.write_bytes(data)
    return path


def font_face(key: str, text: str) -> str:
    """Return an @font-face CSS rule with a base64 woff2 subset containing `text`."""
    chars = "".join(sorted(set(text)))
    if not chars:
        return ""
    ck = (key, chars)
    if ck in _cache:
        return _cache[ck]
    src = _ensure_source(key)
    from fontTools import subset

    opts = subset.Options()
    opts.flavor = "woff2"
    opts.layout_features = ["kern", "liga", "calt"]
    opts.hinting = False
    opts.desubroutinize = True
    opts.name_IDs = ["*"]
    opts.notdef_outline = True
    font = subset.load_font(str(src), opts)
    sub = subset.Subsetter(options=opts)
    sub.populate(text=chars)
    sub.subset(font)
    buf = io.BytesIO()
    font.flavor = "woff2"
    font.save(buf)
    font.close()
    b64 = base64.b64encode(buf.getvalue()).decode("ascii")
    family = GF[key][0]
    weight = GF[key][1]
    rule = (
        f"@font-face{{font-family:'{family}';font-style:normal;font-weight:{weight};"
        f"src:url(data:font/woff2;base64,{b64}) format('woff2');}}"
    )
    _cache[ck] = rule
    return rule


def css_for(usages: list[tuple[str, str]]) -> str:
    """usages: list of (font key, text). Returns concatenated @font-face rules (deduped)."""
    out = []
    seen = set()
    for key, text in usages:
        rule = font_face(key, text)
        if rule and rule not in seen:
            seen.add(rule)
            out.append(rule)
    return "".join(out)


if __name__ == "__main__":
    for k in GF:
        p = _ensure_source(k)
        print(k, p.stat().st_size)
    r = font_face("bangers", "ARADHY THWIP!")
    print("subset rule bytes:", len(r))
