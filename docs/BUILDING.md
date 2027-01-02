# Building & editing the profile

Everything on the profile page is generated: hand-coded SVG scenes, real markdown
text, and live numbers pulled from GitHub. Nothing is a screenshot, and no
binary art is committed (only the fonts and a few CC0 icon paths that the build
subsets into the SVGs).

```
profile.yml          ← you edit this (copy, stack, links)
data/*.json          ← fetched by scripts/fetch_data.py (live numbers)
scripts/             ← scene builders + orchestrator
assets/{light,dark}  ← generated: 11 scenes × 2 themes × {animated, still} = 44 SVGs
README.md            ← generated
preview/index.html   ← generated local preview with GitHub-ish styling
```

The current design is the v2 **"Director's Cut"** (tag `v1-systems-lab` keeps the
previous 12-scene, 1150 px layout for rollback: `git reset --hard v1-systems-lab`).
Every v2 scene is drawn natively at **864 px wide**, so it lands ~1:1 in GitHub's
README column (846 px at a 1440 px viewport) instead of being scaled down.

## Quick start

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt

python scripts/fetch_data.py   # refresh data/github.json + data/contributions.json
python scripts/build.py        # rebuild 44 SVGs, README.md and preview/index.html
python scripts/selftest.py     # XML validity, animation contracts, links, weight budget
```

`fetch_data.py` uses `GITHUB_TOKEN` / `GH_TOKEN` if set, otherwise
`gh auth token`, otherwise anonymous access. A failure never crashes a build —
it keeps the previous `data/*.json` and prints a warning.

## The v2 scene builders

| script | scenes (all 864 px wide) |
| --- | --- |
| `scripts/scene_masthead.py` | `build_masthead` 864×420 (giant Anton name, swinging hero, THWIP! burst, barcode) · `build_radar` 864×106 (NOW strip, 3 items) |
| `scripts/scene_work2.py` | `build_cover` 864×428 (ISSUE #01 MultiLink cover) · `build_cover2` 864×428 (ISSUE #02 PastePigeon cover) · `build_bench` 864×98 (NEXT ARC strip: ISSUE #03 / #04) |
| `scripts/scene_system2.py` | `build_blueprint` 864×560 (four bands EDGE / CONTROL / DATA / LEARN, labelled retrieve / context wires) · `build_doctrine` 864×360 (six rule cards) |
| `scripts/scene_web2.py` | `build_arsenal2` 864×390 (5×2 LOADOUT cards) · `build_city2` 864×372 (contribution skyline, one tower per week) |
| `scripts/scene_misc2.py` | `build_bugle2` 864×176 (live headlines + ticker) · `build_footer2` 864×300 (sunset footer) |

The v1 builders (`scene_hero.py`, `scene_work.py`, `scene_system.py`,
`scene_web.py`, `scene_misc.py`) stay in the repo as reference for the archived
layout; `scene_hero.py` is still imported for the shared `swing_figure`,
`skyline` and helper shapes. `build_arsenal2`, `build_city2`, `build_bugle2` and
`build_footer2` keep their `2` suffix so they never collide with the v1 names.

Motion: `scene_masthead` (SMIL swing, CSS pop/twinkle), `scene_work2` (SMIL flow
dots + CSS spin/blink; cover2 adds `<animateMotion>` packets along the Noise XX
wires), `scene_system2` (SMIL wire pulses, additive spinner,
CSS `dIn`/`bpBlink`), `scene_web2` (CSS `cardIn`/`bpBlink`; SMIL searchlight,
stars, beacon + additive bobbing spider), `scene_misc2` (CSS ticker, twinkle,
glow; additive SMIL hero swing).

## Editing the copy

Open `profile.yml` and change any of:

| key | where it appears |
| --- | --- |
| `name`, `tagline`, `positioning` | masthead (giant name, ribbon, positioning line) |
| `one_liner`, `email`, `handle`, `github` | radar intro, contact links, footer chips |
| `now[]` | radar NOW strip + its alt text (3 items: label, text, accent) |
| `dossier[]` | the collapsible "UNMASK THE DOSSIER" details block |
| `featured` | ISSUE #01 MultiLink cover (`bullets`, `stats_line`, `stats_note`, `issue`, `title`, `tagline`) + README heading |
| `featured2` | ISSUE #02 PastePigeon cover (same keys as `featured`) + README heading |
| `teasers[]` | ISSUE #03 / #04 bench strip (`issue`, `title`, `line`, `subtitle`) |
| `system_design.lead` | SYSTEMS LAB intro paragraph |
| `system_design.flow[]` | README bullets for the blueprint bands (`label`, `text`) |
| `system_design.doctrine[]` (6) | DESIGN DOCTRINE cards + README one-breath line (`title`, `text`, `icon`) |
| `system_design.notes` | single line in the blueprint's NOTES strip |
| `stack[]` (10) | LOADOUT cards + the two README homonym lines (`group: systems \| ai`) |
| `footer_line`, `footer_note` | footer caption card |

Icons for the doctrine cards are local (`target`, `math`, `trade`, `fail`,
`pulse`, `core`); the System Design and Distributed Systems stack cards use the
custom `arch` and `mesh` glyphs in `scripts/icons.py`.

Then run `python scripts/build.py && python scripts/selftest.py`.

The daily numbers (latest commit, stars/forks, contribution counts, streaks,
busiest day, month marks) are **not** in `profile.yml` — they come from
`data/*.json` via `scripts/build_meta.py` and are recomputed on every build.
Long commit subjects are compacted for the Bugle headline by `short_commit()`
in `scripts/build.py`; the ticker keeps the full message.

## Previewing

- **In a browser:** open `preview/index.html` (double-click; no server needed).
  It follows your OS light/dark preference and uses `prefers-reduced-motion`.
- **As screenshots** (Playwright + your installed Chrome):

  ```powershell
  python scripts/shot.py preview/index.html preview-light.png --w 1440 --full --wait 2500 --scheme light
  python scripts/shot.py preview/index.html preview-dark.png  --w 1440 --full --wait 2500 --scheme dark
  python scripts/shot.py preview/index.html preview-still.png --w 1440 --full --scheme dark --reduce
  python scripts/shot.py preview/index.html preview-mobile.png --w 390 --full --scheme light
  ```

- **A single scene** at a point in time (filmstrip):

  ```powershell
  python scripts/frames.py assets/light/bugle.svg bugle-frames.png --times 1,4 --w 864
  ```

- **Fast per-scene iteration:** each `scripts/scene_*.py` has a `__main__`
  block that writes `preview/_*.svg` + `preview/_*.html` contact sheets
  (`_mh.html`, `_work2.html`, `_sys2.html`, `_web2.html`, `_misc2.html`).

## How README uses the assets

Each graphic is a `<picture>` with four candidates:

```html
<source media="(prefers-color-scheme: dark) and (prefers-reduced-motion: reduce)" srcset="assets/dark/masthead-still.svg?v=YYYYMMDD">
<source media="(prefers-color-scheme: dark)" srcset="assets/dark/masthead.svg?v=YYYYMMDD">
<source media="(prefers-reduced-motion: reduce)" srcset="assets/light/masthead-still.svg?v=YYYYMMDD">
<img src="assets/light/masthead.svg?v=YYYYMMDD" alt="…" width="864" height="420">
```

- Light mode = classic red-and-blue suit; dark mode = symbiote black suit.
- `*-still.svg` contains **no** SMIL or CSS animation (enforced by `selftest.py`).
- `?v=YYYYMMDD` is a cache-buster set to the build date. The local preview drops
  it because Chrome rejects query strings on `file://` URLs.
- Real markdown text mirrors every graphic (intro, bullets, dossier, stack,
  city stats, Bugle headlines) for accessibility, SEO and mobile readers.

Scene sizes: masthead 864×420 · radar 864×106 · cover 864×428 · cover2 864×428 ·
bench 864×98 · blueprint 864×560 · doctrine 864×360 · arsenal 864×390 ·
city 864×372 · bugle 864×176 · footer 864×300.

Selected work shows two full covers — ISSUE #01 MultiLink and ISSUE #02
PastePigeon — each followed by its real markdown heading, bullets and source
link, then the NEXT ARC bench strip for the in-development teasers (#03 RAG
Engine, #04 Agents). The ticker carries a live wire line for both repos.

README sections (6): `THE ORIGIN`, `SELECTED WORK`, `SYSTEMS LAB`, `WEB ARSENAL`,
`LIVE FROM GITHUB`, `SEND A SIGNAL` — each headed `## ◆ …`.

## The daily refresh

`.github/workflows/refresh.yml` runs at 06:17 UTC and on pushes touching
`profile.yml`, `scripts/**`, `requirements.txt` or the workflow itself:

1. `pip install -r requirements.txt`
2. `python scripts/fetch_data.py` (with `GITHUB_TOKEN`)
3. `python scripts/build.py`
4. `python scripts/selftest.py`
5. commit + push any changes as `github-actions[bot]`

It uses the default `GITHUB_TOKEN` with `contents: write`; pushes made with that
token do not re-trigger workflows, and the push path filter excludes `assets/**`,
`data/**` and `README.md`, so there is no commit loop. If the built-in token
cannot push, add a fine-grained PAT as an Actions secret and use it for checkout.

## Adding a real project cover

PastePigeon (ISSUE #02) was added exactly this way: a `featured2` block in
`profile.yml`, `build_cover2` in `scripts/scene_work2.py`, then registration in
`scripts/build.py`. For a third project:

1. Add the copy to `profile.yml` (e.g. a `featured3` block with `repo`,
   `issue`, `title`, `tagline`, `bullets`, `stats_line`, `stats_note`).
2. Copy `build_cover` (or `build_cover2`) in `scripts/scene_work2.py`, or write
   a new builder that accepts `theme, project, still` and returns `d.finish(...)`.
3. Register it in `scripts/build.py`: `DIMS`, `ORDER` / `README_ASSETS`,
   `make_context` (project + `find_repo` + ticker line), `alt_for`, `build_svg`,
   `render_readme` and `render_preview` (cover `<picture>`, heading, bullets,
   source link). Add the scene to `EXPECT_CSS` / `EXPECT_SMIL` in
   `scripts/selftest.py` and a link check; picture counts follow `ORDER`.
4. Rebuild + selftest. `featured2.stats_note` and the cover captions are a
   snapshot date — refresh them when the repo ships a new release. When RAG
   Engine or Agents ships, swap their bench line for a proper Issue cover and
   drop the "in the lab" note.

## QA & housekeeping

- `selftest.py` checks: 44 SVGs parse, sizes/viewBox (all 864 wide), `<title>`/`<desc>`,
  `role="img"`, no external href/src, no `<script>`, no `<image>`, still
  variants are motion-free, animated variants aren't, expected CSS/SMIL motion
  per scene, SMIL safety (any `animateTransform` on a `<g transform>` must be
  `additive="sum"` so it never teleports its element), retired v1 assets are
  gone, README picture blocks and their files resolve, only profile links
  (GitHub `Twinion16`, MultiLink, PastePigeon, mailto), PastePigeon Issue #02
  heading/tagline, bench numbering #03 / #04, weight budget (≤1600 KB disk,
  ≤450 KB/view).
- `preview/_*`, `refs/`, `__pycache__` are git-ignored scratch areas.
- Fonts (Anton, Bangers, Space Grotesk, JetBrains Mono — SIL OFL) and icons
  (Simple Icons — CC0) are credited in the README footer; subsets are embedded
  as WOFF2 base64 inside the SVGs, so GitHub camo needs no external requests.
  (Dela Gothic One is still registered in `scripts/fonts.py` for the archived v1
  hero builder, but no v2 scene embeds it.)
- Theme tokens (paper, ink, red/blue/cyan/yellow/magenta, halftone) live in
  `THEMES` in `scripts/svgkit.py`; edit once, every scene follows.
