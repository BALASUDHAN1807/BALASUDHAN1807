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


# ---------------------------------------------------------------- the project figures, inside x 24 to 376 and y 66 to 232
def echogesture(c) -> str:
    """One square for each test video."""
    right, videos = DATA["echogesture"]["right"], DATA["echogesture"]["videos"]
    return "".join(
        rect(24 + i % 26 * 13.6, 74 + i // 26 * 15, 11, 11, c.blue) if i < right else rect(25 + i % 26 * 13.6, 75 + i // 26 * 15, 9, 9, "none", c.mark, 2)
        for i in range(videos)
    )


def wafersense(c) -> str:
    """What each part should get, against what the program decided."""
    names, most, out = ("Pass", "Rework", "Scrap"), 130, ""
    for r, row in enumerate(DATA["wafer_matrix"]):
        out += text(names[r], 98, 117 + r * 46, 18, c.grey, "end") + text(names[r], 152 + r * 90, 80, 18, c.grey, "middle")
        for k, n in enumerate(row):
            x, y, good = 108 + k * 90, 90 + r * 46, r == k
            out += rect(x, y, 88, 44, c.blue if good else c.soft) + text(str(n), x + 44, y + 30, 22, c.paper if good else c.mark, "middle", BOLD)
    return out


def climatepred(c) -> str:
    """The average mistake in each city: the model, and the guess "same as today"."""
    out = ""
    for i, (city, (model, guess)) in enumerate(DATA["city_error_c"].items()):
        y = 76 + i * 26
        a, b = (150 + (v - 0.8) / 0.55 * 205 for v in (model, guess))
        out += text(city, 134, y + 6, 18, c.grey, "end") + wire([(146, y), (376, y)], c.soft, 1.5) + wire([(a, y), (b, y)], c.line, 5)
        out += circle(b, y, 6, c.paper, c.mark, 2.6) + circle(a, y, 7, c.blue)
        if i == 0:
            out += rect(b + 10, y - 9, 96, 18, c.paper) + text("simple guess", b + 14, y + 6, 17, c.mark)
        if i == 5:
            out += rect(a - 64, y - 9, 54, 18, c.paper) + text("model", a - 14, y + 6, 17, c.blue, "end")
    return out + text("0.8 °C off", 146, 236, 15, c.grey) + text("1.35 °C off", 376, 236, 15, c.grey, "end")


def smarthealth(c) -> str:
    """The four answers. The first two are closed for chest pain."""
    out = ""
    for i, name in enumerate(("Routine", "Monitor", "See a doctor", "Emergency")):
        y, shut = 70 + i * 41, i < 2
        out += rect(25, y + 1, 208, 32, "none", c.line, 2) if shut else rect(24, y, 210, 34, c.blue)
        out += text(name, 38, y + 23, 19, c.grey if shut else c.paper)
        if shut:
            out += wire([(34, y + 17), (42 + 9.2 * len(name), y + 17)], c.mark, 2)
    out += wire([(252, 152), (262, 152), (262, 227), (252, 227)], c.mark, 2.4)
    return out + text("chest pain", 274, 185, 19, c.mark) + text("starts here", 274, 206, 19, c.mark)


def kdbank(c) -> str:
    """Two payments of 800 from an account with 1,000, sent at the same moment."""
    out = text("Account: 1,000", 24, 84, 19, c.grey) + wire([(120, 98), (120, 228)], c.line, 1.5)
    out += text("Pay 800", 106, 132, 19, c.grey, "end") + rect(120, 108, 118, 38, c.blue) + text("paid", 179, 133, 19, c.paper, "middle", BOLD)
    out += text("Pay 800", 106, 196, 19, c.grey, "end") + rect(121, 173, 116, 36, "none", c.line, 2, ' stroke-dasharray="6 5"') + text("waits", 179, 197, 19, c.grey, "middle")
    out += wire([(238, 98), (238, 228)], c.line, 1.5) + rect(239.5, 173.5, 118, 35, "none", c.mark, 2.4) + text("refused", 298, 197, 19, c.mark, "middle", BOLD)
    return out + text("200 left", 252, 133, 19, c.grey)


def airguard(c) -> str:
    """The 38 districts, each at its real place."""
    places, out = {}, ""
    for name, lat, lon in DATA["districts"]:
        places[name] = (200 + (lon - 78.5) * 31.5 * 0.98, 66 + (13.2 - lat) * 31.5)
        out += circle(*places[name], 4.6, c.blue)
    for name, side in (("Chennai", 1), ("Coimbatore", -1), ("Nagapattinam", 1), ("Kanyakumari", -1)):
        x, y = places[name]
        out += circle(x, y, 6.4, c.mark) + text(name, x + 14 * side, y + 6, 18, c.grey, "start" if side > 0 else "end")
    return out


def careerzero(c) -> str:
    """The game's own formula: what you remember, falling until the next review."""
    waits = (1, 2, 3, 7, 21)

    def spot(day, kept):
        return 58 + day / 20 * 318, 82 + (1 - kept) * 136

    line, dots, day = [], "", 0.0
    for wait in waits:
        for i in range(41):
            if day + wait * i / 40 <= 20:
                line.append(spot(day + wait * i / 40, 0.7 ** (i / 40)))
        day += wait
        if day <= 20:
            dots += circle(*spot(day, 1), 5.5, c.blue)
    alone = [spot(d / 4, 0.7 ** (d / 4)) for d in range(81)]
    out = wire([(58, 74), (58, 218), (376, 218)], c.line, 1.5) + text("100%", 50, 88, 16, c.grey, "end") + text("0", 50, 222, 16, c.grey, "end")
    out += wire(alone, c.mark, 2.4, ' stroke-dasharray="6 5"') + wire(line, c.blue, 3) + dots
    return out + text("with reviews", 376, 154, 18, c.blue, "end") + text("without", 176, 186, 18, c.mark) + text("20 days", 376, 236, 16, c.grey, "end")


def puzzle(c) -> str:
    """How many positions each search looks at, for every move away from the start of the hardest board."""
    steps, out = DATA["puzzle_positions_by_step"], wire([(24, 222), (376, 222)], c.line, 1.5)
    most = max(steps["bfs"])
    for i in range(32):
        a, b = (steps[k][i] / most * 148 for k in ("bfs", "astar"))
        x = 24 + i * 11
        out += rect(x, 222 - a, 9.4, a, c.line) + rect(x, 222 - b, 9.4, b, c.blue)
    out += text("BFS looks at", 24, 92, 18, c.grey) + text("181,439", 24, 114, 22, c.grey, font=BOLD)
    out += text("moves from the start", 376, 240, 15, c.grey, "end")
    return out + text("A* looks at", 24, 150, 18, c.blue) + text("20,291", 24, 172, 22, c.blue, font=BOLD)


FIGURES = {
    "echogesture": ("EchoGesture", "217 of 258 test videos read correctly", echogesture),
    "wafersense": ("WaferSense AI", "292 of 307 test parts judged correctly", wafersense),
    "climatepred": ("ClimatePred AI", "Closer than a simple guess in all six cities", climatepred),
    "smarthealth": ("SmartHealth AI", "Chest pain is never marked as routine", smarthealth),
    "kdbank": ("KDBank", "Two payments at once can't overdraw", kdbank),
    "airguard": ("AirGuard TN", "Live air quality for all 38 districts", airguard),
    "careerzero": ("CAREER//ZERO", "Topics return just before you forget them", careerzero),
    "puzzle": ("8 Puzzle Solver", "Same answer from a ninth of the search", puzzle),
}


def figures(c, mode: str) -> None:
    w, h = 400, 290
    for file, (name, finding, draw) in FIGURES.items():
        body = rect(0.75, 0.75, w - 1.5, h - 1.5, c.paper, c.line, 1.5) + text(name, 24, 44, 28, c.ink, font=BOLD)
        body += draw(c) + text(finding, 24, 268, 19, c.ink)
        picture(HERE / "assets" / f"{file}{mode}.svg", w, h, f"{name}. {finding}.", body)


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
