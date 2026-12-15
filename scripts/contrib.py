#!/usr/bin/env python3
"""Draw my GitHub contribution calendar as two SVGs (light and dark), in the
README's Texas Tech colours.

The GitHub Action in .github/workflows/contributions.yml runs this every day
and publishes the files to the `output` branch, which the README reads.
No dependencies:

    python3 scripts/contrib.py --user HEPHAISTOS89 --out dist
    python3 scripts/contrib.py --fixture days.txt --out dist   # offline test
"""

import argparse
import datetime as dt
import json
import os
import re
import urllib.request
from pathlib import Path
from xml.sax.saxutils import escape

SANS = "-apple-system,BlinkMacSystemFont,'Segoe UI','Noto Sans',Helvetica,Arial,sans-serif"
MONO = "ui-monospace,SFMono-Regular,'SF Mono',Menlo,Consolas,'Liberation Mono',monospace"

THEMES = {
    # empty cell, then four levels from light to strong scarlet
    "light": {"ink": "#000000", "faint": "#757575", "scarlet": "#E90802",
              "cells": ["#ebedf0", "#ffd0ce", "#ff8a85", "#e90802", "#8c0000"]},
    "dark": {"ink": "#ffffff", "faint": "#8b949e", "scarlet": "#ff4d47",
             "cells": ["#161b22", "#4d0f0c", "#8f110c", "#d10c06", "#ff3b33"]},
}

WIDTH = 846
LEFT = 30            # room for the Mon / Wed / Fri labels
TOP = 50             # total line and month labels above the grid
CELL = 12


# ---------------------------------------------------------------- data

def from_html(user):
    """The same numbers as the calendar on the profile page (public page, no token)."""
    url = f"https://github.com/users/{user}/contributions"
    req = urllib.request.Request(url, headers={"User-Agent": "profile-readme-calendar"})
    html = urllib.request.urlopen(req, timeout=30).read().decode("utf-8", "replace")
    tips = {m.group(1): m.group(2).strip()
            for m in re.finditer(r'<tool-tip[^>]*\bfor="([^"]+)"[^>]*>([^<]*)</tool-tip>', html)}
    days = {}
    for m in re.finditer(r"<td\b[^>]*>", html):
        tag = m.group(0)
        date = re.search(r'data-date="(\d{4}-\d{2}-\d{2})"', tag)
        ident = re.search(r'\bid="([^"]+)"', tag)
        if not date:
            continue
        tip = tips.get(ident.group(1), "") if ident else ""
        n = re.match(r"([\d,]+) contribution", tip)
        days[date.group(1)] = int(n.group(1).replace(",", "")) if n else 0
    return days


def from_graphql(user, token):
    """Fallback: public contributions through the API (needs a token)."""
    query = ('query($login:String!){user(login:$login){contributionsCollection{'
             'contributionCalendar{weeks{contributionDays{date contributionCount}}}}}}')
    body = json.dumps({"query": query, "variables": {"login": user}}).encode()
    req = urllib.request.Request("https://api.github.com/graphql", data=body, headers={
        "Authorization": f"bearer {token}", "User-Agent": "profile-readme-calendar"})
    data = json.load(urllib.request.urlopen(req, timeout=30))
    weeks = data["data"]["user"]["contributionsCollection"]["contributionCalendar"]["weeks"]
    return {d["date"]: d["contributionCount"] for w in weeks for d in w["contributionDays"]}


def from_fixture(path):
    """Test data: `YYMMDD:level:count` separated by spaces."""
    days = {}
    for item in Path(path).read_text().split():
        ymd, _level, count = item.split(":")
        days[f"20{ymd[:2]}-{ymd[2:4]}-{ymd[4:]}"] = int(count)
    return days


# ---------------------------------------------------------------- drawing

def levels(days):
    """Quartiles of the active days, so one huge day doesn't flatten the rest."""
    active = sorted(c for c in days.values() if c > 0)
    if not active:
        return lambda c: 0
    cut = [active[int(len(active) * q)] for q in (0.25, 0.5, 0.75)]
    return lambda c: 0 if c == 0 else 1 + sum(c > x for x in cut)


def draw(days, t):
    dates = sorted(dt.date.fromisoformat(d) for d in days)
    first, last = dates[0], dates[-1]
    start = first - dt.timedelta(days=(first.weekday() + 1) % 7)   # back to Sunday
    weeks = (last - start).days // 7 + 1
    pitch = (WIDTH - LEFT) / weeks
    level = levels(days)
    total = sum(days.values())
    height = TOP + 7 * pitch + 6

    style = (
        f".m{{font-family:{MONO};font-size:10px;letter-spacing:.06em;fill:{t['faint']}}}\n"
        f".tot{{font-family:{SANS};font-size:15px;font-weight:600;fill:{t['ink']}}}\n"

        f".today{{fill:none;stroke:{t['scarlet']};stroke-width:2;animation:blink 1.1s steps(1) 1.8s infinite}}\n"
        "@keyframes blink{50%{opacity:0}}\n"
        "@media (prefers-reduced-motion:reduce){.today{animation:none}}\n"
    )
    out = [f'<text class="tot" x="0" y="17">{total:,} contributions in the last year</text>']

    # legend, right-aligned on the total line
    lx = WIDTH - 5 * (CELL + 3) - 34
    out.append(f'<text class="m" x="{lx - 8}" y="16" text-anchor="end">LESS</text>')
    for i, colour in enumerate(t["cells"]):
        out.append(f'<rect x="{lx + i * (CELL + 3)}" y="6" width="{CELL}" height="{CELL}" rx="2" fill="{colour}"/>')
    out.append(f'<text class="m" x="{WIDTH}" y="16" text-anchor="end">MORE</text>')

    for row, name in ((1, "MON"), (3, "WED"), (5, "FRI")):
        out.append(f'<text class="m" x="0" y="{TOP + row * pitch + CELL - 2:.1f}">{name}</text>')

    seen_month = None
    for w in range(weeks):
        week_start = start + dt.timedelta(weeks=w)
        month = (week_start + dt.timedelta(days=6)).month
        if month != seen_month and w < weeks - 2:
            if seen_month is not None or week_start.day <= 7:
                label = (week_start + dt.timedelta(days=6)).strftime("%b").upper()
                out.append(f'<text class="m" x="{LEFT + w * pitch:.1f}" y="{TOP - 9}">{label}</text>')
            seen_month = month
        for d in range(7):
            day = week_start + dt.timedelta(days=d)
            key = day.isoformat()
            if key not in days:
                continue
            x, y = LEFT + w * pitch, TOP + d * pitch
            count = days[key]
            tip = f"{count} contribution{'s' if count != 1 else ''} on {day:%b} {day.day}"
            out.append(
                f'<rect x="{x:.1f}" y="{y:.1f}" '
                f'width="{CELL}" height="{CELL}" rx="2" fill="{t["cells"][level(count)]}">'
                f"<title>{escape(tip)}</title></rect>")
            if day == last:
                out.append(f'<rect class="today" x="{x - 2:.1f}" y="{y - 2:.1f}" '
                           f'width="{CELL + 4}" height="{CELL + 4}" rx="3"/>')

    label = f"{total:,} GitHub contributions in the last year, as of {last:%B} {last.day}, {last.year}."
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{height:.0f}" '
            f'viewBox="0 0 {WIDTH} {height:.0f}" fill="none" role="img" aria-label="{escape(label)}">\n'
            f"<style>\n{style}</style>\n" + "\n".join(out) + "\n</svg>\n")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--user", default=os.environ.get("GITHUB_REPOSITORY_OWNER", "HEPHAISTOS89"))
    ap.add_argument("--out", default="dist")
    ap.add_argument("--fixture")
    args = ap.parse_args()

    if args.fixture:
        days = from_fixture(args.fixture)
    else:
        try:
            days = from_html(args.user)
        except Exception as err:          # page layout changed or GitHub said no
            print(f"profile page failed ({err}); using the API")
            days = {}
        if len(days) < 300 and os.environ.get("GITHUB_TOKEN"):
            days = from_graphql(args.user, os.environ["GITHUB_TOKEN"])
    if len(days) < 300:
        raise SystemExit(f"only {len(days)} days found, refusing to draw an empty calendar")

    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    for theme, t in THEMES.items():
        (out / f"contrib-{theme}.svg").write_text(draw(days, t), encoding="utf-8")
    print(f"{len(days)} days, {sum(days.values()):,} contributions -> {out}/")


if __name__ == "__main__":
    main()
