#!/usr/bin/env python3
"""Build every SVG asset, README.md and preview/index.html (v2 "Director's Cut").

Sources of truth:
  profile.yml              hand-written copy, stack, links
  data/github.json         live repo + commit data (scripts/fetch_data.py)
  data/contributions.json  live contribution calendar

Every scene is drawn natively at 864 px wide so it lands 1:1 in GitHub's
README column (846 px at a 1440 px viewport) instead of being scaled down.
"""
from __future__ import annotations

import html
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))

from build_meta import compute_stats, find_repo, fmt_day, load_data, load_profile  # noqa: E402
from scene_masthead import build_masthead, build_radar  # noqa: E402
from scene_misc2 import build_bugle2, build_footer2  # noqa: E402
from scene_system2 import build_blueprint, build_doctrine  # noqa: E402
from scene_web2 import build_arsenal2, build_city2  # noqa: E402
from scene_work2 import build_bench, build_cover, build_cover2  # noqa: E402
from svgkit import THEMES  # noqa: E402

DIMS = {
    "masthead": (864, 420),
    "radar": (864, 106),
    "cover": (864, 428),
    "cover2": (864, 428),
    "bench": (864, 98),
    "blueprint": (864, 560),
    "doctrine": (864, 360),
    "arsenal": (864, 390),
    "city": (864, 372),
    "bugle": (864, 176),
    "footer": (864, 300),
}
ORDER = ["masthead", "radar", "cover", "cover2", "bench", "blueprint", "doctrine", "arsenal", "city", "bugle", "footer"]
README_ASSETS = list(ORDER)


# ---------------------------------------------------------------------------
# Context: everything derived from profile.yml + live data
# ---------------------------------------------------------------------------

def short_commit(msg: str, limit: int = 44) -> str:
    """Compact a commit subject for the headline column without losing its meaning."""
    m = re.match(r"Merge pull request #(\d+) from \S+", msg)
    if m:
        return f"Merge PR #{m.group(1)}"
    msg = " ".join(msg.split())
    if len(msg) <= limit:
        return msg
    cut = msg[:limit].rsplit(" ", 1)[0].rstrip(" ,-–—:")
    return cut + "…"


def make_context(prof: dict, gh: dict, contrib: dict) -> dict:
    stats = compute_stats(contrib)
    feat = prof["featured"]
    repo = find_repo(gh, feat["repo"])
    commits = gh.get("commits", {}).get(feat["repo"], [])
    latest = commits[0] if commits else None
    b = stats["busiest"]
    teasers = prof["teasers"]
    teaser_titles = " + ".join(t["title"] for t in teasers)

    headlines = []
    if latest:
        headlines.append({
            "kicker": f"LATEST COMMIT · {latest['sha']}",
            "headline": short_commit(latest["message"]),
        })
    else:
        headlines.append({"kicker": "LATEST COMMIT", "headline": f"{feat['title']}: new commits landing soon"})
    headlines.append({"kicker": "IN THE LAB · NEXT ARC", "headline": f"{teaser_titles}: first look at what comes next"})
    if b:
        headlines.append({
            "kicker": "CITY DESK · CONTRIBUTIONS",
            "headline": f"{stats['total']} contributions, a {stats['streak']}-day streak and a {b['count']}-commit day",
        })
    else:
        headlines.append({"kicker": "CITY DESK · CONTRIBUTIONS", "headline": "The city is quiet... for now"})

    feat2 = prof["featured2"]
    pigeon_repo = find_repo(gh, feat2["repo"])

    wire = []
    if latest:
        wire.append(f"LATEST: {latest['sha']} {latest['message']}")
    pushed = fmt_day((repo.get("pushed_at") or "")[:10])
    wire.append(f"{repo['name'].upper()}: {repo['stars']} stars · {repo['forks']} forks · last push {pushed}")
    pigeon_pushed = fmt_day((pigeon_repo.get("pushed_at") or "")[:10])
    wire.append(f"{pigeon_repo['name'].upper()}: {pigeon_repo['stars']} stars · {pigeon_repo['forks']} forks · last push {pigeon_pushed}")
    if b:
        wire.append(
            f"CITY DESK: {stats['total']} contributions in {stats['days']} days · {stats['streak']}-day streak · "
            f"busiest day {fmt_day(b['date'])}"
        )
    wire.append(f"NEXT ARC: {teaser_titles} in development")
    wire.append(f"SEND A SIGNAL: {prof['email']}")
    wire.append("REFRESHED DAILY BY GITHUB ACTIONS")
    ticker = "  ★  ".join(wire) + "  ★  "

    cover_proj = {
        "issue": feat["issue"], "title": feat["title"], "tagline": feat["tagline"],
        "bullets": feat["bullets"], "stats_line": feat["stats_line"],
        "stats_note": feat.get("stats_note", ""), "repo": feat["repo"],
    }
    pigeon_proj = {
        "issue": feat2["issue"], "title": feat2["title"], "tagline": feat2["tagline"],
        "bullets": feat2["bullets"], "stats_line": feat2["stats_line"],
        "stats_note": feat2.get("stats_note", ""), "repo": feat2["repo"],
    }
    bench_items = [
        {"issue": tz["issue"], "title": tz["title"], "line": tz.get("line") or tz["subtitle"]}
        for tz in teasers
    ]
    return {
        "stats": stats, "repo": repo, "commits": commits, "latest": latest,
        "pigeon_repo": pigeon_repo, "pigeon_proj": pigeon_proj,
        "headlines": headlines, "ticker": ticker, "cover_proj": cover_proj, "bench_items": bench_items,
        "built_at": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
        "built_day": datetime.now(timezone.utc).strftime("%Y-%m-%d"),
    }


def alt_for(name: str, prof: dict, ctx: dict) -> str:
    stats = ctx["stats"]
    b = stats["busiest"]
    cover = ctx["cover_proj"]
    if name == "masthead":
        return (f"{prof['name'].title()} — {prof['tagline']}. Comic-book masthead: the name {prof['name']} in giant display type "
                f"beside a swinging spider-hero, a yellow sun and a THWIP! burst. Ribbon: {prof['tagline']}. "
                f"{prof['one_liner']} {prof['positioning']} Light mode wears the classic red-and-blue suit; dark mode switches "
                "to the black symbiote suit.")
    if name == "radar":
        return "On the radar right now — " + " | ".join(f"{it['label']}: {it['text']}" for it in prof["now"])
    if name == "cover":
        return (f"{cover['title']} — Issue #{cover['issue']} comic cover. {cover['tagline']} "
                + " ".join(cover["bullets"]) + f" {cover['stats_line']}.")
    if name == "cover2":
        p2 = ctx["pigeon_proj"]
        return (f"PastePigeon — Issue #{p2['issue']} comic cover: a clipboard flows through a Noise XX encrypted channel "
                "into a Windows tray app, an Android scaffold and the pigeon CLI. "
                f"{p2['title']} — {p2['tagline']} " + " ".join(p2["bullets"]) + f" {p2['stats_line']}.")
    if name == "bench":
        return ("Next arc — in the lab: "
                + " | ".join(f"Issue #{it['issue']} {it['title']}: {it['line']}" for it in ctx["bench_items"]))
    if name == "blueprint":
        sd = prof["system_design"]
        bands = " | ".join(f"{it['label']}: {it['text']}" for it in sd["flow"])
        return ("The Blueprint — a systems-lab architecture map of a grounded AI system in four bands. " + bands +
                " A design-note callout on the edge reads: shed load at the edge — backpressure + budgets beat a melted queue."
                " Arrows labelled retrieve and context loop between the orchestrator and the retrieval stack; a notes strip reads: "
                + sd["notes"])
    if name == "doctrine":
        sd = prof["system_design"]
        rules = "; ".join(f"{i + 1}. {it['title']} — {it['text'].rstrip('.')}" for i, it in enumerate(sd["doctrine"]))
        return "The Design Doctrine — six system design rules on a comic playbook card: " + rules + "."
    if name == "arsenal":
        return "Web Arsenal: " + ", ".join(f"{s['name']} ({s['role']})" for s in prof["stack"]) + "."
    if name == "city":
        s = f" Contributions: {stats['total']} in {stats['days']} days, {stats['active_days']} active days, {stats['streak']}-day streak."
        if b:
            s += f" Busiest day {fmt_day(b['date'])} with {b['count']}."
        return ("The City Never Sleeps — a comic night skyline where every building is one week of GitHub contributions; "
                "every lit window is a contribution, and a searchlight sweeps from the tallest tower." + s)
    if name == "bugle":
        return "The Daily Bugle, live headlines — " + " | ".join(f"{h['kicker']}: {h['headline']}" for h in ctx["headlines"])
    if name == "footer":
        return (f"Thanks for swinging by! The hero swings across a giant moon above the city. {prof['footer_line']}. "
                f"Email {prof['email']} · GitHub @{prof['handle']}. {prof['footer_note']}")
    return name


# ---------------------------------------------------------------------------
# SVG rendering
# ---------------------------------------------------------------------------

def build_svg(name: str, theme: dict, still: bool, prof: dict, ctx: dict) -> str:
    if name == "masthead":
        return build_masthead(theme, still=still, name=prof["name"], tagline=prof["tagline"], positioning=prof["positioning"])
    if name == "radar":
        return build_radar(theme, prof["now"], still=still)
    if name == "cover":
        return build_cover(theme, ctx["cover_proj"], still=still)
    if name == "cover2":
        return build_cover2(theme, ctx["pigeon_proj"], still=still)
    if name == "bench":
        return build_bench(theme, ctx["bench_items"], still=still)
    if name == "blueprint":
        return build_blueprint(theme, prof["system_design"], still=still)
    if name == "doctrine":
        return build_doctrine(theme, prof["system_design"], still=still)
    if name == "arsenal":
        return build_arsenal2(theme, prof["stack"], still=still)
    if name == "city":
        return build_city2(theme, ctx["stats"], still=still)
    if name == "bugle":
        return build_bugle2(theme, ctx["headlines"], ctx["ticker"], still=still)
    if name == "footer":
        return build_footer2(theme, still=still, footer_line=prof["footer_line"], footer_note=prof["footer_note"],
                             email=prof["email"], handle=prof["handle"])
    raise KeyError(name)


def write_assets(prof: dict, ctx: dict) -> dict:
    sizes: dict[str, int] = {}
    for mode in ("light", "dark"):
        d = ROOT / "assets" / mode
        d.mkdir(parents=True, exist_ok=True)
        for name in ORDER:
            for still in (False, True):
                fname = f"{name}-still.svg" if still else f"{name}.svg"
                svg = build_svg(name, THEMES[mode], still, prof, ctx)
                (d / fname).write_text(svg, encoding="utf-8")
                sizes[f"{mode}/{fname}"] = len(svg.encode("utf-8"))
    return sizes


# ---------------------------------------------------------------------------
# README helpers
# ---------------------------------------------------------------------------

def pic(name: str, alt: str, tag: str, prefix: str = "", bust: bool = True) -> str:
    """Responsive <picture> with dark + reduced-motion sources.

    `bust=False` drops the ?v= query (needed for file:// preview, where Chrome
    refuses query strings on local files).
    """
    w, h = DIMS[name]
    a = html.escape(alt, quote=True)
    q = f"?v={tag}" if bust else ""
    light = f"{prefix}assets/light/{name}.svg{q}"
    dark = f"{prefix}assets/dark/{name}.svg{q}"
    ls = f"{prefix}assets/light/{name}-still.svg{q}"
    ds = f"{prefix}assets/dark/{name}-still.svg{q}"
    return (
        "<picture>\n"
        f'  <source media="(prefers-color-scheme: dark) and (prefers-reduced-motion: reduce)" srcset="{ds}">\n'
        f'  <source media="(prefers-color-scheme: dark)" srcset="{dark}">\n'
        f'  <source media="(prefers-reduced-motion: reduce)" srcset="{ls}">\n'
        f'  <img src="{light}" alt="{a}" width="{w}" height="{h}">\n'
        "</picture>"
    )


def intro_md(prof: dict, ctx: dict) -> str:
    return ("**Many strands. One web.** I'm Aradhy — an AI engineer who designs systems end to end: bonding networks "
            "and syncing clipboards in Rust, grounding retrieval in evals, and giving agents guardrails.")


def links_md(prof: dict) -> str:
    mail = f"mailto:{prof['email']}?subject=Signal%20from%20GitHub"
    gh = f"https://github.com/{prof['github']}"
    repo = f"https://github.com/{prof['github']}/{prof['featured']['repo']}"
    pigeon = f"https://github.com/{prof['github']}/{prof['featured2']['repo']}"
    return (f"[**✉ EMAIL**]({mail}) &nbsp;·&nbsp; [**GITHUB · @{prof['handle']}**]({gh}) "
            f"&nbsp;·&nbsp; [**MULTILINK**]({repo}) &nbsp;·&nbsp; [**PASTEPIGEON**]({pigeon})")


def city_line(ctx: dict) -> str:
    s = ctx["stats"]
    b = s["busiest"]
    parts = [f"**{s['total']} contributions**", f"{s['active_days']} active days", f"{s['streak']}-day longest streak"]
    if b:
        parts.append(f"busiest day {fmt_day(b['date'])} — {b['count']} contributions")
    parts.append(f"{s['days']} days tracked")
    return " · ".join(parts) + "."


def city_remark(ctx: dict, gh_url: str) -> str:
    return f"One tower per week, every lit window is a contribution — [live graph on GitHub]({gh_url})."


def sd_flow_lines(prof: dict) -> list[str]:
    return [f"- **{f['label']}** — {f['text']}" for f in prof["system_design"]["flow"]]


def doctrine_breath(prof: dict) -> str:
    return " · ".join(it["title"].capitalize() for it in prof["system_design"]["doctrine"]) + "."


def stack_lines(prof: dict) -> list[str]:
    """Real text homonyms for the Web Arsenal graphic, grouped like the card."""
    systems = [s for s in prof["stack"] if s.get("group", "systems") == "systems"]
    ai = [s for s in prof["stack"] if s.get("group") == "ai"]
    a = " · ".join(f"{s['name']} *({s['role']})*" for s in systems)
    b = " · ".join(f"{s['name']} *({s['role']})*" for s in ai)
    return [f"- **Systems & design** — {a}", f"- **AI & interfaces** — {b}"]


def bugle_bullets(ctx: dict) -> list[str]:
    h = ctx["headlines"]
    repo = ctx["repo"]
    latest = ctx["latest"]
    out = []
    if latest:
        out.append(f"- **{h[0]['kicker']}** — [*{latest['message']}*]({repo['html_url']}/commit/{latest['sha']})")
    else:
        out.append(f"- **{h[0]['kicker']}** — {h[0]['headline']}")
    out.append(f"- **{h[1]['kicker']}** — {h[1]['headline']}")
    out.append(f"- **{h[2]['kicker']}** — {h[2]['headline']}")
    return out


# ---------------------------------------------------------------------------
# README.md
# ---------------------------------------------------------------------------

def render_readme(prof: dict, ctx: dict, tag: str) -> str:
    feat = prof["featured"]
    feat2 = prof["featured2"]
    repo = ctx["repo"]
    pigeon_repo = ctx["pigeon_repo"]
    alt = {n: alt_for(n, prof, ctx) for n in ORDER}
    mail = f"mailto:{prof['email']}?subject=Signal%20from%20GitHub"
    gh_url = f"https://github.com/{prof['github']}"
    repo_url = repo.get("html_url") or f"https://github.com/{prof['github']}/{feat['repo']}"
    pigeon_url = pigeon_repo.get("html_url") or f"https://github.com/{prof['github']}/{feat2['repo']}"

    dossier = "\n\n".join(f"**{d['kicker']}** {d['text']}" for d in prof["dossier"])
    feat_bullets = "\n".join(f"- {x}" for x in feat["bullets"])
    feat2_bullets = "\n".join(f"- {x}" for x in feat2["bullets"])
    sd = prof["system_design"]
    sd_flow_md = "\n".join(sd_flow_lines(prof))
    stack_md = "\n".join(stack_lines(prof))
    bugle_md = "\n".join(bugle_bullets(ctx))
    breath = doctrine_breath(prof)

    return f"""<!-- ═══════════════════════════════════════════════════════════════════════
     TWINION16 · SPIDER-VERSE PROFILE · ISSUE #00 — THE ORIGIN (Director's Cut)
     Generated from profile.yml + live GitHub data by scripts/build.py.
     No screenshots, no Canva — hand-coded SVG and real text.
     With great power comes great version control.
     ═══════════════════════════════════════════════════════════════════════ -->

<div align="center">
<a href="{gh_url}">{pic("masthead", alt["masthead"], tag)}</a>
</div>

<div align="center">

{intro_md(prof, ctx)}

{links_md(prof)}

</div>

## ◆ THE ORIGIN — WHO IS ARADHY?

<div align="center">
{pic("radar", alt["radar"], tag)}
</div>

<details>
<summary><b>🕸️ UNMASK THE DOSSIER — who is behind the mask?</b></summary>
<br>

{dossier}

<sub>🕷️ Suit: classic red-and-blue in light mode, symbiote black in dark mode. Both run the same code.</sub>

</details>

## ◆ SELECTED WORK — THE COVERS

<div align="center">
<a href="{repo_url}">{pic("cover", alt["cover"], tag)}</a>
</div>

### ⚡ ISSUE #{feat['issue']} · [{feat['repo']}]({repo_url}) — *{feat['tagline'].title()}*

{feat_bullets}

<sub><code>Rust</code> · 237 tests · 12/12 simulator scenarios · 92/92 checks · clippy + cargo-deny in CI · {feat['stats_note']} · <b><a href="{repo_url}">Read the source →</a></b></sub>

<div align="center">
<a href="{pigeon_url}">{pic("cover2", alt["cover2"], tag)}</a>
</div>

### 🕊️ ISSUE #{feat2['issue']} · [{feat2['repo']}]({pigeon_url}) — *{feat2['tagline'].title()}*

{feat2_bullets}

<sub><code>Rust</code> · Noise XX E2E · Tauri 2 + React · MIT · 46 unit tests · two-process E2E · v0.1.0-alpha.3 preview · <b><a href="{pigeon_url}">Read the source →</a></b></sub>

<div align="center">
{pic("bench", alt["bench"], tag)}
</div>

<sub>🧪 In the lab: RAG Engine and Agents are in development — real work in progress, no fake launches. When they ship, they get a real cover.</sub>

## ◆ SYSTEMS LAB — BLUEPRINTS & TRADE-OFFS

<div align="center">
{pic("blueprint", alt["blueprint"], tag)}
</div>

{sd['lead']}

<details>
<summary><b>🧭 TRACE THE REQUEST — the four bands in plain text</b></summary>
<br>

{sd_flow_md}

</details>

<div align="center">
{pic("doctrine", alt["doctrine"], tag)}
</div>

**The playbook in one breath:** {breath} <sub>🧭 The blueprint is the reference path; every project I ship gets its own ADRs, trade-offs and evals.</sub>

## ◆ WEB ARSENAL — TOOLS OF THE TRADE

<div align="center">
{pic("arsenal", alt["arsenal"], tag)}
</div>

{stack_md}

## ◆ LIVE FROM GITHUB — THE CITY & THE BUGLE

<div align="center">
{pic("city", alt["city"], tag)}
</div>

{city_line(ctx)} {city_remark(ctx, gh_url)}

<div align="center">
{pic("bugle", alt["bugle"], tag)}
</div>

{bugle_md}

<sub>🗞️ Wire refreshed automatically every day by GitHub Actions · last build {ctx['built_at']} · <a href="{gh_url}/{prof['github']}/actions">see the press room</a></sub>

## ◆ SEND A SIGNAL — LET'S BUILD

<div align="center">

### Got a hard system to design, a RAG pipeline to ship, or a role to fill?

**Let's build it together.**

[**✉ {prof['email']}**]({mail}) &nbsp;·&nbsp; [**GITHUB · @{prof['handle']}**]({gh_url}) &nbsp;·&nbsp; [**MULTILINK**]({repo_url}) &nbsp;·&nbsp; [**PASTEPIGEON**]({pigeon_url})

</div>

<div align="center">
{pic("footer", alt["footer"], tag)}
</div>

<sub>Fonts: Anton, Bangers, Space Grotesk, JetBrains Mono (SIL OFL) · icons: Simple Icons (CC0) · artwork: hand-coded SVG, embedded as subsets.</sub>

<!-- 🕷️ Raw-HTML reader spotted. Fun facts: this page is rebuilt from profile.yml + live GitHub data;
     the hero swings with SMIL, the skyline has one tower per week, and dark mode is the symbiote suit.
     Not all heroes wear capes — some write ADRs. Say hi: {prof['email']} -->
"""


# ---------------------------------------------------------------------------
# preview/index.html — local GitHub-ish harness
# ---------------------------------------------------------------------------

PREVIEW_CSS = """
:root{color-scheme:light dark;--bg:#ffffff;--fg:#1f2328;--muted:#59636e;--border:#d1d9e0;--code:#eff1f3;--link:#0969da;--panel:#f6f8fa}
@media (prefers-color-scheme:dark){:root{--bg:#0d1117;--fg:#e6edf3;--muted:#9198a1;--border:#3d444d;--code:#151b23;--link:#4493f8;--panel:#151b23}}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--fg);font:16px/1.55 -apple-system,BlinkMacSystemFont,"Segoe UI",Helvetica,Arial,sans-serif}
.ribbon{background:var(--panel);border-bottom:1px solid var(--border);font:600 12px/1 ui-monospace,SFMono-Regular,Consolas,monospace;letter-spacing:.04em;color:var(--muted);padding:10px 16px;text-align:center;text-transform:uppercase}
.ribbon b{color:var(--fg)}
.markdown-body{max-width:888px;margin:0 auto;padding:28px 24px 72px}
.markdown-body h2{font-size:1.5em;font-weight:600;border-bottom:1px solid var(--border);padding-bottom:.3em;margin:32px 0 16px}
.markdown-body h3{font-size:1.22em;font-weight:600;margin:26px 0 12px}
.markdown-body p{margin:0 0 16px}
.markdown-body ul,.markdown-body ol{padding-left:2em;margin:0 0 16px}
.markdown-body li{margin:.25em 0}
.markdown-body a{color:var(--link);text-decoration:none}
.markdown-body a:hover{text-decoration:underline}
.markdown-body code{background:var(--code);padding:.15em .35em;border-radius:6px;font:85% ui-monospace,SFMono-Regular,Consolas,monospace}
.markdown-body sub{color:var(--muted);font-size:.78em}
.markdown-body blockquote{margin:0 0 16px;padding:0 1em;color:var(--muted);border-left:.25em solid var(--border)}
.markdown-body details{border:1px solid var(--border);border-radius:8px;padding:10px 16px;margin:0 0 16px;background:var(--panel)}
.markdown-body summary{cursor:pointer;font-weight:600}
.markdown-body details[open] summary{margin-bottom:10px}
.center{text-align:center}
.center img{max-width:100%;height:auto}
.center p{margin:6px 0}
.markdown-body img{max-width:100%;height:auto;vertical-align:middle}
"""


def render_preview(prof: dict, ctx: dict, tag: str) -> str:
    prefix = "../"
    p = lambda n: pic(n, alt[n], tag, prefix, False)  # noqa: E731
    feat = prof["featured"]
    feat2 = prof["featured2"]
    repo = ctx["repo"]
    pigeon_repo = ctx["pigeon_repo"]
    repo_url = repo.get("html_url") or f"https://github.com/{prof['github']}/{feat['repo']}"
    pigeon_url = pigeon_repo.get("html_url") or f"https://github.com/{prof['github']}/{feat2['repo']}"
    alt = {n: alt_for(n, prof, ctx) for n in ORDER}
    mail = f"mailto:{prof['email']}?subject=Signal%20from%20GitHub"
    gh_url = f"https://github.com/{prof['github']}"
    dossier_html = "\n".join(f"<p><strong>{html.escape(d['kicker'])}</strong> {html.escape(d['text'])}</p>" for d in prof["dossier"])
    feat_bullets = "\n".join(f"<li>{html.escape(x)}</li>" for x in feat["bullets"])
    feat2_bullets = "\n".join(f"<li>{html.escape(x)}</li>" for x in feat2["bullets"])
    stack_lis = "\n".join(f"<li>{ln[2:].replace('**', '').replace('*', '')}</li>" for ln in stack_lines(prof))
    sd = prof["system_design"]
    sd_flow_html = "\n".join(
        f"<li><strong>{html.escape(f['label'])}</strong> — {html.escape(f['text'])}</li>" for f in sd["flow"]
    )
    breath = html.escape(doctrine_breath(prof))
    bugle_lis = []
    for i, b in enumerate(bugle_bullets(ctx)):
        h = ctx["headlines"][i]
        latest = ctx["latest"]
        if i == 0 and latest:
            bugle_lis.append(
                f"<li><strong>{html.escape(h['kicker'])}</strong> — <a href=\"{repo_url}/commit/{latest['sha']}\"><em>{html.escape(latest['message'])}</em></a></li>"
            )
        else:
            bugle_lis.append(f"<li><strong>{html.escape(h['kicker'])}</strong> — {html.escape(h['headline'])}</li>")
    bugle_lis_html = "\n".join(bugle_lis)
    city_txt = city_line(ctx).replace("**", "")
    city_rm = f'One tower per week, every lit window is a contribution — <a href="{gh_url}">live graph on GitHub</a>.'

    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>README local preview · Twinion16</title>
<style>{PREVIEW_CSS}</style>
</head>
<body>
<div class="ribbon">Local preview · <b>theme follows your OS</b> (emulate dark with DevTools) · rebuilt by <code>python scripts/build.py</code></div>
<article class="markdown-body">

<div class="center">
<a href="{gh_url}">{p("masthead")}</a>
</div>

<div class="center">
<p>{html.escape(intro_md(prof, ctx)).replace("**", "")}</p>
<p><a href="{mail}"><strong>✉ EMAIL</strong></a> &nbsp;·&nbsp; <a href="{gh_url}"><strong>GITHUB · @{prof['handle']}</strong></a> &nbsp;·&nbsp; <a href="{repo_url}"><strong>MULTILINK</strong></a> &nbsp;·&nbsp; <a href="{pigeon_url}"><strong>PASTEPIGEON</strong></a></p>
</div>

<h2>◆ THE ORIGIN — WHO IS ARADHY?</h2>

<div class="center">
{p("radar")}
</div>

<details>
<summary>🕸️ UNMASK THE DOSSIER — who is behind the mask?</summary>
{dossier_html}
<p><sub>🕷️ Suit: classic red-and-blue in light mode, symbiote black in dark mode. Both run the same code.</sub></p>
</details>

<h2>◆ SELECTED WORK — THE COVERS</h2>

<div class="center">
<a href="{repo_url}">{p("cover")}</a>
</div>

<h3>⚡ ISSUE #{feat['issue']} · <a href="{repo_url}">{html.escape(feat['repo'])}</a> — <em>{html.escape(feat['tagline'].title())}</em></h3>
<ul>
{feat_bullets}
</ul>
<p><sub><code>Rust</code> · 237 tests · 12/12 simulator scenarios · 92/92 checks · clippy + cargo-deny in CI · {html.escape(feat['stats_note'])} · <b><a href="{repo_url}">Read the source →</a></b></sub></p>

<div class="center">
<a href="{pigeon_url}">{p("cover2")}</a>
</div>

<h3>🕊️ ISSUE #{feat2['issue']} · <a href="{pigeon_url}">{html.escape(feat2['repo'])}</a> — <em>{html.escape(feat2['tagline'].title())}</em></h3>
<ul>
{feat2_bullets}
</ul>
<p><sub><code>Rust</code> · Noise XX E2E · Tauri 2 + React · MIT · 46 unit tests · two-process E2E · v0.1.0-alpha.3 preview · <b><a href="{pigeon_url}">Read the source →</a></b></sub></p>

<div class="center">
{p("bench")}
</div>
<p><sub>🧪 In the lab: RAG Engine and Agents are in development — real work in progress, no fake launches. When they ship, they get a real cover.</sub></p>

<h2>◆ SYSTEMS LAB — BLUEPRINTS &amp; TRADE-OFFS</h2>
<div class="center">
{p("blueprint")}
</div>
<p>{html.escape(sd['lead'])}</p>
<details>
<summary>🧭 TRACE THE REQUEST — the four bands in plain text</summary>
<ul>
{sd_flow_html}
</ul>
</details>
<div class="center">
{p("doctrine")}
</div>
<p><strong>The playbook in one breath:</strong> {breath} <sub>🧭 The blueprint is the reference path; every project I ship gets its own ADRs, trade-offs and evals.</sub></p>

<h2>◆ WEB ARSENAL — TOOLS OF THE TRADE</h2>
<div class="center">
{p("arsenal")}
</div>
<ul>
{stack_lis}
</ul>

<h2>◆ LIVE FROM GITHUB — THE CITY &amp; THE BUGLE</h2>
<div class="center">
{p("city")}
</div>
<p>{html.escape(city_txt)} {city_rm}</p>
<div class="center">
{p("bugle")}
</div>
<ul>
{bugle_lis_html}
</ul>
<p><sub>🗞️ Wire refreshed automatically every day by GitHub Actions · last build {ctx['built_at']} · <a href="{gh_url}/{prof['github']}/actions">see the press room</a></sub></p>

<h2>◆ SEND A SIGNAL — LET'S BUILD</h2>
<div class="center">
<h3>Got a hard system to design, a RAG pipeline to ship, or a role to fill?</h3>
<p><strong>Let's build it together.</strong></p>
<p><a href="{mail}"><strong>✉ {html.escape(prof['email'])}</strong></a> &nbsp;·&nbsp; <a href="{gh_url}"><strong>GITHUB · @{prof['handle']}</strong></a> &nbsp;·&nbsp; <a href="{repo_url}"><strong>MULTILINK</strong></a> &nbsp;·&nbsp; <a href="{pigeon_url}"><strong>PASTEPIGEON</strong></a></p>
</div>

<div class="center">
{p("footer")}
</div>

<p><sub>Fonts: Anton, Bangers, Space Grotesk, JetBrains Mono (SIL OFL) · icons: Simple Icons (CC0) · artwork: hand-coded SVG, embedded as subsets.</sub></p>

</article>
</body>
</html>
"""


# ---------------------------------------------------------------------------
# main
# ---------------------------------------------------------------------------

def main() -> None:
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:  # noqa: BLE001
        pass
    prof = load_profile()
    gh, contrib = load_data()
    ctx = make_context(prof, gh, contrib)
    tag = datetime.now(timezone.utc).strftime("%Y%m%d")

    sizes = write_assets(prof, ctx)
    readme = render_readme(prof, ctx, tag)
    (ROOT / "README.md").write_text(readme, encoding="utf-8")
    (ROOT / "preview").mkdir(exist_ok=True)
    (ROOT / "preview" / "index.html").write_text(render_preview(prof, ctx, tag), encoding="utf-8")

    print(f"Built {len(sizes)} SVG files, README.md ({len(readme.encode('utf-8')) / 1024:.1f} KB) and preview/index.html\n")
    print(f"{'asset':<18}{'light':>9}{'dark':>9}{'light-still':>13}{'dark-still':>12}{'KB':>9}")
    total = 0
    for name in ORDER:
        vals = [sizes[f"{m}/{name}{sfx}.svg"] for m in ("light", "dark") for sfx in ("", "-still")]
        total += sum(vals)
        print(f"{name:<18}{vals[0]/1024:>8.1f}K{vals[1]/1024:>8.1f}K{vals[2]/1024:>12.1f}K{vals[3]/1024:>11.1f}K{sum(vals)/1024:>8.1f}K")
    view_anim = sum(sizes[f"light/{n}.svg"] for n in README_ASSETS)
    view_still = sum(sizes[f"light/{n}-still.svg"] for n in README_ASSETS)
    print(f"\nTotal on disk: {total / 1024:.1f} KB across {len(sizes)} SVGs")
    print(f"README weight per view (light animated): {view_anim / 1024:.1f} KB | (still / reduced motion): {view_still / 1024:.1f} KB")
    print(f"Cache-bust tag: v={tag} · build {ctx['built_at']}")
    print("background: " + " · ".join(ORDER))


if __name__ == "__main__":
    main()
