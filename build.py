"""Draws the pictures on this page.

    pip install fonttools brotli
    python build.py                 the banner, projects, skills and contact, into assets/
    python build.py activity DIR    the activity charts, from GitHub's own numbers (needs GITHUB_TOKEN)

Every figure shows something real about its project. The numbers come from the project repositories and
are kept in data.json. Each picture is drawn twice, for GitHub's light and dark pages, without a background.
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
# Midnight black and cobalt blue. page is GitHub's own background, main is cobalt, mark is for what stands out.
MODES = {
    "": SimpleNamespace(page="#FFFFFF", ink="#0A0E17", main="#0047AB", grey="#555D6A", tone="#39414D", line="#C6CCD6", soft="#DFE5EF", mark="#0A0E17"),
    "-dark": SimpleNamespace(page="#0D1117", ink="#F4F6FA", main="#1F5EE8", grey="#9BA4B3", tone="#BCC4D0", line="#333C4B", soft="#1B2740", mark="#F4F6FA"),
}


class Font:
    def __init__(self, weight: int):
        font = TTFont(HERE / "fonts" / f"ibm-plex-sans-latin-{weight}-normal.woff2")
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
def surface(c, x0: float, y0: float, size: float) -> str:
    """Ten years of heat in Chennai as a surface: weeks across, years in depth, temperature as height. It turns slowly."""
    days = [v for year in DATA["chennai_daily_high_c"].values() for v in year[:365]]
    years = [days[i : i + 364] for i in range(287, len(days) - 363, 365)]      # from mid October
    weeks = [[sum(y[d : d + 7]) / 7 for d in range(0, 364, 7)] for y in years]
    low, frames, out = min(map(min, weeks)), 24, ""
    pitch = math.radians(27)

    def spot(week, year, value, yaw):
        x, z = week / 51 * 2 - 1, (year / (len(weeks) - 1) * 2 - 1) * 0.62
        a, depth = x * math.cos(yaw) - z * math.sin(yaw), x * math.sin(yaw) + z * math.cos(yaw)
        near = 1 / (1 - depth * 0.14)
        return x0 + a * size * near, y0 + (depth * math.sin(pitch) * size - (value - low) * 7.4 * math.cos(pitch)) * near

    def moves(points):
        steps = [points(math.radians(16) * math.sin(math.tau * k / frames) - math.radians(14)) for k in range(frames + 1)]
        lines = [" ".join(f"{x:.1f},{y:.1f}" for x, y in p) for p in steps]
        return lines[0], f'<animate attributeName="points" values="{";".join(lines)}" dur="40s" repeatCount="indefinite"/>'

    for n, year in enumerate(weeks):      # from the back to the front, each hiding what is behind it
        ridge = lambda yaw: [spot(i, n, v, yaw) for i, v in enumerate(year)]      # noqa: B023, E731
        first, motion = moves(lambda yaw: [*ridge(yaw), spot(51, n, low - 2, yaw), spot(0, n, low - 2, yaw)])      # noqa: B023
        out += f'<polygon points="{first}" fill="{c.page}">{motion}</polygon>'
        first, motion = moves(ridge)
        out += f'<polyline points="{first}" fill="none" stroke="url(#heat)" stroke-width="1.5" stroke-linejoin="round" opacity="{0.45 + 0.55 * n / (len(weeks) - 1):.2f}">{motion}</polyline>'
    return (f'<linearGradient id="heat" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{c.main}"/><stop offset=".3" stop-color="{c.main}"/>'
            f'<stop offset=".68" stop-color="{c.grey}"/><stop offset="1" stop-color="{c.grey}"/></linearGradient>') + out


def banner(c, mode: str) -> None:
    w, h = 880, 300
    body = surface(c, 634, 168, 203)
    body += text("Balasudhan R", -3, 92, 56, c.ink, font=BOLD)
    body += text("Computer science student working in", 0, 134, 21, c.grey) + text("AI and machine learning", 0, 162, 21, c.grey)
    body += rect(0, 196, 36, 3, c.main) + text("SRM Institute of Science and Technology, 2028", 0, 234, 17, c.grey)
    body += text("Open to internships", 0, 260, 17, c.ink, font=BOLD)
    body += text("Weekly heat in Chennai, one line a year, 2015 to 2025", 880, 292, 14, c.grey, "end")
    picture(HERE / "assets" / f"banner{mode}.svg", w, h, "Balasudhan R. Computer science student working in AI and machine learning. SRM Institute of Science and Technology, 2028. Open to internships.", body)


# ---------------------------------------------------------------- the projects: a small figure for each, in a 112 by 72 space
def echogesture(c) -> str:
    """One square for each test video. The outlined ones were read wrong."""
    right, videos = DATA["echogesture"]["right"], DATA["echogesture"]["videos"]
    return "".join(
        rect(i % 22 * 5.1, 6 + i // 22 * 5.1, 4, 4, c.main) if i < right else rect(i % 22 * 5.1 + 0.5, 6.5 + i // 22 * 5.1, 3, 3, "none", c.mark, 1)
        for i in range(videos)
    )


def wafersense(c) -> str:
    """What each part should get, against what the program decided: pass, rework, scrap. The diagonal is right."""
    return "".join(rect(8 + k * 33, 1 + r * 24, 31, 22, c.main if r == k else c.soft) for r in range(3) for k in range(3))


def climatepred(c) -> str:
    """The average mistake in six cities: the model (filled) and the guess "same as today" (ring)."""
    out = ""
    for i, (model, guess) in enumerate(DATA["city_error_c"].values()):
        y, a, b = 6 + i * 12, *(6 + (v - 0.8) / 0.55 * 102 for v in (model, guess))
        out += wire([(0, y), (112, y)], c.soft, 1) + wire([(a, y), (b, y)], c.line, 2.5) + circle(b, y, 3, c.page, c.mark, 1.4) + circle(a, y, 3.6, c.main)
    return out


def smarthealth(c) -> str:
    """The four answers, from routine to emergency. The first two are closed for chest pain."""
    return "".join(rect(0.75, 1.75 + i * 18, 32 + i * 26, 12.5, "none", c.line, 1.5) if i < 2 else rect(0, 1 + i * 18, 34 + i * 26, 14, c.main) for i in range(4))


def kdbank(c) -> str:
    """Two payments at the same moment: the first is paid, the second waits and is refused."""
    return (rect(0, 10, 54, 20, c.main) + rect(0.75, 42.75, 52.5, 18.5, "none", c.line, 1.5, ' stroke-dasharray="4 3"')
            + rect(56.75, 42.75, 54.5, 18.5, "none", c.mark, 1.6) + wire([(55, 2), (55, 70)], c.line, 1))


def airguard(c) -> str:
    """The 38 districts, each at its real place."""
    return "".join(circle(56 + (lon - 78.5) * 14, 2 + (13.2 - lat) * 13.6, 2.6, c.mark if name == "Chennai" else c.main) for name, lat, lon in DATA["districts"])


def careerzero(c) -> str:
    """The game's own formula for 20 days: what you remember, falling until the next review."""
    def spot(day, kept):
        return day / 20 * 112, 4 + (1 - kept) * 66

    line, day = [], 0.0
    for wait in (1, 2, 3, 7, 21):
        line += [spot(day + wait * i / 40, 0.7 ** (i / 40)) for i in range(41) if day + wait * i / 40 <= 20]
        day += wait
    alone = [spot(d / 4, 0.7 ** (d / 4)) for d in range(81)]
    return wire([(0, 71), (112, 71)], c.line, 1) + wire(alone, c.mark, 1.6, ' stroke-dasharray="4 3"') + wire(line, c.main, 2.2)


def puzzle(c) -> str:
    """Positions looked at for every move from the start of the hardest board: BFS behind, A* in front."""
    steps, out = DATA["puzzle_positions_by_step"], wire([(0, 71), (112, 71)], c.line, 1)
    for i in range(32):
        for k, colour in (("bfs", c.line), ("astar", c.main)):
            tall = steps[k][i] / max(steps["bfs"]) * 66
            out += rect(i * 3.5, 70.5 - tall, 2.8, tall, colour)
    return out


# file: name, what it does in two lines, tools, result, what the result means in two lines, figure
PROJECTS = {
    "echogesture": ("EchoGesture", ("Reads 100 American Sign Language words from a", "camera. No video is stored or sent."), "PyTorch, MediaPipe, ONNX, JavaScript", "84.1%", ("of 258 real test", "videos read right"), echogesture),
    "wafersense": ("WaferSense AI", ("Finds defects on chip packages, measures them,", "and decides pass, rework or scrap."), "YOLO11, U-Net, FastAPI, Streamlit", "95.1%", ("of 307 generated", "test parts right"), wafersense),
    "climatepred": ("ClimatePred AI", ("Predicts tomorrow's highest temperature in six", "Tamil Nadu cities, and shows why."), "XGBoost, scikit-learn, SHAP. Team of five", "1.0 °C", ("average error on", "days it never saw"), climatepred),
    "smarthealth": ("SmartHealth AI", ("Turns symptoms into a clear report. The code checks", "the AI's answer. Information, not a diagnosis."), "Python, Flask, a language model on Groq", "4", ("urgency levels, chest", "pain never the lowest"), smarthealth),
    "kdbank": ("KDBank", ("An online bank with transfers, statements, one-time", "codes and a staff page. No real money."), "Java 17, Servlets, JSP, SQL, Docker", "1 of 2", ("transfers paid when", "money covers one"), kdbank),
    "airguard": ("AirGuard TN", ("Live air quality and a 24-hour forecast, with health", "advice for people at higher risk."), "Python, Flask, JavaScript, Open-Meteo", "38", ("districts, all of", "Tamil Nadu"), airguard),
    "careerzero": ("CAREER//ZERO", ("A placement-prep game that brings a topic back", "just as you start to forget it."), "Python, Pygame, SQLite", "70%", ("memory left when a", "topic comes back"), careerzero),
    "puzzle": ("8 Puzzle Solver", ("Solves the sliding puzzle in three ways, plays back", "every move and compares them."), "Python, Flask, JavaScript", "1/9", ("of the search that", "BFS needs, with A*"), puzzle),
}


def projects(c, mode: str) -> None:
    """Two pictures for each project, side by side: the project (opens the code) and its live demo."""
    w, h, side = 740, 148, 140
    for file, (name, about, tools, result, meaning, draw) in PROJECTS.items():
        body = text(name, 0, 34, 27, c.ink, font=BOLD)
        body += "".join(text(line, 0, 63 + i * 23, 17.5, c.grey) for i, line in enumerate(about)) + text(tools, 0, 118, 15.5, c.tone)
        body += f'<g transform="translate(436 32)">{draw(c)}</g>'
        body += text(result, 590, 46, 32, c.ink) + "".join(text(line, 590, 74 + i * 20, 15.5, c.grey) for i, line in enumerate(meaning))
        body = f'<g transform="translate(0 7)">{body}</g>' + rect(0, h - 1, w, 1, c.line)
        picture(HERE / "assets" / f"{file}{mode}.svg", w, h, f"{name}. {' '.join(about)} Result: {result} {' '.join(meaning)}. Built with {tools}.", body)
    button = rect(0, h - 1, side, 1, c.line) + rect(18, 39, 122, 40, c.main) + text("Live demo", 79, 65, 16.5, "#FFFFFF", "middle", BOLD)
    picture(HERE / "assets" / f"demo{mode}.svg", side, h, "Live demo", button)


# ---------------------------------------------------------------- skills and contact
SKILLS = (
    ("Computer vision", "YOLO11, U-Net, MediaPipe, OpenCV", "WaferSense AI, EchoGesture"),
    ("Machine learning", "PyTorch, scikit-learn, XGBoost, SHAP", "EchoGesture, ClimatePred AI"),
    ("Python back ends", "Flask, FastAPI", "AirGuard TN, SmartHealth AI"),
    ("Java", "Servlets, JSP, JUnit, Maven", "KDBank"),
    ("Databases", "MySQL, PostgreSQL, SQLite", "KDBank, CAREER//ZERO"),
    ("Shipping", "Docker, GitHub Actions, Vercel, Render", "KDBank, AirGuard TN"),
)


def skills(c, mode: str) -> None:
    row, w = 46, 880
    body = text("Skill", 0, 20, 15, c.grey) + text("Tools", 230, 20, 15, c.grey) + text("Used in", 600, 20, 15, c.grey)
    for i, (skill, tools, used) in enumerate(SKILLS):
        y = 34 + i * row
        body += rect(0, y, w, 1, c.line) + text(skill, 0, y + 30, 18, c.ink, font=BOLD) + text(tools, 230, y + 30, 18, c.tone) + text(used, 600, y + 30, 18, c.grey)
    picture(HERE / "assets" / f"skills{mode}.svg", w, 34 + len(SKILLS) * row, " ".join(f"{s}: {t}, used in {u}." for s, t, u in SKILLS), body)


def contact(c, mode: str) -> None:
    for name in ("Email", "LinkedIn", "Portfolio"):
        picture(HERE / "assets" / f"{name.lower()}{mode}.svg", 280, 52, name, rect(0, 0, 280, 52, c.main) + text(name, 140, 32, 18, "#FFFFFF", "middle", BOLD))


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


def activity(c, mode: str, total: int, weeks: list, folder: Path) -> None:
    """One column for each week."""
    w, h, base, tall = 880, 218, 180, 108
    step, most = w / len(weeks), max(max(n for _, n in weeks), 1)
    body = text(str(total), 0, 32, 32, c.ink) + text("contributions in the last year", 10 + 19.4 * len(str(total)), 32, 17.5, c.grey) + rect(0, base, w, 1, c.line)
    peak, month = max(range(len(weeks)), key=lambda i: weeks[i][1]), None
    for i, (day, n) in enumerate(weeks):
        x, size = i * step, max(n / most * tall, 2 if n else 0)
        body += rect(x + 2.5, base - size, step - 5, size, c.mark if i == peak else c.main) if n else ""
        if day.month != month and day.day <= 7 and i < len(weeks) - 1:
            body += text(f"{day:%b}", x + 2, 206, 15.5, c.grey)
        month = day.month
    label = f"{weeks[peak][1]} in the best week"
    body += text(label, min(max((peak + 0.5) * step, 80), w - 80), base - tall - 10, 15.5, c.ink, "middle")
    picture(folder / f"activity{mode}.svg", w, h, f"{total} contributions in the last year, one column for each week. {label}.", body)


if __name__ == "__main__":
    numbers = contributions(os.environ["GITHUB_TOKEN"]) if sys.argv[1:2] == ["activity"] else None
    for mode, colours in MODES.items():
        if numbers:
            activity(colours, mode, *numbers, Path(sys.argv[2]))
        else:
            for draw in (banner, projects, skills, contact):
                draw(colours, mode)
