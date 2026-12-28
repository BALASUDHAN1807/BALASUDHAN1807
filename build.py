"""Draws the pictures on this page.

    pip install fonttools brotli
    python build.py                 the banner, projects, skills and contact, into assets/
    python build.py activity DIR    the activity charts, from GitHub's own numbers (needs GITHUB_TOKEN)

The night scenes are in scenes.py. The results come from the project repositories. The parts with text on the page
itself are drawn twice, for GitHub's light and dark pages.
"""

import json
import os
import sys
import urllib.request
from datetime import date
from pathlib import Path
from types import SimpleNamespace

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.ttLib import TTFont

import scenes

HERE = Path(__file__).parent
USER = "BALASUDHAN1807"
# Midnight black and cobalt blue. page is GitHub's own background, main is cobalt, mark is for what stands out.
MODES = {
    "": SimpleNamespace(page="#FFFFFF", ink="#0A0E17", main="#0047AB", grey="#555D6A", tone="#39414D", line="#C6CCD6", soft="#DFE5EF", mark="#0A0E17"),
    "-dark": SimpleNamespace(page="#0D1117", ink="#F4F6FA", main="#1F5EE8", grey="#9BA4B3", tone="#BCC4D0", line="#333C4B", soft="#1B2740", mark="#F4F6FA"),
}


class Font:
    def __init__(self, file: str):
        font = TTFont(HERE / "fonts" / f"{file}.woff2")
        self.glyphs, self.cmap, self.units = font.getGlyphSet(), font.getBestCmap(), font["head"].unitsPerEm


BOLD, PLAIN, TITLE = Font("ibm-plex-sans-latin-600-normal"), Font("ibm-plex-sans-latin-400-normal"), Font("barlow-condensed-latin-700-italic")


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


def slab(x, y, w, h, fill) -> str:
    """A slanted block, like the panels of a comic."""
    lean = h * 0.21
    return f'<path d="M{x + lean:.1f} {y}H{x + w:.1f}L{x + w - lean:.1f} {y + h}H{x}Z" fill="{fill}"/>'


# ---------------------------------------------------------------- the banner
def banner() -> None:
    w, h, white = 880, 392, "#FFFFFF"
    body = scenes.banner(w, h)
    body += text("Balasudhan R", 37, 135, 88, scenes.COBALT, font=TITLE) + text("Balasudhan R", 33, 131, 88, white, font=TITLE)
    body += slab(34, 154, 250, 31, scenes.COBALT) + text("AI and machine learning", 48, 176, 18.5, white, font=BOLD)
    body += text("Messy signals in, useful software out.", 36, 222, 20, "#E4ECFF")
    body += text("SRM Institute of Science and Technology, 2028", 36, 254, 16.5, "#C4D6FF") + text("Open to internships", 36, 280, 16.5, white, font=BOLD)
    picture(HERE / "assets" / "banner.svg", w, h, "Balasudhan R, AI and machine learning. Messy signals in, useful software out. SRM Institute of Science and Technology, 2028. Open to internships.", body)


# ---------------------------------------------------------------- the projects
# file: name, what it does in two lines, tools, result, what the result means in two lines, scene
PROJECTS = {
    "echogesture": ("EchoGesture", ("Reads 100 American Sign Language words from a", "camera. No video is stored or sent."), "PyTorch, MediaPipe, ONNX, JavaScript", "84.1%", ("of 258 real test", "videos read right"), scenes.hand),
    "wafersense": ("WaferSense AI", ("Finds defects on chip packages, measures them,", "and decides pass, rework or scrap."), "YOLO11, U-Net, FastAPI, Streamlit", "95.1%", ("of 307 generated", "test parts right"), scenes.chip),
    "climatepred": ("ClimatePred AI", ("Predicts tomorrow's highest temperature in six", "Tamil Nadu cities, and shows why."), "XGBoost, scikit-learn, SHAP. Team of five", "1.0 °C", ("average error on", "days it never saw"), scenes.heat),
    "smarthealth": ("SmartHealth AI", ("Turns symptoms into a clear report. The code checks", "the AI's answer. Information, not a diagnosis."), "Python, Flask, a language model on Groq", "4", ("urgency levels, chest", "pain never the lowest"), scenes.pulse),
    "kdbank": ("KDBank", ("An online bank with transfers, statements, one-time", "codes and a staff page. No real money."), "Java 17, Servlets, JSP, SQL, Docker", "1 of 2", ("transfers paid when", "money covers one"), scenes.vault),
    "airguard": ("AirGuard TN", ("Live air quality and a 24-hour forecast, with health", "advice for people at higher risk."), "Python, Flask, JavaScript, Open-Meteo", "38", ("districts, all of", "Tamil Nadu"), scenes.wind),
    "careerzero": ("CAREER//ZERO", ("A placement-prep game that brings a topic back", "just as you start to forget it."), "Python, Pygame, SQLite", "70%", ("memory left when a", "topic comes back"), scenes.street),
    "puzzle": ("8 Puzzle Solver", ("Solves the sliding puzzle in three ways, plays back", "every move and compares them."), "Python, Flask, JavaScript", "1/9", ("of the search that", "BFS needs, with A*"), lambda: scenes.tiles(lambda n, x, y, size: text(n, x, y, size, "#FFFFFF", "middle", BOLD))),
}


def projects(c, mode: str) -> None:
    """Two pictures for each project, side by side: the project (opens the code) and its live demo."""
    w, h, side = 740, 148, 140
    for file, (name, about, tools, result, meaning, scene) in PROJECTS.items():
        lean = 23
        body = f'<clipPath id="panel"><path d="M{lean} 12H184L{184 - lean} 124H0Z"/></clipPath><g clip-path="url(#panel)"><g transform="translate(0 12)">{scene()}</g></g>'
        body += f'<path d="M{lean} 12H184L{184 - lean} 124H0Z" fill="none" stroke="{c.main}" stroke-width="2"/>'
        body += text(name, 200, 40, 32, c.ink, font=TITLE) + "".join(text(line, 200, 68 + i * 21, 16, c.grey) for i, line in enumerate(about)) + text(tools, 200, 119, 14.5, c.tone)
        body += text(result, 598, 51, 42, c.main, font=TITLE) + "".join(text(line, 598, 78 + i * 19, 14.5, c.grey) for i, line in enumerate(meaning)) + rect(0, h - 1, w, 1, c.line)
        picture(HERE / "assets" / f"{file}{mode}.svg", w, h, f"{name}. {' '.join(about)} Result: {result} {' '.join(meaning)}. Built with {tools}.", body)
    picture(HERE / "assets" / f"demo{mode}.svg", side, h, "Live demo", slab(18, 44, 122, 40, c.main) + text("Live demo", 79, 71, 22, "#FFFFFF", "middle", TITLE) + rect(0, h - 1, side, 1, c.line))


def headings(c, mode: str) -> None:
    for file, words in (("work", "Selected work"), ("skill", "Skills, and where I used them"), ("city", "A year of building, one tower a week"), ("talk", "Contact")):
        body = slab(0, 6, 15, 32, c.main) + slab(13, 6, 9, 32, c.main) + text(words, 32, 34, 36, c.ink, font=TITLE)
        picture(HERE / "assets" / f"title-{file}{mode}.svg", 880, 44, words, body)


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
        body += rect(0, y, w, 1, c.line) + text(skill, 0, y + 31, 23, c.ink, font=TITLE) + text(tools, 230, y + 30, 18, c.tone) + text(used, 600, y + 30, 18, c.grey)
    picture(HERE / "assets" / f"skills{mode}.svg", w, 34 + len(SKILLS) * row, " ".join(f"{s}: {t}, used in {u}." for s, t, u in SKILLS), body)


def contact(c, mode: str) -> None:
    for name in ("Email", "LinkedIn", "Portfolio"):
        picture(HERE / "assets" / f"{name.lower()}{mode}.svg", 280, 52, name, slab(0, 0, 280, 52, c.main) + text(name, 140, 35, 27, "#FFFFFF", "middle", TITLE))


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


def activity(total: int, weeks: list, folder: Path) -> None:
    """A city at night with one tower for each week."""
    w, h, base = 880, 270, 236
    step, month = (w - 40) / len(weeks), None
    body = scenes.city(w, h, base, weeks, 122) + text(str(total), 24, 54, 50, "#FFFFFF", font=TITLE)
    body += text("contributions in the last year", 24, 80, 16.5, "#C4D6FF")
    peak = max(range(len(weeks)), key=lambda i: weeks[i][1])
    for i, (day, _) in enumerate(weeks):
        if day.month != month and day.day <= 7 and i < len(weeks) - 1:
            body += text(f"{day:%b}", 21 + i * step, 257, 14.5, "#9FB4E6")
        month = day.month
    label = f"{weeks[peak][1]} in the best week"
    body += text(label, min(max(20 + (peak + 0.5) * step, 90), w - 90), base - 122 - 30, 15.5, "#FFFFFF", "middle", BOLD)
    picture(folder / "activity.svg", w, h, f"{total} contributions in the last year, as a city with one tower for each week. {label}.", body)


if __name__ == "__main__":
    if sys.argv[1:2] == ["activity"]:
        activity(*contributions(os.environ["GITHUB_TOKEN"]), Path(sys.argv[2]))
    else:
        banner()
        for mode, colours in MODES.items():
            for draw in (projects, headings, skills, contact):
                draw(colours, mode)
