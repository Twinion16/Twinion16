#!/usr/bin/env python3
"""Build every SVG asset, README.md and preview/index.html.

Sources of truth:
  profile.yml          hand-written copy, stack, links
  data/github.json     live repo + commit data (scripts/fetch_data.py)
  data/contributions.json  live contribution calendar
"""
from __future__ import annotations

import html
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))

from build_meta import compute_stats, find_repo, fmt_day, load_data, load_profile  # noqa: E402
from scene_hero import build_hero  # noqa: E402
from scene_misc import build_bugle, build_divider, build_footer, build_radar  # noqa: E402
from scene_system import build_blueprint, build_doctrine  # noqa: E402
from scene_web import build_arsenal, build_city  # noqa: E402
from scene_work import build_cover, build_teaser  # noqa: E402
from svgkit import THEMES  # noqa: E402

DIMS = {
    "hero": (1150, 500),
    "radar": (1150, 128),
    "cover": (1150, 540),
    "teaser-rag": (392, 210),
    "teaser-agents": (392, 210),
    "blueprint": (1150, 620),
    "doctrine": (1150, 376),
    "arsenal": (1150, 470),
    "city": (1150, 470),
    "bugle": (1150, 208),
    "divider": (1150, 46),
    "footer": (1150, 340),
}
ORDER = ["hero", "radar", "cover", "teaser-rag", "teaser-agents", "blueprint", "doctrine",
         "arsenal", "city", "bugle", "divider", "footer"]
# assets actually referenced by README.md (divider is used too)
README_ASSETS = ["hero", "divider", "radar", "cover", "teaser-rag", "teaser-agents", "blueprint", "doctrine",
                 "arsenal", "city", "bugle", "footer"]


# ---------------------------------------------------------------------------
# Context: everything derived from profile.yml + live data
# ---------------------------------------------------------------------------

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
            "kicker": f"LATEST COMMIT · {latest['sha']} · {fmt_day(latest['date'][:10], with_year=False).upper()}",
            "headline": latest["message"],
        })
    else:
        headlines.append({"kicker": "LATEST COMMIT", "headline": f"{feat['title']}: new commits landing soon"})
    headlines.append({"kicker": "IN THE LAB · NEXT ARC", "headline": f"{teaser_titles}: first look at what comes next"})
    if b:
        headlines.append({
            "kicker": "CITY DESK · CONTRIBUTIONS",
            "headline": f"{stats['total']} contributions, a {stats['streak']}-day streak and a {b['count']}-contribution day",
        })
    else:
        headlines.append({"kicker": "CITY DESK · CONTRIBUTIONS", "headline": "The city is quiet... for now"})

    wire = []
    if latest:
        wire.append(f"LATEST: {latest['sha']} {latest['message']}")
    pushed = fmt_day((repo.get("pushed_at") or "")[:10])
    wire.append(f"{repo['name'].upper()}: {repo['stars']} stars · {repo['forks']} forks · last push {pushed}")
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
    }
    return {
        "stats": stats, "repo": repo, "commits": commits, "latest": latest,
        "headlines": headlines, "ticker": ticker, "cover_proj": cover_proj,
        "built_at": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
        "built_day": datetime.now(timezone.utc).strftime("%Y-%m-%d"),
    }


def alt_for(name: str, prof: dict, ctx: dict) -> str:
    stats = ctx["stats"]
    b = stats["busiest"]
    cover = ctx["cover_proj"]
    if name == "hero":
        return (f"{prof['name'].title()} — {prof['tagline']}. Comic-book masthead: a spider-hero swings on silk "
                f"above a city skyline while the name {prof['name']} hangs from threads. {prof['positioning']} "
                "Light mode wears the classic red-and-blue suit; dark mode switches to the black symbiote suit.")
    if name == "radar":
        return "On the radar right now — " + " | ".join(f"{it['label']}: {it['text']}" for it in prof["now"])
    if name == "cover":
        return (f"{cover['title']} — Issue #{cover['issue']} comic cover. {cover['tagline']} "
                + " ".join(cover["bullets"]) + f" {cover['stats_line']}.")
    if name.startswith("teaser-"):
        kind = name.split("-", 1)[1]
        for tz in prof["teasers"]:
            if tz["kind"] == kind:
                return f"{tz['title']} — Issue #{tz['issue']} teaser cover ({tz['status']}). {tz['subtitle']}"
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
    if name == "divider":
        return "A silk thread stretches across the page while a small spider crawls along it."
    if name == "footer":
        return (f"Thanks for swinging by! The hero swings across a giant moon above the city. {prof['footer_line']}. "
                f"Email {prof['email']} · GitHub @{prof['handle']}.")
    return name


# ---------------------------------------------------------------------------
# SVG rendering
# ---------------------------------------------------------------------------

def build_svg(name: str, theme: dict, still: bool, prof: dict, ctx: dict) -> str:
    if name == "hero":
        return build_hero(theme, still=still, name=prof["name"], tagline=prof["tagline"], positioning=prof["positioning"])
    if name == "radar":
        return build_radar(theme, prof["now"], still=still)
    if name == "cover":
        return build_cover(theme, ctx["cover_proj"], still=still)
    if name.startswith("teaser-"):
        kind = name.split("-", 1)[1]
        for tz in prof["teasers"]:
            if tz["kind"] == kind:
                return build_teaser(theme, tz["kind"], tz["issue"], tz["title"], tz["subtitle"],
                                    tz.get("status", "IN DEVELOPMENT"), still=still)
        raise KeyError(name)
    if name == "blueprint":
        return build_blueprint(theme, prof["system_design"], still=still)
    if name == "doctrine":
        return build_doctrine(theme, prof["system_design"], still=still)
    if name == "arsenal":
        return build_arsenal(theme, prof["stack"], still=still)
    if name == "city":
        return build_city(theme, ctx["stats"], still=still)
    if name == "bugle":
        return build_bugle(theme, ctx["headlines"], ctx["ticker"], still=still)
    if name == "divider":
        return build_divider(theme, still=still)
    if name == "footer":
        return build_footer(theme, still=still, footer_line=prof["footer_line"], footer_note=prof["footer_note"],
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
    return (
        "**Many strands. One web.** I'm Aradhy — an AI engineer who designs systems end to end: bonding networks in Rust, "
        "grounding retrieval in evals, and giving agents guardrails. Currently building **MultiLink**: multipath internet "
        "bonding for Windows 11, with **RAG engines** and **agents** on the bench in the lab."
    )


def links_md(prof: dict) -> str:
    mail = f"mailto:{prof['email']}?subject=Signal%20from%20GitHub"
    gh = f"https://github.com/{prof['github']}"
    repo = f"https://github.com/{prof['github']}/{prof['featured']['repo']}"
    return (f"[**✉ EMAIL**]({mail}) &nbsp;·&nbsp; [**GITHUB · @{prof['handle']}**]({gh}) "
            f"&nbsp;·&nbsp; [**MULTILINK**]({repo})")


def city_line(ctx: dict) -> str:
    s = ctx["stats"]
    b = s["busiest"]
    parts = [f"**{s['total']} contributions**", f"{s['active_days']} active days", f"{s['streak']}-day longest streak"]
    if b:
        parts.append(f"busiest day {fmt_day(b['date'])} — {b['count']} contributions")
    parts.append(f"{s['days']} days tracked")
    return " · ".join(parts) + "."


def sd_flow_lines(prof: dict) -> list[str]:
    return [f"- **{f['label']}** — {f['text']}" for f in prof["system_design"]["flow"]]


def sd_doctrine_lines(prof: dict) -> list[str]:
    return [f"{i + 1}. **{it['title']}** — {it['text']}" for i, it in enumerate(prof["system_design"]["doctrine"])]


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
    repo = ctx["repo"]
    teasers = prof["teasers"]
    alt = {n: alt_for(n, prof, ctx) for n in ORDER}
    mail = f"mailto:{prof['email']}?subject=Signal%20from%20GitHub"
    gh_url = f"https://github.com/{prof['github']}"
    repo_url = repo.get("html_url") or f"https://github.com/{prof['github']}/{feat['repo']}"
    b = ctx["stats"]["busiest"]

    dossier = "\n\n".join(f"**{d['kicker']}** {d['text']}" for d in prof["dossier"])
    t_rag, t_agents = teasers[0], teasers[1]
    teaser_bits = "\n".join(
        f"- **ISSUE #{t['issue']} · {t['title']}** *({t.get('status', 'IN DEVELOPMENT').lower()})* — {t['subtitle']}"
        for t in teasers
    )
    feat_bullets = "\n".join(f"- {x}" for x in feat["bullets"])
    sd = prof["system_design"]
    sd_flow_md = "\n".join(sd_flow_lines(prof))
    sd_doctrine_md = "\n".join(sd_doctrine_lines(prof))
    stack_md = "\n".join(stack_lines(prof))
    bugle_md = "\n".join(bugle_bullets(ctx))
    city_remark = (
        "One tower per week, every lit window is a contribution — "
        + ("a quiet year that turned into a sprint." if b and b["count"] >= 10 else "a year in the making.")
        + f" Watch the live graph on [my GitHub profile]({gh_url})."
    )

    return f"""<!-- ═══════════════════════════════════════════════════════════════════════
     TWINION16 · SPIDER-VERSE PROFILE · ISSUE #00 — THE ORIGIN
     Generated from profile.yml + live GitHub data by scripts/build.py.
     No screenshots, no Canva — hand-coded SVG and real text.
     With great power comes great version control.
     ═══════════════════════════════════════════════════════════════════════ -->

<div align="center">
{pic("hero", alt["hero"], tag)}
</div>

<div align="center">

**`{prof['tagline']}`**

{intro_md(prof, ctx)}

{links_md(prof)}

</div>

<div align="center">
{pic("divider", alt["divider"], tag)}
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

### 🧪 NEXT ARC — IN THE LAB

<div align="center">
{pic("teaser-rag", alt["teaser-rag"], tag)} &nbsp; {pic("teaser-agents", alt["teaser-agents"], tag)}
</div>

{teaser_bits}

> *Covers shown are in-development teasers — no fake launches and no inflated numbers. When they ship, they get a real Issue #{feat['issue']}-style cover.*

## ◆ SYSTEMS LAB — BLUEPRINTS & TRADE-OFFS

<div align="center">
{pic("blueprint", alt["blueprint"], tag)}
</div>

{sd['lead']}

{sd_flow_md}

<div align="center">
{pic("doctrine", alt["doctrine"], tag)}
</div>

{sd_doctrine_md}

<sub>🧭 The blueprint is the reference path; every project I ship gets its own ADRs, trade-offs and evals.</sub>

## ◆ WEB ARSENAL — TOOLS OF THE TRADE

<div align="center">
{pic("arsenal", alt["arsenal"], tag)}
</div>

{stack_md}

## ◆ THE CITY NEVER SLEEPS — CONTRIBUTION SKYLINE

<div align="center">
{pic("city", alt["city"], tag)}
</div>

{city_line(ctx)} {city_remark}

## ◆ THE DAILY BUGLE — LIVE FROM GITHUB

<div align="center">
{pic("bugle", alt["bugle"], tag)}
</div>

{bugle_md}

<sub>🗞️ Wire refreshed automatically every day by GitHub Actions · last build {ctx['built_at']} · <a href="{gh_url}/{prof['github']}/actions">see the press room</a></sub>

## ◆ SEND A SIGNAL — LET'S BUILD

<div align="center">

### Got a hard system to design, a RAG pipeline to ship, or a role to fill?

**Let's build it together.**

[**✉ {prof['email']}**]({mail}) &nbsp;·&nbsp; [**GITHUB · @{prof['handle']}**]({gh_url}) &nbsp;·&nbsp; [**MULTILINK**]({repo_url})

</div>

<div align="center">
{pic("divider", alt["divider"], tag)}
{pic("footer", alt["footer"], tag)}
</div>

<sub>Fonts: Bangers, Dela Gothic One, Space Grotesk, JetBrains Mono (SIL OFL) · icons: Simple Icons (CC0) · artwork: hand-coded SVG, embedded as subsets.</sub>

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
    repo = ctx["repo"]
    repo_url = repo.get("html_url") or f"https://github.com/{prof['github']}/{feat['repo']}"
    alt = {n: alt_for(n, prof, ctx) for n in ORDER}
    mail = f"mailto:{prof['email']}?subject=Signal%20from%20GitHub"
    gh_url = f"https://github.com/{prof['github']}"
    teasers = prof["teasers"]
    dossier_html = "\n".join(f"<p><strong>{html.escape(d['kicker'])}</strong> {html.escape(d['text'])}</p>" for d in prof["dossier"])
    feat_bullets = "\n".join(f"<li>{html.escape(x)}</li>" for x in feat["bullets"])
    teaser_lis = "\n".join(
        f"<li><strong>ISSUE #{t['issue']} · {html.escape(t['title'])}</strong> <em>({t.get('status', 'IN DEVELOPMENT').lower()})</em> — {html.escape(t['subtitle'])}</li>"
        for t in teasers
    )
    stack_lis = "\n".join(f"<li>{ln[2:].replace('**', '').replace('*', '')}</li>" for ln in stack_lines(prof))
    sd = prof["system_design"]
    sd_flow_html = "\n".join(
        f"<li><strong>{html.escape(f['label'])}</strong> — {html.escape(f['text'])}</li>" for f in sd["flow"]
    )
    sd_doctrine_html = "\n".join(
        f"<li><strong>{html.escape(it['title'])}</strong> — {html.escape(it['text'])}</li>" for it in sd["doctrine"]
    )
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
    city_remark = ("One tower per week, every lit window is a contribution — "
                   + ("a quiet year that turned into a sprint." if ctx["stats"]["busiest"] and ctx["stats"]["busiest"]["count"] >= 10 else "a year in the making.")
                   + f' Watch the live graph on <a href="{gh_url}">my GitHub profile</a>.')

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
{p("hero")}
</div>

<div class="center">
<p><strong><code>{html.escape(prof['tagline'])}</code></strong></p>
<p>{html.escape(intro_md(prof, ctx)).replace('**', '')}</p>
<p><a href="{mail}"><strong>✉ EMAIL</strong></a> &nbsp;·&nbsp; <a href="{gh_url}"><strong>GITHUB · @{prof['handle']}</strong></a> &nbsp;·&nbsp; <a href="{repo_url}"><strong>MULTILINK</strong></a></p>
</div>

<div class="center">
{p("divider")}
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

<h3>🧪 NEXT ARC — IN THE LAB</h3>
<div class="center">
{p("teaser-rag")} &nbsp; {p("teaser-agents")}
</div>
<ul>
{teaser_lis}
</ul>
<blockquote><p><em>Covers shown are in-development teasers — no fake launches and no inflated numbers. When they ship, they get a real Issue #{feat['issue']}-style cover.</em></p></blockquote>

<h2>◆ SYSTEMS LAB — BLUEPRINTS &amp; TRADE-OFFS</h2>
<div class="center">
{p("blueprint")}
</div>
<p>{html.escape(sd['lead'])}</p>
<ul>
{sd_flow_html}
</ul>
<div class="center">
{p("doctrine")}
</div>
<ol>
{sd_doctrine_html}
</ol>
<p><sub>🧭 The blueprint is the reference path; every project I ship gets its own ADRs, trade-offs and evals.</sub></p>

<h2>◆ WEB ARSENAL — TOOLS OF THE TRADE</h2>
<div class="center">
{p("arsenal")}
</div>
<ul>
{stack_lis}
</ul>

<h2>◆ THE CITY NEVER SLEEPS — CONTRIBUTION SKYLINE</h2>
<div class="center">
{p("city")}
</div>
<p>{html.escape(city_line(ctx)).replace('**', '')} {city_remark}</p>

<h2>◆ THE DAILY BUGLE — LIVE FROM GITHUB</h2>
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
<p><a href="{mail}"><strong>✉ {html.escape(prof['email'])}</strong></a> &nbsp;·&nbsp; <a href="{gh_url}"><strong>GITHUB · @{prof['handle']}</strong></a> &nbsp;·&nbsp; <a href="{repo_url}"><strong>MULTILINK</strong></a></p>
</div>

<div class="center">
{p("divider")}
{p("footer")}
</div>

<p><sub>Fonts: Bangers, Dela Gothic One, Space Grotesk, JetBrains Mono (SIL OFL) · icons: Simple Icons (CC0) · artwork: hand-coded SVG, embedded as subsets.</sub></p>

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
    print("background: hero · radar · cover · teasers · blueprint · doctrine · arsenal · city · bugle · divider · footer")


if __name__ == "__main__":
    main()
