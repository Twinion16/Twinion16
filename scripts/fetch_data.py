"""Fetch live GitHub data for Twinion16's profile.

Writes:
  data/github.json        - user, repos, latest commits, recent events
  data/contributions.json - 53-week contribution calendar scraped from GitHub

Uses `gh auth token` when available, otherwise falls back to anonymous access.
Never raises on a partial failure: falls back to the existing data/*.json.
"""
from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import html as html_lib
from datetime import datetime, timezone
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
USER = "Twinion16"
FEATURED = ["MultiLink"]

UA = {"User-Agent": "Twinion16-profile-builder", "Accept": "application/vnd.github+json"}


def get_token() -> str | None:
    tok = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if tok:
        return tok
    try:
        out = subprocess.run(["gh", "auth", "token"], capture_output=True, text=True, timeout=10)
        if out.returncode == 0 and out.stdout.strip():
            return out.stdout.strip()
    except Exception:
        pass
    return None


def api(path: str, token: str | None):
    headers = dict(UA)
    if token:
        headers["Authorization"] = f"Bearer {token}"
    r = requests.get(f"https://api.github.com{path}", headers=headers, timeout=25)
    r.raise_for_status()
    return r.json()


def scrape_contributions() -> dict:
    r = requests.get(
        f"https://github.com/users/{USER}/contributions",
        headers={"User-Agent": "Mozilla/5.0", "Accept": "text/html"},
        timeout=25,
    )
    r.raise_for_status()
    page = r.text

    m = re.search(r'<h2[^>]*>\s*([\d,]+)\s*\n?\s*contributions', page)
    total = int(m.group(1).replace(",", "")) if m else 0

    tips: dict[str, int] = {}
    for tid, tip in re.findall(r'<tool-tip[^>]*\bfor="([^"]+)"[^>]*>(.*?)</tool-tip>', page, re.S):
        txt = html_lib.unescape(re.sub(r"<[^>]+>", "", tip)).strip()
        cm = re.match(r"([\d,]+)\s+contribution", txt)
        tips[tid] = int(cm.group(1).replace(",", "")) if cm else 0

    days: dict[str, dict] = {}
    for tag in re.findall(r"<td\b[^>]*>", page):
        dm = re.search(r'data-date="(\d{4}-\d{2}-\d{2})"', tag)
        if not dm:
            continue
        lm = re.search(r'data-level="(\d)"', tag)
        im = re.search(r'\bid="([^"]+)"', tag)
        days[dm.group(1)] = {
            "count": tips.get(im.group(1), 0) if im else 0,
            "level": int(lm.group(1)) if lm else 0,
        }

    ordered = [{"date": d, **days[d]} for d in sorted(days)]
    return {
        "total": total,
        "from": ordered[0]["date"] if ordered else None,
        "to": ordered[-1]["date"] if ordered else None,
        "days": ordered,
        "fetched_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    }


def main() -> None:
    DATA.mkdir(exist_ok=True)
    token = get_token()
    warnings: list[str] = []

    gh_path = DATA / "github.json"
    gh = json.loads(gh_path.read_text(encoding="utf-8")) if gh_path.exists() else {}
    try:
        user = api(f"/users/{USER}", token)
        repos_raw = api(f"/users/{USER}/repos?per_page=100&sort=pushed", token)
        repos = []
        for r in repos_raw:
            if r.get("fork"):
                continue
            repos.append(
                {
                    "name": r["name"],
                    "full_name": r["full_name"],
                    "description": r.get("description"),
                    "html_url": r["html_url"],
                    "homepage": r.get("homepage"),
                    "language": r.get("language"),
                    "stars": r.get("stargazers_count", 0),
                    "forks": r.get("forks_count", 0),
                    "open_issues": r.get("open_issues_count", 0),
                    "size_kb": r.get("size", 0),
                    "topics": r.get("topics", []),
                    "created_at": r.get("created_at"),
                    "pushed_at": r.get("pushed_at"),
                    "updated_at": r.get("updated_at"),
                    "private": r.get("private", False),
                }
            )
        commits = {}
        for name in FEATURED:
            try:
                c = api(f"/repos/{USER}/{name}/commits?per_page=5", token)
                commits[name] = [
                    {
                        "sha": x["sha"][:7],
                        "message": x["commit"]["message"].split("\n")[0],
                        "date": x["commit"]["committer"]["date"],
                    }
                    for x in c
                ]
            except Exception as e:  # noqa: BLE001
                warnings.append(f"commits {name}: {e}")
        events_raw = api(f"/users/{USER}/events/public?per_page=60", token)
        events = []
        for e in events_raw:
            item = {
                "type": e["type"],
                "repo": e["repo"]["name"],
                "created_at": e["created_at"],
                "payload": {},
            }
            p = e.get("payload", {})
            if e["type"] == "PushEvent":
                item["payload"] = {"size": p.get("size", 0), "ref": p.get("ref", "")}
            elif e["type"] == "PullRequestEvent":
                pr = p.get("pull_request", {})
                item["payload"] = {"action": p.get("action"), "number": p.get("number"), "title": pr.get("title")}
            elif e["type"] == "CreateEvent":
                item["payload"] = {"ref_type": p.get("ref_type"), "ref": p.get("ref")}
            elif e["type"] == "ReleaseEvent":
                item["payload"] = {"tag": p.get("release", {}).get("tag_name")}
            events.append(item)
        gh = {
            "user": {
                "login": user["login"],
                "name": user.get("name"),
                "bio": user.get("bio"),
                "followers": user["followers"],
                "following": user["following"],
                "public_repos": user["public_repos"],
                "created_at": user["created_at"],
                "avatar_url": user.get("avatar_url"),
            },
            "repos": repos,
            "commits": commits,
            "events": events,
            "fetched_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        }
        gh_path.write_text(json.dumps(gh, indent=2, ensure_ascii=False), encoding="utf-8")
    except Exception as e:  # noqa: BLE001
        warnings.append(f"github api: {e}")

    contrib_path = DATA / "contributions.json"
    try:
        contrib = scrape_contributions()
        contrib_path.write_text(json.dumps(contrib, indent=1), encoding="utf-8")
    except Exception as e:  # noqa: BLE001
        warnings.append(f"contributions: {e}")

    for w in warnings:
        print("[warn]", w, file=sys.stderr)
    if gh_path.exists():
        g = json.loads(gh_path.read_text(encoding="utf-8"))
        print("repos:", [(r["name"], r["language"], r["stars"]) for r in g.get("repos", [])])
    if contrib_path.exists():
        c = json.loads(contrib_path.read_text(encoding="utf-8"))
        active = [d for d in c["days"] if d["count"] > 0]
        print("contributions:", c["total"], "| days:", len(c["days"]), "| active:", len(active),
              "| busiest:", max(active, key=lambda d: d["count"]) if active else None)


if __name__ == "__main__":
    main()
