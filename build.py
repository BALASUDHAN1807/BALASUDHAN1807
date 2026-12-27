"""Draws the pictures on this page.

    pip install fonttools brotli
    python build.py                    the banner and the project tiles, into assets/
    python build.py activity OUT.svg   the activity signal, from GitHub's own numbers (needs GITHUB_TOKEN)

The page is an assistant's display. In the banner a messy signal settles down and becomes a name. The nine
tiles are cut from one big dial: eight projects go round the assistant in the middle.
"""

import json
import math
import os
import sys
import urllib.request
from datetime import date
from pathlib import Path

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.ttLib import TTFont

HERE = Path(__file__).parent
USER = "BALASUDHAN1807"
DEEP, PANEL, LINE = "#06141D", "#0B2230", "#1D5068"
CYAN, PALE, AMBER = "#4CCDF2", "#DDF5FD", "#FFB84D"

FONT = TTFont(HERE / "fonts" / "chakra-petch-600.woff2")
GLYPHS, CMAP, UNITS = FONT.getGlyphSet(), FONT.getBestCmap(), FONT["head"].unitsPerEm


def letters(words: str, x: float, y: float, size: float, anchor: str = "middle", more: str = "") -> list[tuple[float, str]]:
    """Each letter as a shape, because GitHub does not load fonts for pictures. Gives (centre, svg) pairs."""
    scale = size / UNITS
    widths = [GLYPHS[CMAP[ord(c)]].width * scale for c in words]
    at = x - sum(widths) * {"start": 0, "middle": 0.5, "end": 1}[anchor]
    out = []
    for c, width in zip(words, widths):
        pen = SVGPathPen(GLYPHS, ntos=lambda v: f"{v:.0f}")
        GLYPHS[CMAP[ord(c)]].draw(pen)
        if pen.getCommands():
            out.append((at + width / 2, f'<path{more} transform="translate({at:.1f} {y:.1f}) scale({scale:.4f} {-scale:.4f})" d="{pen.getCommands()}"/>'))
        at += width
    return out


def text(words: str, x: float, y: float, size: float, fill: str, anchor: str = "middle") -> str:
    return f'<g fill="{fill}">{"".join(s for _, s in letters(words, x, y, size, anchor))}</g>'


def circle(x, y, r, fill="none", stroke="none", width=0, more="") -> str:
    line = f' stroke="{stroke}" stroke-width="{width}"' if width else ""
    return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="{fill}"{line}{more}/>'


def rect(x, y, w, h, fill, r=0, stroke="none", width=0) -> str:
    line = f' stroke="{stroke}" stroke-width="{width}"' if width else ""
    return f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{r}" fill="{fill}"{line}/>'


def wire(points, stroke=CYAN, width=3.0, more="") -> str:
    path = " ".join(f"{x:.1f},{y:.1f}" for x, y in points)
    return f'<polyline points="{path}" fill="none" stroke="{stroke}" stroke-width="{width}" stroke-linecap="round" stroke-linejoin="round"{more}/>'


def shape(points, fill="none", stroke=CYAN, width=3.0) -> str:
    return f'<polygon points="{" ".join(f"{x:.1f},{y:.1f}" for x, y in points)}" fill="{fill}" stroke="{stroke}" stroke-width="{width}" stroke-linejoin="round"/>'


def arc(x, y, r, start, end, stroke, width) -> str:
    """Part of a ring, clockwise from ``start`` to ``end`` in degrees. 0 is at the top."""
    a, b = math.radians(start - 90), math.radians(end - 90)
    big = int(end - start > 180)
    return (f'<path d="M{x + r * math.cos(a):.1f} {y + r * math.sin(a):.1f}A{r:.1f} {r:.1f} 0 {big} 1 {x + r * math.cos(b):.1f} {y + r * math.sin(b):.1f}" '
            f'fill="none" stroke="{stroke}" stroke-width="{width}"/>')  # fmt: skip


def ticks(x, y, r, length, count, stroke, width) -> str:
    out = ""
    for i in range(count):
        a, long = math.tau * i / count, length * (1.8 if i % 5 == 0 else 1)
        out += f"M{x + r * math.cos(a):.1f} {y + r * math.sin(a):.1f}L{x + (r + long) * math.cos(a):.1f} {y + (r + long) * math.sin(a):.1f}"
    return f'<path d="{out}" stroke="{stroke}" stroke-width="{width}"/>'


def corners(x, y, w, h, arm, stroke=CYAN, width=2.5) -> str:
    a, b = x + w, y + h
    return "".join(wire(p, stroke, width) for p in (
        [(x, y + arm), (x, y), (x + arm, y)], [(a - arm, y), (a, y), (a, y + arm)], [(a, b - arm), (a, b), (a - arm, b)], [(x + arm, b), (x, b), (x, b - arm)]))  # fmt: skip


GLOW = '<filter id="glow" x="-40%" y="-60%" width="180%" height="220%"><feGaussianBlur stdDeviation="7"/></filter>'
TURN = "@keyframes turn{to{transform:rotate(360deg)}}@keyframes back{to{transform:rotate(-360deg)}}@keyframes breathe{50%{opacity:.55}}"


def picture(path: Path, width: float, height: float, title: str, body: str, style: str = "", defs: str = "") -> None:
    path.parent.mkdir(exist_ok=True)
    # Without motion every picture shows its finished state
    style = f"<style>@media (prefers-reduced-motion:no-preference){{{style}}}</style>" if style else ""
    path.write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width:g} {height:g}" role="img" aria-label="{title}"><title>{title}</title>'
        f"{style}<defs>{GLOW}{defs}</defs>{body}</svg>\n"
    )


def assistant(x, y, r) -> tuple[str, str]:
    """The assistant: a bright centre and rings that turn. Gives the drawing and its motion."""
    body = circle(x, y, r * 0.5, CYAN, more=' opacity=".35" filter="url(#glow)"')
    # One part of the ring for each project
    ring = "".join(arc(x, y, r, 45 * i + 4, 45 * i + 41, CYAN if i else AMBER, r * 0.07) for i in range(8))
    body += f'<g class="a">{ring}</g><g class="b">{ticks(x, y, r * 0.76, r * 0.05, 60, CYAN, 1.5)}</g>'
    body += f'<g class="c">{arc(x, y, r * 0.62, 20, 150, PALE, 2)}{arc(x, y, r * 0.62, 200, 330, PALE, 2)}</g>'
    body += circle(x, y, r * 0.46, PANEL, CYAN, 2) + f'<g class="d">{circle(x, y, r * 0.3, CYAN)}{circle(x, y, r * 0.2, PALE)}</g>'
    spin = "".join(f".{c}{{transform-origin:{x:g}px {y:g}px;animation:{how} {s}s linear infinite}}" for c, how, s in (("a", "turn", 60), ("b", "back", 90), ("c", "turn", 14)))
    return body, TURN + spin + ".d{animation:breathe 4s ease-in-out infinite}"


# ---------------------------------------------------------------- the banner
def banner() -> None:
    w, h, left, right, middle = 960, 260, 262, 922, 104
    body = rect(1, 1, w - 2, h - 2, DEEP, 10, LINE, 2)
    dial, style = assistant(130, 130, 98)
    body += dial + wire([(232, 130), (244, 130), (256, 118)], LINE, 2)

    # The messy signal: many waves at once, with sharp jumps
    noisy = []
    for i in range(221):
        t = i / 220
        wild = math.sin(i * 0.9) * 0.5 + math.sin(i * 2.3 + 1) * 0.35 + math.sin(i * 0.37 + 2) * 0.5 + (0.9 if i % 29 == 0 else 0) - (0.8 if i % 37 == 5 else 0)
        noisy.append((left + t * (right - left), middle + 46 * wild * math.sin(math.pi * t) ** 0.6))
    body += f'<g id="noise" opacity="0">{wire(noisy, AMBER, 2.2)}</g>'

    name = letters("Balasudhan R", left - 5, 132, 102, "start", ' pathLength="1"')
    glow = "".join(s for _, s in name)
    body += f'<g id="glow1" fill="{CYAN}" filter="url(#glow)" opacity=".45">{glow}</g><g id="fill" fill="{PALE}">{glow}</g>'
    style += "@keyframes trace{from{stroke-dashoffset:1}to{stroke-dashoffset:0}}"
    for i, (x, s) in enumerate(name):
        body += f'<g id="n{i}" fill="none" stroke="{CYAN}" stroke-width="16" stroke-dasharray="1">{s}</g>'
        style += f"#n{i}{{animation:trace 1.1s {1.5 + 0.9 * (x - left) / (right - left):.2f}s ease-out backwards}}"

    # The same signal afterwards: one calm wave
    period = 66
    calm = [(left - period + i * 3, 176 + 9 * math.sin(math.tau * i * 3 / period)) for i in range(int((right - left + 2 * period) / 3))]
    body += f'<g clip-path="url(#band)"><g id="calm">{wire(calm, CYAN, 2.5)}</g></g>'
    body += text("Messy signals in, useful software out.", left, 224, 25, CYAN, "start")
    style += (
        "@keyframes settle{0%{opacity:0;transform:scaleY(.2)}12%,55%{opacity:1;transform:scaleY(1)}65%{transform:scaleY(.7)}72%{transform:scaleY(1.1)}100%{opacity:0;transform:scaleY(0)}}"
        f"#noise{{transform-origin:0 {middle}px;animation:settle 2.2s ease-in-out both}}"
        "@keyframes show{from{opacity:0}}#fill{animation:show .8s 2.9s backwards}#glow1{animation:show 1.2s 3s backwards}"
        f"@keyframes flow{{to{{transform:translateX({period}px)}}}}#calm{{animation:show .8s 2.6s backwards,flow 3s linear infinite}}"
    )
    defs = f'<clipPath id="band"><rect x="{left}" y="150" width="{right - left}" height="52"/></clipPath>'
    picture(HERE / "assets" / "banner.svg", w, h, "Balasudhan R. Messy signals in, useful software out.", body, style, defs)


# ---------------------------------------------------------------- what each project looks like, around 0, 0
def hand() -> str:
    """The 21 points that MediaPipe finds in a hand."""
    p = [(0, 74), (-30, 54), (-52, 28), (-68, 6), (-82, -12), (-27, -8), (-34, -40), (-38, -58), (-41, -74), (-4, -14), (-5, -48),
         (-5, -68), (-5, -86), (18, -9), (23, -42), (26, -60), (28, -76), (38, 4), (48, -20), (54, -35), (59, -49)]  # fmt: skip
    bones = [[0, 1, 2, 3, 4], [0, 5, 6, 7, 8], [9, 10, 11, 12], [13, 14, 15, 16], [0, 17, 18, 19, 20], [5, 9, 13, 17]]
    tips = {4, 8, 12, 16, 20}
    return "".join(wire([p[i] for i in b]) for b in bones) + "".join(circle(x, y, 8 if i in tips else 5, AMBER if i in tips else DEEP, CYAN, 0 if i in tips else 3) for i, (x, y) in enumerate(p))


def chip() -> str:
    pins = "".join(wire(p) for i in range(5) for k in [-40 + 20 * i] for p in ([(k, -54), (k, -74)], [(k, 54), (k, 74)], [(-54, k), (-74, k)], [(54, k), (74, k)]))
    grid = "".join(wire([(-54, k), (54, k)], LINE, 1.5) + wire([(k, -54), (k, 54)], LINE, 1.5) for k in (-27, 0, 27))
    return pins + rect(-54, -54, 108, 108, PANEL, 3) + grid + rect(-54, -54, 108, 108, "none", 3, CYAN, 3) + corners(-22, -34, 58, 72, 13, AMBER, 4) + wire([(-6, -20), (9, -6), (3, 6), (22, 24)], AMBER, 5)


def coin() -> str:
    out = circle(0, 0, 78, "none", CYAN, 3) + ticks(0, 0, 60, 6, 60, CYAN, 2) + circle(0, 0, 50, PANEL, CYAN, 2)
    return out + f'<path d="M-22-30H23M-22-12H23M-22-30H-7A18 18 0 0 1-7 6H-21L13 35" fill="none" stroke="{AMBER}" stroke-width="7" stroke-linecap="square"/>'


def heat() -> str:
    out = circle(0, -8, 34, PANEL, AMBER, 4)
    for i in range(24):  # each ray is one hour of the day, longest in the afternoon
        a, r = math.tau * i / 24 - math.pi / 2, 46 + 11 * (1 + math.cos(math.tau * (i - 15) / 24))
        out += wire([(46 * math.cos(a), -8 + 46 * math.sin(a)), ((r + 4) * math.cos(a), -8 + (r + 4) * math.sin(a))], AMBER if 11 <= i <= 19 else CYAN, 3.5)
    blocks = ((-78, 24, 34), (-50, 28, 56), (-18, 20, 30), (6, 26, 48), (36, 22, 66), (62, 18, 38))
    out += "".join(rect(x, 80 - tall, wide, tall, DEEP, 0, CYAN, 2.5) for x, wide, tall in blocks) + wire([(-86, 80), (86, 80)])
    return out + "".join(wire([(x + 7, 91 - tall + 11 * k), (x + wide - 7, 91 - tall + 11 * k)], CYAN, 2) for x, wide, tall in blocks for k in range(int(tall // 15)))


def districts() -> str:
    """38 lights, one for each district of Tamil Nadu."""
    out = circle(0, 0, 84, "none", LINE, 2) + circle(0, 0, 56, "none", LINE, 2) + circle(0, 0, 28, "none", LINE, 2)
    for i in range(38):
        r, a = 12.6 * math.sqrt(i + 0.5), i * math.radians(137.508)
        out += circle(r * math.cos(a), r * math.sin(a), 6.5, AMBER if i % 9 == 4 else CYAN)
    return out


def pulse() -> str:
    cross = [(-26, -78), (26, -78), (26, -26), (78, -26), (78, 26), (26, 26), (26, 78), (-26, 78), (-26, 26), (-78, 26), (-78, -26), (-26, -26)]
    return shape(cross, PANEL) + wire([(-66, 0), (-34, 0), (-20, -22), (-2, 44), (16, -50), (30, 0), (66, 0)], AMBER, 5.5)


def zero() -> str:
    """The zero of CAREER//ZERO, with its five districts on the way round."""
    ring = f'<ellipse rx="62" ry="82" fill="{PANEL}" stroke="{CYAN}" stroke-width="3"/><ellipse rx="42" ry="62" fill="{DEEP}" stroke="{CYAN}" stroke-width="3"/>'
    stops = "".join(circle(52 * math.sin(math.tau * i / 5), -72 * math.cos(math.tau * i / 5), 6, PALE) for i in range(5))
    return ring + stops + "".join(wire([(-26 + k, 28), (4 + k, -28)], AMBER, 8) for k in (0, 22))


def board() -> str:
    out = ""
    for i, number in enumerate("12345678"):
        a, b, hot = -75 + i % 3 * 51, -75 + i // 3 * 51, number == "8"  # the 8 has just moved
        out += rect(a, b, 47, 47, AMBER if hot else PANEL, 3, "none" if hot else CYAN, 0 if hot else 2.5) + text(number, a + 23.5, b + 34, 32, DEEP if hot else PALE)
    return out + corners(27, 27, 47, 47, 10, LINE, 2.5)


# ---------------------------------------------------------------- the tiles
SIZE, PITCH = 300, 310  # a tile, and a tile with the gap that GitHub leaves


def tile(name: str, label: str, spot: tuple[int, int], art: str = "") -> None:
    """``spot`` is the place in the 3 by 3 dial, counted from the middle."""
    x, y = SIZE / 2, 128
    cx, cy = SIZE / 2 - spot[0] * PITCH, SIZE / 2 - spot[1] * PITCH  # the middle of the dial, seen from this tile
    rings = circle(cx, cy, 196, "none", LINE, 2) + ticks(cx, cy, 206, 7, 180, LINE, 2)
    rings += circle(cx, cy, 330, "none", LINE, 2) + "".join(arc(cx, cy, 344, 45 * i + 6, 45 * i + 39, LINE, 7) for i in range(8)) + circle(cx, cy, 448, "none", LINE, 2)
    body, style = rect(0, 0, SIZE, SIZE, DEEP) + rings, ""
    if art:
        body += circle(x, y, 104, DEEP, LINE, 2) + f'<g transform="translate({x} {y})">{art}</g>'
        body += rect(20, 244, 260, 56 if spot[1] == 1 else 40, DEEP) + text(label, x, 272, 29, PALE)
        body += corners(10, 10, SIZE - 20, SIZE - 20, 22)
    else:
        dial, style = assistant(150, 126, 100)
        body += circle(150, 126, 116, DEEP) + dial + rect(10, 240, 280, 46, DEEP) + text(label, x, 272, 29, CYAN)
    clip = f'<clipPath id="t"><rect width="{SIZE}" height="{SIZE}" rx="8"/></clipPath>'
    picture(HERE / "assets" / f"{name}.svg", SIZE, SIZE, label, f'<g clip-path="url(#t)">{body}</g>', style, clip)


def tiles() -> None:
    tile("echogesture", "EchoGesture", (-1, -1), hand())
    tile("wafersense", "WaferSense AI", (0, -1), chip())
    tile("kdbank", "KDBank", (1, -1), coin())
    tile("climatepred", "ClimatePred AI", (-1, 0), heat())
    tile("all", "All my repositories", (0, 0))
    tile("airguard", "AirGuard TN", (1, 0), districts())
    tile("smarthealth", "SmartHealth AI", (-1, 1), pulse())
    tile("careerzero", "CAREER//ZERO", (0, 1), zero())
    tile("puzzle", "8 Puzzle Solver", (1, 1), board())


# ---------------------------------------------------------------- the activity signal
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


def activity(total: int, weeks: list, path: Path) -> None:
    """Each week is one line, longer both ways when there was more work, like a voice on a screen."""
    w, h, left, right, middle, reach = 960, 270, 34, 926, 146, 72
    step, most = (right - left) / len(weeks), max(max(n for _, n in weeks), 1)
    body = rect(1, 1, w - 2, h - 2, DEEP, 10, LINE, 2) + text(f"{total} contributions in the last year", left, 48, 30, PALE, "start")
    body += wire([(left, middle), (right, middle)], LINE, 2)
    peak, month = max(range(len(weeks)), key=lambda i: weeks[i][1]), None
    for i, (day, n) in enumerate(weeks):
        x, size = left + (i + 0.5) * step, max(n / most * reach, 4 if n else 1.5)
        body += wire([(x, middle - size), (x, middle + size)], AMBER if i == peak and n else CYAN if n else LINE, 6)
        if day.month != month and day.day <= 7 and i < len(weeks) - 1:
            body += text(f"{day:%b}", left + i * step, 246, 17, "#8FB6C6", "start")
        month = day.month
    label = f"{weeks[peak][1]} in the best week"
    body += text(label, right, 48, 19, AMBER, "end")
    picture(path, w, h, f"{total} contributions in the last year, one line for each week. {label}.", body)


if __name__ == "__main__":
    if sys.argv[1:2] == ["activity"]:
        activity(*contributions(os.environ["GITHUB_TOKEN"]), Path(sys.argv[2]))
    else:
        banner()
        tiles()
