# Building & editing the profile

Everything on the profile page is generated: hand-coded SVG scenes, real markdown
text, and live numbers pulled from GitHub. Nothing is a screenshot, and no
binary art is committed (only the fonts and a few CC0 icon paths that the build
subsets into the SVGs).

```
profile.yml          ← you edit this (copy, stack, links)
data/*.json          ← fetched by scripts/fetch_data.py (live numbers)
scripts/             ← scene builders + orchestrator
assets/{light,dark}  ← generated: 12 scenes × 2 themes × {animated, still} = 48 SVGs
README.md            ← generated
preview/index.html   ← generated local preview with GitHub-ish styling
```

## Quick start

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt

python scripts/fetch_data.py   # refresh data/github.json + data/contributions.json
python scripts/build.py        # rebuild 48 SVGs, README.md and preview/index.html
python scripts/selftest.py     # XML validity, animation contracts, links, weight budget
```

`fetch_data.py` uses `GITHUB_TOKEN` / `GH_TOKEN` if set, otherwise
`gh auth token`, otherwise anonymous access. A failure never crashes a build —
it keeps the previous `data/*.json` and prints a warning.

## Editing the copy

Open `profile.yml` and change any of:

| key | where it appears |
| --- | --- |
| `name`, `tagline`, `positioning` | hero masthead + radar intro |
| `one_liner`, `email`, `handle`, `github` | intro paragraph, contact links, footer chips |
| `now[]` | "ON THE RADAR" strip (3 items: label, text, accent) |
| `dossier[]` | the collapsible "UNMASK THE DOSSIER" details block |
| `featured` | ISSUE #01 cover, heading, bullets, stats line |
| `teasers[]` | ISSUE #02 / #03 "IN THE LAB" teaser covers + README lines |
| `system_design.lead` | SYSTEMS LAB intro paragraph |
| `system_design.flow[]` | README bullets for the blueprint bands (`label`, `text`) |
| `system_design.doctrine[]` (6) | DESIGN DOCTRINE cards + README list (`title`, `text`, `icon`) |
| `system_design.notes` | single line in the blueprint's NOTES strip |
| `stack[]` (10) | LOADOUT cards + the two README homonym lines (`group: systems \| ai`) |
| `footer_line`, `footer_note` | footer caption card |

The SYSTEMS LAB section pairs two builders in `scripts/scene_system.py`:
`build_blueprint` (1150×620 — four bands EDGE / CONTROL / DATA / LEARN with
animated wire pulses, a rotating orchestrator loop and labelled retrieve /
context wires) and `build_doctrine` (1150×376 — six design-rule cards). Icons
for the doctrine cards are local (`target`, `math`, `trade`, `fail`, `pulse`,
`core`); the System Design and Distributed Systems stack cards use the custom
`arch` and `mesh` glyphs in `scripts/icons.py`.

Then run `python scripts/build.py && python scripts/selftest.py`.

The daily numbers (latest commit, stars/forks, contribution counts, streaks,
busiest day, month marks) are **not** in `profile.yml` — they come from
`data/*.json` via `scripts/build_meta.py` and are recomputed on every build.

## Previewing

- **In a browser:** open `preview/index.html` (double-click; no server needed).
  It follows your OS light/dark preference and uses `prefers-reduced-motion`.
- **As screenshots** (Playwright + your installed Chrome):

  ```powershell
  python scripts/shot.py preview/index.html preview-light.png --w 1000 --full --wait 2500 --scheme light
  python scripts/shot.py preview/index.html preview-dark.png  --w 1000 --full --wait 2500 --scheme dark
  python scripts/shot.py preview/index.html preview-still.png --w 1000 --full --scheme dark --reduce
  python scripts/shot.py preview/index.html preview-mobile.png --w 390 --full --scheme dark
  ```

- **A single scene** at a point in time (filmstrip):

  ```powershell
  python scripts/frames.py assets/light/bugle.svg bugle-frames.png --times 1,4 --w 1150
  ```

- **Fast per-scene iteration:** each `scripts/scene_*.py` has a `__main__`
  block that writes `preview/_*.svg` + `preview/_*.html` contact sheets
  (e.g. `python scripts/scene_web.py`, then screenshot `preview/_web.html`).

## How README uses the assets

Each graphic is a `<picture>` with four candidates:

```html
<source media="(prefers-color-scheme: dark) and (prefers-reduced-motion: reduce)" srcset="assets/dark/hero-still.svg?v=YYYYMMDD">
<source media="(prefers-color-scheme: dark)" srcset="assets/dark/hero.svg?v=YYYYMMDD">
<source media="(prefers-reduced-motion: reduce)" srcset="assets/light/hero-still.svg?v=YYYYMMDD">
<img src="assets/light/hero.svg?v=YYYYMMDD" alt="…" width="1150" height="500">
```

- Light mode = classic red-and-blue suit; dark mode = symbiote black suit.
- `*-still.svg` contains **no** SMIL or CSS animation (enforced by `selftest.py`).
- `?v=YYYYMMDD` is a cache-buster set to the build date. The local preview drops
  it because Chrome rejects query strings on `file://` URLs.
- Real markdown text mirrors every graphic (intro, bullets, dossier, stack,
  city stats, Bugle headlines) for accessibility, SEO and mobile readers.

Scene sizes: hero 1150×500 · radar 1150×128 · cover 1150×540 · teasers 392×210 ·
blueprint 1150×620 · doctrine 1150×376 · arsenal 1150×470 · city 1150×470 ·
bugle 1150×208 · divider 1150×46 · footer 1150×340.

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

1. Add the copy to `profile.yml` (reuse `featured` for a second project or add a
   key).
2. Copy `build_cover` in `scripts/scene_work.py` (or write a new builder that
   accepts `theme, project, still`).
3. Register it in `scripts/build.py` (`DIMS`, `ORDER`, `README_ASSETS`,
   `build_svg`, `alt_for`) and in `scripts/selftest.py`'s expectations
   (`13 <picture> blocks`, `7 sections`, etc.).
4. Rebuild + selftest. When RAG Engine or Agents ships, swap their teaser for a
   proper Issue cover and drop the "IN THE LAB" note.

## QA & housekeeping

- `selftest.py` checks: 48 SVGs parse, sizes/viewBox, `<title>`/`<desc>`,
  `role="img"`, no external href/src, no `<script>`, no `<image>`, still
  variants are motion-free, animated variants aren't, README picture blocks and
  their files resolve, links exist, weight budget (≤1600 KB disk, ≤450 KB/view).
- `preview/_*`, `refs/`, `__pycache__` are git-ignored scratch areas.
- Fonts (Bangers, Dela Gothic One, Space Grotesk, JetBrains Mono — SIL OFL) and
  icons (Simple Icons — CC0) are credited in the README footer; subsets are
  embedded as WOFF2 base64 inside the SVGs, so GitHub camo needs no external
  requests.
- Theme tokens (paper, ink, red/blue/cyan/yellow/magenta, halftone) live in
  `THEMES` in `scripts/svgkit.py`; edit once, every scene follows.
