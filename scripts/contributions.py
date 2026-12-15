"""Render the public GitHub calendar, without credentials or private repo details."""
from datetime import date, timedelta
from html.parser import HTMLParser
from pathlib import Path
from urllib.request import Request, urlopen
import re
import sys

USER = 'HEPHAISTOS89'
THEMES = {
    'dark': ('#f0f6fc', '#9198a1', '#3d444d', ['#151b23', '#033a16', '#196c2e', '#2ea043', '#56d364']),
    'light': ('#1f2328', '#59636e', '#d1d9e0', ['#eff2f5', '#aceebb', '#4ac26b', '#2da44e', '#116329']),
}


class Calendar(HTMLParser):
    def __init__(self):
        super().__init__()
        self.days = {}
        self.heading = False
        self.label = ''

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == 'h2':
            self.heading = a.get('id') == 'js-contribution-activity-description'
        if tag == 'td' and 'data-date' in a and 'data-level' in a:
            self.days[date.fromisoformat(a['data-date'])] = int(a['data-level'])

    def handle_data(self, text):
        if self.heading:
            self.label += text

    def handle_endtag(self, tag):
        if tag == 'h2':
            self.heading = False

    def validate(self):
        count = re.search(r'([0-9,]+)\s+contributions?\s+in the last year', self.label)
        if not count or not 365 <= len(self.days) <= 371:
            raise ValueError('Missing public contribution total or incomplete calendar')
        if (max(self.days) - min(self.days)).days + 1 != len(self.days) or not set(self.days.values()) <= set(range(5)):
            raise ValueError('Invalid calendar cells')
        return int(count[1].replace(',', ''))


def render(days, total, theme):
    fg, muted, border, colors = THEMES[theme]
    first = min(days)
    sunday = first - timedelta(days=(first.weekday()+1) % 7)
    weeks = (max(days)-sunday).days // 7 + 1
    pitch = min(14.5, 765 / weeks)
    title = f'{total:,} contributions in the last year'
    svg = [f'<svg xmlns="http://www.w3.org/2000/svg" width="846" height="220" viewBox="0 0 846 220" role="img" aria-label="{title}">',
           f'<title>{title}</title>', '<style>text{font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Arial,sans-serif}</style>',
           f'<rect x=".5" y="39.5" width="845" height="178" rx="7" stroke="{border}" fill="none"/>']

    def text(x, y, value, color=fg, size=13):
        svg.append(f'<text x="{x:.2f}" y="{y}" font-size="{size}" fill="{color}">{value}</text>')

    def square(x, y, level):
        svg.append(f'<rect x="{x:.2f}" y="{y:.2f}" width="11.5" height="11.5" rx="2" fill="{colors[level]}"/>')

    text(0, 24, title, fg, 19)
    for i, label in enumerate(['Mon', 'Wed', 'Fri']):
        text(14, 99 + i*29, label)
    previous = None
    for i in range(weeks):
        month = (sunday + timedelta(weeks=i)).strftime('%b')
        if month != previous and weeks - i >= 2 and (i or (sunday + timedelta(weeks=2)).month == sunday.month):
            text(60+i*pitch, 65, month)
        previous = month
    for day, level in sorted(days.items()):
        col, row = divmod((day-sunday).days, 7)
        square(60+col*pitch, 74+row*14.5, level)
    text(60, 201, 'GitHub activity', muted)
    text(674, 201, 'Less', muted)
    for i in range(5):
        square(710+14.5*i, 190, i)
    text(788, 201, 'More', muted)
    return '\n'.join(svg+['</svg>', ''])


if __name__ == '__main__':
    out = Path(sys.argv[1])
    cal = Calendar()
    req = Request(f'https://github.com/users/{USER}/contributions', headers={'Accept-Language': 'en-US', 'User-Agent': 'GitHub-Profile-Calendar'})
    with urlopen(req, timeout=25) as response:
        cal.feed(response.read().decode())
    total = cal.validate()
    print(f'{total} public profile contributions, {min(cal.days)} through {max(cal.days)}')
    out.mkdir(parents=True, exist_ok=True)
    for theme in THEMES:
        (out / f'{theme}.svg').write_text(render(cal.days, total, theme), encoding='utf-8')
