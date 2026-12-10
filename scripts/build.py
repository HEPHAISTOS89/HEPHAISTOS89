#!/usr/bin/env python3
"""Generate the SVG assets used by the profile README.

Every asset is written twice, once per GitHub theme, and the README picks
the right one with <picture>. Backgrounds stay transparent so the page
colour shows through. No dependencies: run `python3 scripts/build.py`.
"""

from pathlib import Path
from xml.sax.saxutils import escape

OUT = Path(__file__).resolve().parent.parent / "assets"

SANS = "-apple-system,BlinkMacSystemFont,'Segoe UI','Noto Sans',Helvetica,Arial,sans-serif"
MONO = "ui-monospace,SFMono-Regular,'SF Mono',Menlo,Consolas,'Liberation Mono',monospace"

THEMES = {
    "light": {"ink": "#1f2328", "muted": "#59636e", "faint": "#8c959f",
              "line": "#d1d9e0", "dot": "#c8d1da", "ember": "#c2410c"},
    "dark": {"ink": "#f0f6fc", "muted": "#9198a1", "faint": "#6e7681",
             "line": "#30363d", "dot": "#3d444d", "ember": "#ff8a4c"},
}

PAGE_W = 846   # width of the README column on a desktop profile page
CELL_W = 423   # two cells side by side fill that column exactly
CELL_H = 186

PROJECTS = [
    {
        "slug": "sightpole", "name": "Sightpole", "tag": "LIVE", "live": True,
        "lines": ["Road-safety analytics for 15 Texas counties.",
                  "Network screening and near-miss detection on",
                  "public TxDOT data, served from AWS."],
        "stack": "Python · FastAPI · React · Three.js · AWS",
    },
    {
        "slug": "roadalyx", "name": "Roadalyx", "tag": "LIVE", "live": True,
        "lines": ["Crash analytics for the TxDOT Lubbock District.",
                  "24,261 injury crashes, from the district map",
                  "down to the single record."],
        "stack": "Python · FastAPI · React · AWS Lambda",
    },
    {
        "slug": "lumefs", "name": "LumeFS", "tag": "MACOS APP", "live": False,
        "lines": ["Native macOS storage monitor for local AI",
                  "workloads. APFS, NFS, I/O and quotas in one",
                  "SwiftUI app, with evidence-backed alerts."],
        "stack": "Swift · SwiftUI · macOS 14+",
    },
    {
        "slug": "hitmeup", "name": "HitMeUp", "tag": "WEB APP", "live": False,
        "lines": ["Student-only campus services marketplace.",
                  "Live map, request chat and location sharing",
                  "that needs consent from both sides."],
        "stack": "Next.js · TypeScript · Supabase · MapLibre",
    },
    {
        "slug": "kinetic", "name": "Kinetic", "tag": "AGENT PLUGIN", "live": False,
        "lines": ["A mobile design studio for Claude Code.",
                  "Agents work as a design team, then prove the",
                  "result with a deterministic engine."],
        "stack": "Python · Flutter · SwiftUI · Compose",
    },
]


def svg(width, height, style, body, label):
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}" fill="none" role="img" aria-label="{escape(label)}">\n'
        f"<style>\n{style}</style>\n{body}</svg>\n"
    )


def base_style(t):
    return (
        f".sans{{font-family:{SANS}}}\n"
        f".mono{{font-family:{MONO};font-size:11px;letter-spacing:.09em}}\n"
        f".ink{{fill:{t['ink']}}}.muted{{fill:{t['muted']}}}.faint{{fill:{t['faint']}}}"
        f".ember{{fill:{t['ember']}}}\n"
    )


def hero(t):
    width, height = PAGE_W, 236
    cols, rows, step = 12, 7, 24
    x0, y0 = width - 6 - (cols - 1) * step, 46

    def at(col, row):
        return x0 + col * step, y0 + row * step

    track = [(0, 6), (2, 5), (4, 5), (6, 3), (8, 3), (10, 1), (11, 0)]
    on_track = set(track)

    dots = "".join(
        f'<circle cx="{at(c, r)[0]}" cy="{at(c, r)[1]}" r="1.5"/>'
        for r in range(rows) for c in range(cols) if (c, r) not in on_track
    )
    points = " ".join(f"{x},{y}" for x, y in (at(c, r) for c, r in track))
    nodes = "".join(
        f'<circle class="node" style="animation-delay:{0.25 + i * 0.28:.2f}s" '
        f'cx="{at(c, r)[0]}" cy="{at(c, r)[1]}" r="2.6"/>'
        for i, (c, r) in enumerate(track[:-1])
    )
    ex, ey = at(*track[-1])

    style = base_style(t) + (
        f".h{{font-size:46px;font-weight:600;letter-spacing:-.025em}}\n"
        f".sub{{font-size:18px;letter-spacing:-.005em}}\n"
        f".grid{{fill:{t['dot']}}}\n"
        f".track{{stroke:{t['ink']};stroke-width:1.25;stroke-linejoin:round;stroke-linecap:round;"
        f"stroke-dasharray:1;stroke-dashoffset:0;animation:draw 2.2s cubic-bezier(.6,0,.2,1) both}}\n"
        f".node{{fill:{t['ink']};animation:show .5s ease-out both}}\n"
        f".end{{fill:{t['ember']};animation:show .5s ease-out 2.1s both}}\n"
        f".ring{{stroke:{t['ember']};stroke-width:1;transform-box:fill-box;transform-origin:center;"
        f"animation:pulse 3.2s ease-out 2.4s infinite both}}\n"
        "@keyframes draw{from{stroke-dashoffset:1}}\n"
        "@keyframes show{from{opacity:0}}\n"
        "@keyframes pulse{0%{transform:scale(1);opacity:.7}70%,100%{transform:scale(3.4);opacity:0}}\n"
        "@media (prefers-reduced-motion:reduce){.track,.node,.end{animation:none}"
        ".ring{animation:none;opacity:0}}\n"
    )
    body = (
        f'<text class="mono" x="1" y="26"><tspan class="ink">HEPHAISTOS89</tspan>'
        f'<tspan class="faint" dx="12">/</tspan><tspan class="muted" dx="12">TEXAS TECH</tspan>'
        f'<tspan class="faint" dx="12">/</tspan><tspan class="muted" dx="12">LUBBOCK, TX</tspan></text>\n'
        f'<text class="sans h ink" x="0" y="112">Data products,</text>\n'
        f'<text class="sans h ink" x="0" y="164">built end to end.</text>\n'
        f'<text class="sans sub muted" x="1" y="208">From raw public data to a live interface.</text>\n'
        f'<g class="grid">{dots}</g>\n'
        f'<polyline class="track" pathLength="1" points="{points}"/>\n'
        f"{nodes}\n"
        f'<circle class="ring" cx="{ex}" cy="{ey}" r="4"/>'
        f'<circle class="end" cx="{ex}" cy="{ey}" r="4"/>\n'
    )
    return svg(width, height, style, body,
               "Data products, built end to end. From raw public data to a live interface.")


def rule(t, left, right=""):
    width, height = PAGE_W, 36
    body = (
        f'<path d="M0 .5H{width}" stroke="{t["line"]}"/>\n'
        f'<text class="mono ink" x="1" y="25">{escape(left)}</text>\n'
    )
    if right:
        body += (f'<text class="mono faint" x="{width - 1}" y="25" '
                 f'text-anchor="end">{escape(right)}</text>\n')
    return svg(width, height, base_style(t), body, left.title())


def cell_style(t):
    return base_style(t) + (
        ".name{font-size:21px;font-weight:600;letter-spacing:-.015em}\n"
        ".desc{font-size:13.5px}\n"
        ".stack{letter-spacing:.02em}\n"
        f".go{{font-size:15px;font-weight:400;fill:{t['ember']}}}\n"
    )


def cell(t, index, name, lines, stack, tag="", live=False):
    """One entry of the work index: no frame, a hairline underneath.

    Everything is left-aligned so both columns read the same way, and the
    cell still looks right when the columns stack on a narrow screen.
    """
    body = f'<text class="mono faint" x="1" y="36">{escape(index)}</text>\n'
    if live:
        body += '<circle class="ember" cx="35" cy="32" r="3"/>\n'
        body += f'<text class="mono ink" x="45" y="36">{escape(tag)}</text>\n'
    elif tag:
        body += f'<text class="mono muted" x="31" y="36">{escape(tag)}</text>\n'
    body += (f'<text class="sans name ink" x="0" y="74">{escape(name)}'
             f'<tspan class="go" dx="7" dy="-1">\u2197</tspan></text>\n')
    for i, line in enumerate(lines):
        body += (f'<text class="sans desc muted" x="0" y="{100 + i * 20}">'
                 f"{escape(line)}</text>\n")
    body += f'<text class="mono stack faint" x="1" y="{CELL_H - 22}">{escape(stack)}</text>\n'
    body += f'<path d="M0 {CELL_H - .5}H{CELL_W}" stroke="{t["line"]}"/>\n'
    return svg(CELL_W, CELL_H, cell_style(t), body, f'{name}: {" ".join(lines)}')


def footer(t):
    width, height = PAGE_W, 40
    body = (
        f'<path d="M0 .5H{width}" stroke="{t["line"]}"/>\n'
        f'<text class="mono faint" x="1" y="27">33.58° N  101.85° W</text>\n'
        f'<text class="mono faint" x="{width - 1}" y="27" text-anchor="end">'
        f"LUBBOCK, TEXAS</text>\n"
    )
    return svg(width, height, base_style(t), body, "Lubbock, Texas")


def main():
    OUT.mkdir(exist_ok=True)
    for theme, t in THEMES.items():
        files = {
            "hero": hero(t),
            "rule-work": rule(t, "SELECTED WORK", f"{len(PROJECTS):02d} PROJECTS"),
            "rule-toolbox": rule(t, "TOOLBOX"),
            "work-more": cell(t, "ALL", "Everything else",
                              ["Earlier coursework, small games and",
                               "experiments, kept for the record."],
                              "All repositories"),
            "footer": footer(t),
        }
        for i, p in enumerate(PROJECTS, 1):
            files[f'work-{p["slug"]}'] = cell(t, f"{i:02d}", p["name"], p["lines"],
                                              p["stack"], p["tag"], p["live"])
        for name, content in files.items():
            (OUT / f"{name}-{theme}.svg").write_text(content, encoding="utf-8")
    print(f"wrote {len(list(OUT.glob('*.svg')))} files to {OUT}")


if __name__ == "__main__":
    main()
