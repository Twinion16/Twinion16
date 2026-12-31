"""Profile config + live-data statistics shared by every scene and build.py."""
from __future__ import annotations

import json
from datetime import date, datetime, timedelta
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"


def load_profile() -> dict:
    p = ROOT / "profile.yml"
    return yaml.safe_load(p.read_text(encoding="utf-8"))


def load_data() -> tuple[dict, dict]:
    gh = json.loads((DATA / "github.json").read_text(encoding="utf-8"))
    contrib = json.loads((DATA / "contributions.json").read_text(encoding="utf-8"))
    return gh, contrib


def find_repo(gh: dict, name: str) -> dict:
    for r in gh.get("repos", []):
        if r["name"].lower() == name.lower():
            return r
    return {
        "name": name, "html_url": f"https://github.com/Twinion16/{name}", "description": "",
        "language": None, "stars": 0, "forks": 0, "pushed_at": None, "size_kb": 0,
    }


def sample_project() -> dict:
    """Static sample of the MultiLink cover copy (used by scene_work.py preview)."""
    prof = load_profile()
    f = prof["featured"]
    return {
        "issue": f["issue"], "title": f["title"], "tagline": f["tagline"],
        "bullets": f["bullets"], "stats_line": f["stats_line"],
    }


# ---------------------------------------------------------------------------
# Contribution statistics
# ---------------------------------------------------------------------------

def compute_stats(contrib: dict) -> dict:
    days = contrib.get("days", [])
    counts = [d["count"] for d in days]
    active = [d for d in days if d["count"] > 0]
    total = contrib.get("total") or sum(counts)
    busiest = max(active, key=lambda d: (d["count"], d["date"])) if active else None

    # longest streak of consecutive active days
    best_len, best_range = 0, None
    cur_len, cur_start = 0, None
    prev_d: date | None = None
    for d in days:
        dd = date.fromisoformat(d["date"])
        if d["count"] > 0:
            if prev_d is not None and (dd - prev_d).days == 1 and cur_len > 0:
                cur_len += 1
            else:
                cur_len, cur_start = 1, dd
            if cur_len > best_len:
                best_len, best_range = cur_len, (cur_start, dd)
        else:
            cur_len = 0
        prev_d = dd

    # current streak: active days ending on the last day of the calendar
    cur_streak, cur_streak_start = 0, None
    if days:
        i = len(days) - 1
        end = date.fromisoformat(days[-1]["date"])
        cur_streak_start = end
        while i >= 0 and days[i]["count"] > 0:
            cur_streak += 1
            cur_streak_start = date.fromisoformat(days[i]["date"])
            i -= 1

    # 53 week columns, Sunday-start aligned like GitHub's graph
    weeks: list[dict] = []
    month_marks: list[tuple[int, str]] = []
    if days:
        first = date.fromisoformat(days[0]["date"])
        grid_start = first - timedelta(days=(first.weekday() + 1) % 7)
        for d in days:
            dd = date.fromisoformat(d["date"])
            wi = (dd - grid_start).days // 7
            while len(weeks) <= wi:
                weeks.append({"i": len(weeks), "count": 0, "days": [], "top": 0, "lit": []})
            w = weeks[wi]
            w["count"] += d["count"]
            w["days"].append(d)
            w["top"] = max(w["top"], d["count"])
            if d["count"] > 0:
                w["lit"].append(d["count"])
        # one label per calendar month; drop the first partial month if the next
        # month starts in the same week column (no overlapping labels)
        cands: list[tuple[int, date]] = []
        seen_months = set()
        for d in days:
            dd = date.fromisoformat(d["date"])
            if (dd.year, dd.month) not in seen_months:
                seen_months.add((dd.year, dd.month))
                cands.append(((dd - grid_start).days // 7, dd))
        for wi, dd in cands:
            if month_marks and wi - month_marks[-1][0] < 3:
                month_marks[-1] = (wi, dd.strftime("%b").upper())
            else:
                month_marks.append((wi, dd.strftime("%b").upper()))

    # public events by type
    ev_breakdown: dict[str, int] = {}

    return {
        "total": total,
        "days": len(days),
        "active_days": len(active),
        "busiest": busiest,
        "streak": best_len,
        "streak_range": best_range,
        "cur_streak": cur_streak,
        "weeks": weeks,
        "month_marks": month_marks,
        "first": days[0]["date"] if days else None,
        "last": days[-1]["date"] if days else None,
        "fetched_at": contrib.get("fetched_at"),
    }


def fmt_day(iso: str | None, with_year: bool = True) -> str:
    if not iso:
        return "—"
    d = date.fromisoformat(iso[:10])
    return f"{d.strftime('%b')} {d.day}" + (f", {d.year}" if with_year else "")


def fmt_month_year(iso: str | None) -> str:
    if not iso:
        return "—"
    d = date.fromisoformat(iso[:10])
    return d.strftime("%b %Y").upper()


def short_sha(sha: str) -> str:
    return sha[:7]


def headline_stats_line(stats: dict) -> str:
    b = stats["busiest"]
    parts = [
        f"{stats['total']} CONTRIBUTIONS",
        f"{stats['active_days']} ACTIVE DAYS",
        f"{stats['streak']}-DAY STREAK",
    ]
    if b:
        parts.append(f"BUSIEST DAY {fmt_day(b['date']).upper()} — {b['count']}")
    return " · ".join(parts)


def format_iso_now() -> str:
    return datetime.utcnow().strftime("%Y%m%d")
