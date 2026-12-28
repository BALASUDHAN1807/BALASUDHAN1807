"""Draws the pictures on this page.

    pip install fonttools brotli
    python build.py                 the banner and the project figures, into assets/
    python build.py activity DIR    the activity charts, from GitHub's own numbers (needs GITHUB_TOKEN)

Every figure shows something real about its project. The numbers come from the project repositories and
are kept in data.json. Each picture is drawn twice, for GitHub's light and dark mode.
"""

import json
import math
import os
import sys
import urllib.request
from datetime import date
from pathlib import Path
from types import SimpleNamespace

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.ttLib import TTFont

HERE = Path(__file__).parent
USER = "BALASUDHAN1807"
DATA = json.loads((HERE / "data.json").read_text())
MODES = {
    "": SimpleNamespace(paper="#F7F9FB", ink="#14263D", blue="#17375E", grey="#4A5B6E", line="#C5D0DC", soft="#DFE6EE", mark="#A5650A"),
    "-dark": SimpleNamespace(paper="#111B28", ink="#EAF0F7", blue="#8FB5E3", grey="#A3B3C5", line="#33445A", soft="#213147", mark="#E3A94F"),
}


class Font:
    def __init__(self, weight: int):
        font = TTFont(HERE / "fonts" / f"stix-two-text-latin-{weight}-normal.woff2")
        self.glyphs, self.cmap, self.units = font.getGlyphSet(), font.getBestCmap(), font["head"].unitsPerEm


BOLD, PLAIN = Font(600), Font(400)


def text(words: str, x: float, y: float, size: float, fill: str, anchor: str = "start", font: Font = PLAIN) -> str:
    """Letters as shapes, because GitHub does not load fonts for pictures."""
    scale = size / font.units
    names = [font.cmap[ord(c)] for c in words]
    at = x - sum(font.glyphs[n].width for n in names) * scale * {"start": 0, "middle": 0.5, "end": 1}[anchor]
    out = ""
    for n in names:
        pen = SVGPathPen(font.glyphs, ntos=lambda v: f"{v:.0f}")
        font.glyphs[n].draw(pen)
        if pen.getCommands():
            out += f'<path transform="translate({at:.1f} {y:.1f}) scale({scale:.4f} {-scale:.4f})" d="{pen.getCommands()}"/>'
        at += font.glyphs[n].width * scale
    return f'<g fill="{fill}">{out}</g>'


def rect(x, y, w, h, fill, stroke="none", width=0, more="") -> str:
    line = f' stroke="{stroke}" stroke-width="{width}"' if width else ""
    return f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" fill="{fill}"{line}{more}/>'


def circle(x, y, r, fill, stroke="none", width=0) -> str:
    line = f' stroke="{stroke}" stroke-width="{width}"' if width else ""
    return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="{fill}"{line}/>'


def wire(points, stroke, width=2.0, more="", fill="none") -> str:
    path = " ".join(f"{x:.1f},{y:.1f}" for x, y in points)
    return f'<polyline points="{path}" fill="{fill}" stroke="{stroke}" stroke-width="{width}" stroke-linejoin="round"{more}/>'


def picture(path: Path, width: float, height: float, title: str, body: str, style: str = "") -> None:
    path.parent.mkdir(exist_ok=True)
    # Without motion every picture shows its finished state
    style = f"<style>@media (prefers-reduced-motion:no-preference){{{style}}}</style>" if style else ""
    path.write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width:g} {height:g}" role="img" aria-label="{title}"><title>{title}</title>{style}{body}</svg>\n')


# ---------------------------------------------------------------- the banner
def banner(c, mode: str) -> None:
    """Eleven years of daily heat in Chennai: messy, until the average shows the pattern."""
    w, h, left, right, top, bottom = 960, 350, 54, 934, 106, 312
    days = [value for year in DATA["chennai_daily_high_c"].values() for value in year[:365]]
    years = [days[i : i + 365] for i in range(287, len(days), 365)]  # from mid October, so that the hot months stand beside the name
    low, high = min(map(min, years)), max(map(max, years))

    def spot(day, value):
        return left + day / 364 * (right - left), bottom - (value - low) / (high - low) * (bottom - top)

    body = rect(0, 0, w, h, c.paper) + rect(0, 0, 14, h, c.blue)
    body += text("Balasudhan R", left - 3, 82, 76, c.ink, font=BOLD) + text("Messy signals in, useful software out.", left, 124, 27, c.grey)
    body += f'<g id="days" opacity=".34">{"".join(wire([spot(i, v) for i, v in enumerate(y)], c.blue, 0.8) for y in years)}</g>'
    mean = []
    for day in range(365):  # the average of all years, over two weeks
        near = [y[d % 365] for y in years for d in range(day - 7, day + 8) if d % 365 < len(y)]
        mean.append(spot(day, sum(near) / len(near)))
    body += wire(mean, c.paper, 8) + wire(mean, c.mark, 3.6, ' id="mean" pathLength="1" stroke-dasharray="1"')
    body += text("Each thin line is one year of daily temperatures in Chennai. The thick line is the pattern inside them.", left, 336, 16, c.grey)
    style = "@keyframes draw{from{stroke-dashoffset:1}to{stroke-dashoffset:0}}#mean{animation:draw 2.4s .5s ease-in-out backwards}"
    picture(HERE / "assets" / f"banner{mode}.svg", w, h, "Balasudhan R. Messy signals in, useful software out.", body, style)


# ---------------------------------------------------------------- the project cards, each with a small figure in a 112 by 72 space
def echogesture(c) -> str:
    """One square for each test video. The outlined ones were read wrong."""
    right, videos = DATA["echogesture"]["right"], DATA["echogesture"]["videos"]
    return "".join(
        rect(i % 22 * 5.1, 6 + i // 22 * 5.1, 4, 4, c.blue) if i < right else rect(i % 22 * 5.1 + 0.5, 6.5 + i // 22 * 5.1, 3, 3, "none", c.mark, 1)
        for i in range(videos)
    )


def wafersense(c) -> str:
    """What each part should get, against what the program decided: pass, rework, scrap. The diagonal is right."""
    return "".join(rect(8 + k * 33, 1 + r * 24, 31, 22, c.blue if r == k else c.soft) for r in range(3) for k in range(3))


def climatepred(c) -> str:
    """The average mistake in six cities: the model (filled) and the guess "same as today" (ring)."""
    out = ""
    for i, (model, guess) in enumerate(DATA["city_error_c"].values()):
        y, a, b = 6 + i * 12, *(6 + (v - 0.8) / 0.55 * 102 for v in (model, guess))
        out += wire([(0, y), (112, y)], c.soft, 1) + wire([(a, y), (b, y)], c.line, 2.5) + circle(b, y, 3, c.paper, c.mark, 1.6) + circle(a, y, 3.6, c.blue)
    return out


def smarthealth(c) -> str:
    """The four answers, from routine to emergency. The first two are closed for chest pain."""
    return "".join(rect(0.75, 1.75 + i * 18, 32 + i * 26, 12.5, "none", c.line, 1.5) if i < 2 else rect(0, 1 + i * 18, 34 + i * 26, 14, c.blue) for i in range(4))


def kdbank(c) -> str:
    """Two payments at the same moment: the first is paid, the second waits and is refused."""
    return (rect(0, 10, 54, 20, c.blue) + rect(0.75, 42.75, 52.5, 18.5, "none", c.line, 1.5, ' stroke-dasharray="4 3"')
            + rect(56.75, 42.75, 54.5, 18.5, "none", c.mark, 1.6) + wire([(55, 2), (55, 70)], c.line, 1))


def airguard(c) -> str:
    """The 38 districts, each at its real place."""
    return "".join(circle(56 + (lon - 78.5) * 14, 2 + (13.2 - lat) * 13.6, 2.6, c.mark if name == "Chennai" else c.blue) for name, lat, lon in DATA["districts"])


def careerzero(c) -> str:
    """The game's own formula for 20 days: what you remember, falling until the next review."""
    def spot(day, kept):
        return day / 20 * 112, 4 + (1 - kept) * 66

    line, day = [], 0.0
    for wait in (1, 2, 3, 7, 21):
        line += [spot(day + wait * i / 40, 0.7 ** (i / 40)) for i in range(41) if day + wait * i / 40 <= 20]
        day += wait
    alone = [spot(d / 4, 0.7 ** (d / 4)) for d in range(81)]
    return wire([(0, 71), (112, 71)], c.line, 1) + wire(alone, c.mark, 1.6, ' stroke-dasharray="4 3"') + wire(line, c.blue, 2.2)


def puzzle(c) -> str:
    """Positions looked at for every move from the start of the hardest board: BFS behind, A* in front."""
    steps, out = DATA["puzzle_positions_by_step"], wire([(0, 71), (112, 71)], c.line, 1)
    for i in range(32):
        for k, colour in (("bfs", c.line), ("astar", c.blue)):
            tall = steps[k][i] / max(steps["bfs"]) * 66
            out += rect(i * 3.5, 70.5 - tall, 2.8, tall, colour)
    return out


FIGURES = {
    "echogesture": ("EchoGesture", ("217 of 258 test videos", "read correctly"), echogesture),
    "wafersense": ("WaferSense AI", ("292 of 307 test parts", "judged correctly"), wafersense),
    "climatepred": ("ClimatePred AI", ("Closer than a simple guess", "in all six cities"), climatepred),
    "smarthealth": ("SmartHealth AI", ("Chest pain is never", "marked as routine"), smarthealth),
    "kdbank": ("KDBank", ("Two payments at once", "can't overdraw"), kdbank),
    "airguard": ("AirGuard TN", ("Live air quality for", "all 38 districts"), airguard),
    "careerzero": ("CAREER//ZERO", ("Topics return just before", "you forget them"), careerzero),
    "puzzle": ("8 Puzzle Solver", ("Same answer from a ninth", "of the search"), puzzle),
}


def figures(c, mode: str) -> None:
    w, h = 400, 116
    for file, (name, finding, draw) in FIGURES.items():
        body = rect(0.5, 0.5, w - 1, h - 1, c.paper, c.line, 1) + text(name, 22, 41, 24, c.ink, font=BOLD)
        body += "".join(text(line, 22, 69 + i * 22, 17, c.grey) for i, line in enumerate(finding))
        body += f'<g transform="translate(266 22)">{draw(c)}</g>'
        picture(HERE / "assets" / f"{file}{mode}.svg", w, h, f"{name}. {' '.join(finding)}.", body)


# ---------------------------------------------------------------- the activity chart
def contributions(token: str) -> tuple[int, list]:
    """The total of the last year, and (first day, contributions) for each week."""
    query = "query($user:String!){user(login:$user){contributionsCollection{contributionCalendar{totalContributions weeks{contributionDays{date contributionCount}}}}}}"
    request = urllib.request.Request(
        "https://api.github.com/graphql",
        json.dumps({"query": query, "variables": {"user": USER}}).encode(),
        {"Authorization": f"Bearer {token}", "Content-Type": "application/json"},
    )
    with urllib.request.urlopen(request, timeout=30) as reply:
        calendar = json.load(reply)["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    weeks = [(date.fromisoformat(w["contributionDays"][0]["date"]), sum(d["contributionCount"] for d in w["contributionDays"])) for w in calendar["weeks"]]
    return calendar["totalContributions"], weeks


def activity(c, total: int, weeks: list, path: Path) -> None:
    """One column for each week."""
    w, h, left, right, base, tall = 960, 270, 34, 926, 218, 130
    step, most = (right - left) / len(weeks), max(max(n for _, n in weeks), 1)
    body = rect(0.75, 0.75, w - 1.5, h - 1.5, c.paper, c.line, 1.5) + text(f"{total} contributions in the last year", left, 48, 30, c.ink, font=BOLD)
    body += wire([(left, base), (right, base)], c.line, 1.5)
    peak, month = max(range(len(weeks)), key=lambda i: weeks[i][1]), None
    for i, (day, n) in enumerate(weeks):
        x, size = left + i * step, max(n / most * tall, 3 if n else 0)
        body += rect(x + 1.5, base - size, step - 3, size, c.mark if i == peak else c.blue) if n else ""
        if day.month != month and day.day <= 7 and i < len(weeks) - 1:
            body += text(f"{day:%b}", x + 1.5, 246, 18, c.grey)
        month = day.month
    label = f"{weeks[peak][1]} in the best week"
    body += text(label, min(max(left + (peak + 0.5) * step, 130), right - 90), base - tall - 10, 19, c.mark, "middle")
    picture(path, w, h, f"{total} contributions in the last year, one column for each week. {label}.", body)


if __name__ == "__main__":
    numbers = contributions(os.environ["GITHUB_TOKEN"]) if sys.argv[1:2] == ["activity"] else None
    for mode, colours in MODES.items():
        if numbers:
            activity(colours, *numbers, Path(sys.argv[2]) / f"activity{mode}.svg")
        else:
            banner(colours, mode)
            figures(colours, mode)
