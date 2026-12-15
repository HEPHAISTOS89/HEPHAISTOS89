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
    # Texas Tech brand: black, scarlet #E90802, white, greys #333333 / #757575.
    "light": {"ink": "#000000", "muted": "#333333", "faint": "#757575", "line": "#d9d9d9",
              "scarlet": "#E90802", "accent": "#E90802", "on": "#FFFFFF", "bg": "#ffffff"},
    "dark": {"ink": "#FFFFFF", "muted": "#c9d1d9", "faint": "#8b949e", "line": "#30363d",
             "scarlet": "#E90802", "accent": "#ff4d47", "on": "#FFFFFF", "bg": "#0d1117"},
}

PAGE_W = 846   # width of the README column on a desktop profile page
CELL_W = 423   # two cells side by side fill that column exactly
CELL_H = 118

PROJECTS = [
    {"slug": "tracefold", "name": "Tracefold", "group": "LATEST", "live": True,
     "lines": ["AI infrastructure that builds persistent",
               "knowledge, runs its own investigations and",
               "challenges its own conclusions."]},
    {"slug": "odyssey", "name": "Odyssey", "group": "LATEST", "live": True,
     "lines": ["A simulation engine that lets people explore",
               "several possible versions of their future in",
               "interactive 3D geographic environments."]},
    {"slug": "kinetic", "name": "Kinetic", "group": "AGENTS", "live": False,
     "lines": ["My Claude Code plugin: a few agents design a",
               "mobile app, then blind critics score it."]},
    {"slug": "prismora", "name": "Prismora", "group": "AGENTS", "live": False,
     "lines": ["A Codex plugin that won't ship a page until it",
               "passes real browser tests, click by click."]},
    {"slug": "sightpole", "name": "Sightpole", "group": "DATA AND ROAD SAFETY", "live": True,
     "lines": ["Finds the risky roads and near-misses in 15",
               "Texas counties, before the crashes happen."]},
    {"slug": "roadalyx", "name": "Roadalyx", "group": "DATA AND ROAD SAFETY", "live": True,
     "lines": ["Every injury crash in the Lubbock District,",
               "24,261 of them, on one map you can dig into."]},
    {"slug": "lumefs", "name": "LumeFS", "group": "APPS", "live": False,
     "lines": ["A Mac app that shows what local AI is doing",
               "to your disk. Won its track at the HackWesTX hackathon."]},
    {"slug": "hitmeup", "name": "HitMeUp", "group": "APPS", "live": False,
     "lines": ["Students helping students on campus, without",
               "anyone's location going public."]},
    {"slug": "protly", "name": "Protly", "group": "APPS", "live": True,
     "lines": ["I founded it. A nutrition app that turns your",
               "meals into personal guidance, on iOS and Android."]},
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
        f".accent{{fill:{t['accent']}}}.scarlet{{fill:{t['scarlet']}}}.on{{fill:{t['on']}}}\n"
    )


def hero(t):
    """Name, then a scarlet slab that wipes in and types the role, caret blinking after it."""
    width, height = PAGE_W, 238
    role = "NATIVE AI BUILDER"
    fs = 30                       # mono, so every character is 0.6em wide and typing lands on letters
    cw = fs * 0.6
    tx, ty = 22, 162
    text_w = cw * len(role)
    slab_w = tx + text_w + 24 + 40
    top, bot = 120, 180
    type_start, type_dur = 0.9, 1.3
    style = base_style(t) + (
        ".h{font-size:58px;font-weight:700;letter-spacing:-.035em}\n"
        f".role{{font-family:{MONO};font-size:{fs}px;font-weight:700;letter-spacing:0}}\n"
        ".sub{font-size:17px;letter-spacing:-.005em}\n"
        ".rise{animation:rise .8s cubic-bezier(.2,.8,.2,1) both}\n"
        ".d1{animation-delay:.1s}.d3{animation-delay:1.9s}\n"
        ".slab{transform-box:fill-box;transform-origin:left;animation:wipe .7s cubic-bezier(.7,0,.2,1) .35s both}\n"
        f".cover{{animation:type {type_dur}s steps({len(role)}) {type_start}s both}}\n"
        f".caret{{animation:type {type_dur}s steps({len(role)}) {type_start}s both}}\n"
        f".blink{{animation:blink 1s steps(1) {type_start + type_dur}s infinite}}\n"
        ".streak{transform-box:fill-box;transform-origin:left;animation:wipe 1s cubic-bezier(.7,0,.2,1) .6s both}\n"
        "@keyframes rise{from{opacity:0;transform:translateY(10px)}}\n"
        "@keyframes wipe{from{transform:scaleX(0)}}\n"
        f"@keyframes type{{from{{transform:translateX(0)}}to{{transform:translateX({text_w:.0f}px)}}}}\n"
        "@keyframes blink{50%{opacity:0}}\n"
        "@media (prefers-reduced-motion:reduce){.rise,.slab,.cover,.caret,.blink,.streak{animation:none}"
        f".cover{{transform:translateX({text_w:.0f}px)}}.caret{{transform:translateX({text_w:.0f}px)}}}}\n"
    )
    slant = (bot - top) * 0.5
    slab = f"M0 {top}H{slab_w}L{slab_w - slant} {bot}H0Z"
    streak_y = bot - 9
    body = (
        f'<text class="mono rise" x="1" y="24"><tspan class="ink">HEPHAISTOS89</tspan>'
        f'<tspan class="faint" dx="12">/</tspan><tspan class="muted" dx="12">TEXAS TECH</tspan>'
        f'<tspan class="faint" dx="12">/</tspan><tspan class="muted" dx="12">LUBBOCK, TX</tspan></text>\n'
        f'<text class="sans h ink rise d1" x="-3" y="96">Ryan Sepkap</text>\n'
        # a thin scarlet streak that carries the slab's slant to the edge of the page
        f'<path class="streak" d="M{slab_w - slant + 14} {streak_y}H{width}" stroke="{t["scarlet"]}" stroke-width="2"/>\n'
        f'<path class="slab scarlet" d="{slab}"/>\n'
        f'<text class="role on" x="{tx}" y="{ty}">{role}</text>\n'
        # the cover hides the letters and steps right one character at a time
        f'<clipPath id="tb"><rect x="{tx - 2}" y="{top}" width="{text_w + 4:.0f}" height="{bot - top}"/></clipPath>'
        f'<g clip-path="url(#tb)"><rect class="cover scarlet" x="{tx - 2}" y="{top + 4}" width="{text_w + 6:.0f}" height="{bot - top - 8}"/></g>\n'
        f'<g class="caret"><rect class="blink on" x="{tx + 4}" y="{ty + 4}" width="{cw - 4:.0f}" height="4"/></g>\n'
        f'<text class="sans sub muted rise d3" x="0" y="222">'
        f"Computer science grad student at Texas Tech. Founder of Protly.</text>\n"
    )
    return svg(width, height, style, body,
               "Ryan Sepkap. Native AI builder. Computer science grad student at Texas Tech. Founder of Protly.")


def rule(t, left, right=""):
    """Section header: scarlet tick, label, hairline to the edge."""
    width, height = PAGE_W, 40
    label_w = len(left) * 11 * 0.6 + len(left) * 1.0 + 26
    body = (
        f'<rect class="scarlet" x="0" y="15" width="10" height="10"/>\n'
        f'<text class="mono ink" x="20" y="24.5" style="font-size:12px;font-weight:700">{escape(left)}</text>\n'
        f'<path d="M{label_w + 14:.0f} 20.5H{width}" stroke="{t["line"]}"/>\n'
    )
    return svg(width, height, base_style(t), body, left.title())


def cell_style(t):
    return base_style(t) + (
        ".name{font-size:21px;font-weight:600;letter-spacing:-.015em}\n"
        ".desc{font-size:13.5px}\n"
        ".stack{letter-spacing:.02em}\n"
        f".go{{font-size:15px;font-weight:700;fill:{t['accent']}}}\n"
    )


def cell(t, name, lines, live=False, link=True, last=False):
    """One project: name, two plain lines, a hairline underneath."""
    arrow = '<tspan class="go" dx="7" dy="-1">\u2197</tspan>' if link else ''
    body = f'<text class="sans name ink" x="0" y="34">{escape(name)}{arrow}</text>\n'
    for i, line in enumerate(lines):
        body += (f'<text class="sans desc muted" x="0" y="{64 + i * 21}">'
                 f"{escape(line)}</text>\n")
    h = CELL_H + 21 * (len(lines) - 2)
    if not last:  # the final card closes the list, so it needs no hairline
        body += f'<path d="M0 {h - .5}H{CELL_W}" stroke="{t["line"]}"/>\n'
    return svg(CELL_W, h, cell_style(t), body, f'{name}: {" ".join(lines)}')


def group(t, label):
    """Category tag: white caps on a small scarlet slab, same slant as the header."""
    width, height = PAGE_W, 40
    w = len(label) * 10.5 * 0.6 + len(label) * 1.2 + 26
    body = (
        f'<path class="scarlet" d="M0 12H{w:.0f}L{w - 9:.0f} 30H0Z"/>\n'
        f'<text class="mono on" x="9" y="25" style="font-size:10.5px;font-weight:700;letter-spacing:.12em">'
        f'{escape(label)}</text>\n'
    )
    return svg(width, height, base_style(t), body, label.title())


def main():
    OUT.mkdir(exist_ok=True)
    for theme, t in THEMES.items():
        files = {
            "hero": hero(t),
            "rule-work": rule(t, "WHAT I'VE BUILT"),
            "rule-contrib": rule(t, "CONTRIBUTIONS"),
        }
        for p in PROJECTS:
            files[f'work-{p["slug"]}'] = cell(t, p["name"], p["lines"], p["live"], p.get("link", True),
                                                last=p is PROJECTS[-1])
        for g in dict.fromkeys(p["group"] for p in PROJECTS):
            files["group-" + g.lower().replace(" ", "-")] = group(t, g)
        for name, content in files.items():
            (OUT / f"{name}-{theme}.svg").write_text(content, encoding="utf-8")
    print(f"wrote {len(list(OUT.glob('*.svg')))} files to {OUT}")


if __name__ == "__main__":
    main()
