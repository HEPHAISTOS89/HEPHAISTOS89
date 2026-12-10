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
        "slug": "kinetic", "name": "Kinetic", "tag": "CLAUDE CODE PLUGIN", "live": False,
        "group": "AGENTS",
        "lines": ["A team of agents designs a mobile app, three",
                  "blind critics review it, and a deterministic",
                  "engine scores the result before it ships."],
        "stack": "Claude Code · Python · Flutter · Swift · Kotlin",
    },
    {
        "slug": "prismora", "name": "Prismora", "tag": "PRIVATE", "live": False, "link": False,
        "group": "AGENTS",
        "lines": ["Codex plugin. A design system for coding agents:",
                  "every page has to pass real browser journeys",
                  "before it ships. Demo on request."],
        "stack": "Codex · Node.js · Python · Playwright",
    },
    {
        "slug": "sightpole", "name": "Sightpole", "tag": "LIVE", "live": True,
        "group": "DATA AND ROAD SAFETY",
        "lines": ["Road-safety analytics for 15 Texas counties.",
                  "Network screening and near-miss detection on",
                  "public TxDOT data, served from AWS."],
        "stack": "Python · FastAPI · React · Three.js · AWS",
    },
    {
        "slug": "roadalyx", "name": "Roadalyx", "tag": "LIVE", "live": True,
        "group": "DATA AND ROAD SAFETY",
        "lines": ["Crash analytics for the TxDOT Lubbock District.",
                  "24,261 injury crashes on a map you can filter",
                  "down to a single record."],
        "stack": "Python · FastAPI · React · AWS Lambda",
    },
    {
        "slug": "lumefs", "name": "LumeFS", "tag": "MACOS APP", "live": False,
        "group": "APPS",
        "lines": ["Native macOS storage monitor for local AI",
                  "workloads. APFS, NFS, I/O and quotas in one",
                  "SwiftUI app. Won the TCL Challenge at HackWesTX."],
        "stack": "Swift · SwiftUI · macOS 14+",
    },
    {
        "slug": "hitmeup", "name": "HitMeUp", "tag": "WEB APP", "live": False,
        "group": "APPS",
        "lines": ["Student-only campus services marketplace.",
                  "Live map, request chat and location sharing",
                  "that needs consent from both sides."],
        "stack": "Next.js · TypeScript · Supabase · MapLibre",
    },
    {
        "slug": "protly", "name": "Protly", "tag": "APP STORE · GOOGLE PLAY", "live": True,
        "group": "APPS",
        "lines": ["A protein tracking app I designed, built and",
                  "shipped on my own, from the Flutter app to",
                  "the backend and the release pipeline."],
        "stack": "Flutter · Next.js · Supabase · Fastlane",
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
    """Name, role, one factual line. Text only: it rises in, then a caret blinks."""
    width, height = PAGE_W, 214
    style = base_style(t) + (
        ".h{font-size:50px;font-weight:600;letter-spacing:-.03em}\n"
        ".sub{font-size:17px;letter-spacing:-.005em}\n"
        ".rise{animation:rise .9s cubic-bezier(.2,.8,.2,1) both}\n"
        ".d1{animation-delay:.15s}.d2{animation-delay:.35s}.d3{animation-delay:.6s}\n"
        f".caret{{fill:{t['ember']};animation:blink 1.1s steps(1) 1.4s infinite}}\n"
        "@keyframes rise{from{opacity:0;transform:translateY(10px)}}\n"
        "@keyframes blink{50%{opacity:0}}\n"
        "@media (prefers-reduced-motion:reduce){.rise,.caret{animation:none}}\n"
    )
    body = (
        f'<text class="mono rise" x="1" y="24"><tspan class="ink">HEPHAISTOS89</tspan>'
        f'<tspan class="faint" dx="12">/</tspan><tspan class="muted" dx="12">TEXAS TECH</tspan>'
        f'<tspan class="faint" dx="12">/</tspan><tspan class="muted" dx="12">LUBBOCK, TX</tspan></text>\n'
        f'<text class="sans h ink rise d1" x="-2" y="100">Ryan Sepkap</text>\n'
        f'<text class="sans h muted rise d2" x="-2" y="156">Native AI builder<tspan class="caret" dx="4">_</tspan></text>\n'
        f'<text class="sans sub faint rise d3" x="0" y="199">'
        f"Computer science grad student and research assistant at Texas Tech.</text>\n"
    )
    return svg(width, height, style, body,
               "Ryan Sepkap. Native AI builder. Computer science grad student and research assistant at Texas Tech.")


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


def cell(t, index, name, lines, stack, tag="", live=False, link=True):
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
    arrow = '<tspan class="go" dx="7" dy="-1">\u2197</tspan>' if link else ''
    body += f'<text class="sans name ink" x="0" y="74">{escape(name)}{arrow}</text>\n'
    for i, line in enumerate(lines):
        body += (f'<text class="sans desc muted" x="0" y="{100 + i * 20}">'
                 f"{escape(line)}</text>\n")
    body += f'<text class="mono stack faint" x="1" y="{CELL_H - 22}">{escape(stack)}</text>\n'
    body += f'<path d="M0 {CELL_H - .5}H{CELL_W}" stroke="{t["line"]}"/>\n'
    return svg(CELL_W, CELL_H, cell_style(t), body, f'{name}: {" ".join(lines)}')


def group(t, label, count):
    """A quiet category label inside the work list: no rule, just text."""
    width, height = PAGE_W, 30
    body = (f'<text class="mono ember" x="1" y="22">{escape(label)}</text>\n'
            f'<text class="mono faint" x="{width - 1}" y="22" text-anchor="end">{count:02d}</text>\n')
    return svg(width, height, base_style(t), body, label.title())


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
            "rule-outside": rule(t, "OUTSIDE THE CODE"),
            "footer": footer(t),
        }
        for i, p in enumerate(PROJECTS, 1):
            files[f'work-{p["slug"]}'] = cell(t, f"{i:02d}", p["name"], p["lines"],
                                              p["stack"], p["tag"], p["live"], p.get("link", True))
        for g in dict.fromkeys(p["group"] for p in PROJECTS):
            n = sum(p["group"] == g for p in PROJECTS)
            files["group-" + g.lower().replace(" ", "-")] = group(t, g, n)
        for name, content in files.items():
            (OUT / f"{name}-{theme}.svg").write_text(content, encoding="utf-8")
    print(f"wrote {len(list(OUT.glob('*.svg')))} files to {OUT}")


if __name__ == "__main__":
    main()
