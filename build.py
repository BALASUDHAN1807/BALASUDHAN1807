"""Draws the pictures on this page.

    pip install fonttools brotli
    python build.py                    the banner and the project tiles, into assets/
    python build.py activity OUT.svg   the activity gauge, from GitHub's own numbers (needs GITHUB_TOKEN)

The page is one machine. The name is cut through a steel plate and the light behind it comes on letter by
letter. The nine tiles are wired to each other: eight projects feed the core in the middle.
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
VOID, IRON, STEEL, EDGE, SILVER = "#0C0D0F", "#1B1D21", "#2C2F35", "#5B616B", "#D6DADF"
UNLIT, RED, EMBER = "#3A0C09", "#F5301F", "#FFB4A3"

FONT = TTFont(HERE / "fonts" / "saira-stencil-one.woff2")
GLYPHS, CMAP, UNITS = FONT.getGlyphSet(), FONT.getBestCmap(), FONT["head"].unitsPerEm


def letters(words: str, x: float, y: float, size: float, anchor: str = "middle") -> list[tuple[float, str]]:
    """Each letter as a shape, because GitHub does not load fonts for pictures. Gives (centre, svg) pairs."""
    scale = size / UNITS
    widths = [GLYPHS[CMAP[ord(c)]].width * scale for c in words]
    at = x - sum(widths) * {"start": 0, "middle": 0.5, "end": 1}[anchor]
    out = []
    for c, width in zip(words, widths):
        pen = SVGPathPen(GLYPHS, ntos=lambda v: f"{v:.0f}")
        GLYPHS[CMAP[ord(c)]].draw(pen)
        if pen.getCommands():
            out.append((at + width / 2, f'<path transform="translate({at:.1f} {y:.1f}) scale({scale:.4f} {-scale:.4f})" d="{pen.getCommands()}"/>'))
        at += width
    return out


def text(words: str, x: float, y: float, size: float, fill: str, anchor: str = "middle") -> str:
    return f'<g fill="{fill}">{"".join(shape for _, shape in letters(words, x, y, size, anchor))}</g>'


def circle(x, y, r, fill="none", stroke="none", width=0, more="") -> str:
    line = f' stroke="{stroke}" stroke-width="{width}"' if width else ""
    return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="{fill}"{line}{more}/>'


def rect(x, y, w, h, fill, r=0, more="") -> str:
    return f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{r}" fill="{fill}"{more}/>'


def shape(points, fill="none", stroke="none", width=0) -> str:
    line = f' stroke="{stroke}" stroke-width="{width}" stroke-linejoin="round"' if width else ""
    return f'<polygon points="{" ".join(f"{x:.1f},{y:.1f}" for x, y in points)}" fill="{fill}"{line}/>'


def wire(points, stroke=RED, width=4.0, cap="round") -> str:
    path = " ".join(f"{x:.1f},{y:.1f}" for x, y in points)
    return f'<polyline points="{path}" fill="none" stroke="{stroke}" stroke-width="{width}" stroke-linecap="{cap}" stroke-linejoin="round"/>'


def bolt(x, y, r=6) -> str:
    a = math.radians((x * 7 + y * 13) % 180)  # no two bolts are turned the same way
    dx, dy = r * 0.6 * math.cos(a), r * 0.6 * math.sin(a)
    return circle(x, y + 1, r, VOID) + circle(x, y, r, EDGE) + circle(x, y, r - 1.5, "#434850") + wire([(x - dx, y - dy), (x + dx, y + dy)], VOID, 1.6)


def cut_box(x, y, w, h, cut) -> list:
    """A box with its corners cut off, each by its own amount: top left, top right, bottom right, bottom left."""
    a, b, c, d = cut
    return [(x + a, y), (x + w - b, y), (x + w, y + b), (x + w, y + h - c), (x + w - c, y + h), (x + d, y + h), (x, y + h - d), (x, y + a)]


DEFS = (
    f'<linearGradient id="plate" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#3B3F47"/><stop offset=".5" stop-color="{STEEL}"/>'
    f'<stop offset="1" stop-color="{IRON}"/></linearGradient>'
    f'<linearGradient id="hot" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FF6A52"/><stop offset="1" stop-color="#DE1A10"/></linearGradient>'
    '<filter id="glow" x="-30%" y="-60%" width="160%" height="220%"><feGaussianBlur stdDeviation="9"/></filter>'
)


def picture(path: Path, width: float, height: float, title: str, body: str, style: str = "", defs: str = "") -> None:
    path.parent.mkdir(exist_ok=True)
    style = f"<style>{style}</style>" if style else ""
    path.write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width:g} {height:g}" role="img" aria-label="{title}"><title>{title}</title>'
        f"{style}<defs>{DEFS}{defs}</defs>{body}</svg>\n"
    )


# ---------------------------------------------------------------- the banner
def banner() -> None:
    w, h = 960, 260
    outline = cut_box(3, 3, w - 6, h - 6, (46, 22, 46, 22))
    body = shape(outline, "url(#plate)", EDGE, 3)
    # Seams between the plates, and the vents at both ends
    body += "".join(wire(p, VOID, 3) + wire([(x, y + 2) for x, y in p], "#4A4F58", 1) for p in (
        [(3, 58), (150, 58), (176, 34), (560, 34), (580, 4)], [(957, 200), (806, 200), (782, 224), (400, 224), (380, 256)]))  # fmt: skip
    for i in range(5):
        x, y = 806 + i * 24, 20
        body += shape([(x + 14, y), (x + 24, y), (x + 10, y + 24), (x, y + 24)], VOID) + shape([(x + 10, y + 7), (x + 18, y + 7), (x + 11, y + 19), (x + 3, y + 19)], UNLIT)
        x, y = 60 + i * 24, 218
        body += shape([(x + 14, y), (x + 24, y), (x + 10, y + 24), (x, y + 24)], VOID) + shape([(x + 10, y + 7), (x + 18, y + 7), (x + 11, y + 19), (x + 3, y + 19)], UNLIT)
    body += "".join(bolt(x, y) for x, y in ((66, 30), (24, 80), (24, 206), (936, 58), (936, 180), (894, 230), (330, 18), (630, 242)))

    name = letters("BALASUDHAN R", w / 2, 156, 117)
    cut = "".join(s for _, s in name)
    left, right = name[0][0] - 34, name[-1][0] + 34
    start, sweep = 0.7, 2.6
    style, glow, lit = "", "", ""
    for i, (x, s) in enumerate(name):
        style += f"#l{i},#g{i}{{animation:on .7s {start + sweep * (x - left) / (right - left):.2f}s both}}"
        lit += f'<g id="l{i}">{s}</g>'
        glow += f'<g id="g{i}">{s}</g>'
    body += f'<g fill="#6A707A" transform="translate(1.5 2.5)">{cut}</g><g fill="{VOID}" transform="translate(-1.5 -2)">{cut}</g><g fill="{UNLIT}">{cut}</g>'
    body += f'<g fill="{RED}" filter="url(#glow)" opacity=".5">{glow}</g><g fill="url(#hot)">{lit}</g>'

    # The scanner that lights the letters runs in a slot under them, then keeps watch
    slot_y, eye = 178, 74
    body += rect(left - 6, slot_y - 6, right - left + 12, 12, "#6A707A", 6) + rect(left - 6, slot_y - 7, right - left + 12, 12, VOID, 6)
    travel = right - left - eye
    body += f'<g id="eye">{rect(left, slot_y - 5, eye, 8, RED, 4)}{rect(left + eye / 2 - 13, slot_y - 3, 26, 4, "#FFE3DC", 2)}</g>'
    style = (
        "@media (prefers-reduced-motion:no-preference){@keyframes on{0%{opacity:0}25%{opacity:1}40%{opacity:.35}100%{opacity:1}}"
        f"@keyframes go{{to{{transform:translateX({travel:.0f}px)}}}}@keyframes watch{{from{{transform:translateX({travel:.0f}px)}}to{{transform:translateX(0)}}}}{style}"
        f"#eye{{animation:go {sweep}s {start}s linear backwards,watch 4.5s {start + sweep}s ease-in-out infinite alternate}}}}"
    )
    picture(HERE / "assets" / "banner.svg", w, h, "Balasudhan R, cut out of a steel plate and lit from behind in red", body, style)


# ---------------------------------------------------------------- what each project looks like, around 0, 0
def hand() -> str:
    """The 21 points that MediaPipe finds in a hand."""
    p = [(0, 74), (-30, 54), (-52, 28), (-68, 6), (-82, -12), (-27, -8), (-34, -40), (-38, -58), (-41, -74), (-4, -14), (-5, -48),
         (-5, -68), (-5, -86), (18, -9), (23, -42), (26, -60), (28, -76), (38, 4), (48, -20), (54, -35), (59, -49)]  # fmt: skip
    bones = [[0, 1, 2, 3, 4], [0, 5, 6, 7, 8], [9, 10, 11, 12], [13, 14, 15, 16], [0, 17, 18, 19, 20], [5, 9, 13, 17]]
    tips = {4, 8, 12, 16, 20}
    out = "".join(wire([p[i] for i in b], EDGE, 17) for b in bones) + "".join(wire([p[i] for i in b], IRON, 13) for b in bones)
    out += "".join(wire([p[i] for i in b], SILVER, 2.5) for b in bones)
    return out + "".join(circle(x, y, 7 if i in tips else 4.5, RED if i in tips else SILVER) for i, (x, y) in enumerate(p))


def chip() -> str:
    pins = "".join(rect(-49 + 22 * i, -74, 10, 148, EDGE, 1) + rect(-74, -49 + 22 * i, 148, 10, EDGE, 1) for i in range(5))
    body = rect(-58, -58, 116, 116, IRON, 4, f' stroke="{EDGE}" stroke-width="2"') + circle(-43, -43, 5, EDGE)
    a, b, c, d = -26, -40, 38, 40
    frame = [((a, b + 14), (a, b), (a + 14, b)), ((c - 14, b), (c, b), (c, b + 14)), ((c, d - 14), (c, d), (c - 14, d)), ((a + 14, d), (a, d), (a, d - 14))]
    return pins + body + "".join(wire(k, SILVER, 3.5) for k in frame) + wire([(-8, -25), (8, -8), (1, 5), (22, 24)], RED, 6)


def vault() -> str:
    """A safe door with the rupee sign on it."""
    out = circle(0, 0, 80, IRON, EDGE, 3) + "".join(bolt(68 * math.cos(math.tau * i / 12), 68 * math.sin(math.tau * i / 12), 5) for i in range(12))
    out += circle(0, 0, 54, VOID, EDGE, 2)
    sign = '<path d="M-25-34H27M-25-14H27M-25-34H-8A20 20 0 0 1-8 6H-24L14 38" '
    return out + sign + f'fill="none" stroke="{RED}" stroke-width="9" stroke-linecap="square" stroke-linejoin="miter"/>'


def heat() -> str:
    sun = circle(0, -20, 34, RED)
    rays = "".join(wire([((44 + 0) * math.cos(a), -20 + 44 * math.sin(a)), (r * math.cos(a), -20 + r * math.sin(a))], RED if i % 2 == 0 else SILVER, 4)
                   for i in range(16) for a in [math.tau * i / 16] for r in [62 if i % 2 == 0 else 54])  # fmt: skip
    blocks = ((-84, 26, 42), (-56, 32, 68), (-22, 22, 36), (2, 28, 58), (32, 24, 76), (58, 28, 46))
    town = "".join(rect(x, 80 - t, w, t, IRON, 0, f' stroke="{EDGE}" stroke-width="2"') for x, w, t in blocks)
    return sun + rays + town + "".join(rect(x + 7, 88 - t + 14 * k, w - 14, 4, SILVER) for x, w, t in blocks for k in range(int(t // 22)))


def pulse() -> str:
    cross = [(-27, -78), (27, -78), (27, -27), (78, -27), (78, 27), (27, 27), (27, 78), (-27, 78), (-27, 27), (-78, 27), (-78, -27), (-27, -27)]
    return shape(cross, IRON, EDGE, 3) + wire([(-68, 0), (-34, 0), (-20, -22), (-2, 44), (16, -50), (30, 0), (68, 0)], RED, 6)


def zero() -> str:
    """The zero of CAREER//ZERO, with its five districts on the way round."""
    ring = f'<ellipse rx="54" ry="74" fill="none" stroke="{EDGE}" stroke-width="28"/><ellipse rx="54" ry="74" fill="none" stroke="{IRON}" stroke-width="23"/>'
    stops = "".join(circle(54 * math.sin(math.tau * i / 5), -74 * math.cos(math.tau * i / 5), 6.5, SILVER) for i in range(5))
    return ring + stops + "".join(wire([(-29 + k, 34), (7 + k, -34)], RED, 10, "butt") for k in (0, 22))


def board() -> str:
    out = rect(-80, -80, 160, 160, VOID, 4, f' stroke="{EDGE}" stroke-width="2"')
    for i, number in enumerate("12345678"):
        a, b, hot = -75 + i % 3 * 51, -75 + i // 3 * 51, number == "8"  # the 8 has just moved
        out += rect(a, b, 48, 48, RED if hot else STEEL, 3, "" if hot else f' stroke="{EDGE}" stroke-width="1.5"') + text(number, a + 24, b + 35, 32, VOID if hot else SILVER)
    return out


def core() -> str:
    """The machine's core: 38 lights, one for each district of Tamil Nadu."""
    out = circle(0, 0, 92, RED, more=' filter="url(#glow)" opacity=".55"') + circle(0, 0, 88, UNLIT, RED, 3)
    for i in range(38):
        r, a = 12.6 * math.sqrt(i + 0.5), i * math.radians(137.508)
        out += circle(r * math.cos(a), r * math.sin(a), 7.6, "#FFE3DC" if i < 5 else "#FF8A75" if i < 16 else RED)
    return out


# ---------------------------------------------------------------- the tiles
def tile(name: str, label: str, art: str, wires, cut, hot=False, empty=False) -> None:
    """One plate. ``wires`` are the sides (n, e, s, w) where the power line goes on into the next plate."""
    size, x, y = 300, 150, 126
    ends = {"n": (x, 0), "e": (size, y), "s": (x, size), "w": (0, y)}
    body = shape(cut_box(1.5, 1.5, size - 3, size - 3, cut), "url(#plate)", EDGE, 3)
    for side in wires:
        a, b = ends[side]
        body += wire([(a, b), (x, y)], VOID, 20, "butt") + wire([(a, b), (x, y)], RED, 5, "butt")
    if "s" in wires:  # the name sits on its own plate, over the line
        body += shape(cut_box(24, 240, 252, 42, (8, 8, 8, 8)), IRON, EDGE, 2)
    body += circle(x, y + 2, 108, "#6A707A") + circle(x, y, 108, VOID) + circle(x, y, 101, "#141519", UNLIT if not hot else RED, 2)
    if empty:
        body += "".join(circle(x, y, r, "none", STEEL, 2) for r in (78, 52, 26)) + text("All my", x, y - 2, 30, SILVER) + text("repositories", x, y + 30, 30, SILVER)
    else:
        body += f'<g transform="translate({x} {y})">{art}</g>' + text(label, x, 271, 27, SILVER if not hot else "#FF8A75")
    corners = [(20, 20), (280, 20), (280, 280), (20, 280)]
    body += "".join(bolt(a, b, 5) for (a, b), c in zip(corners, cut) if c < 20 and not ("s" in wires and b > 200))
    picture(HERE / "assets" / f"{name}.svg", size, size, label, body)


def tiles() -> None:
    big, no = 44, 6
    tile("echogesture", "EchoGesture", hand(), "e", (big, no, no, no))
    tile("wafersense", "WaferSense AI", chip(), "ews", (no, no, no, no))
    tile("kdbank", "KDBank", vault(), "w", (no, big, no, no))
    tile("climatepred", "ClimatePred AI", heat(), "e", (no, no, no, no))
    tile("airguard", "AirGuard TN", core(), "nesw", (no, no, no, no), hot=True)
    tile("smarthealth", "SmartHealth AI", pulse(), "w", (no, no, no, no))
    tile("careerzero", "CAREER//ZERO", zero(), "e", (no, no, no, big))
    tile("puzzle", "8 Puzzle Solver", f'<g transform="scale(.86)">{board()}</g>', "new", (no, no, no, no))
    tile("more", "All my repositories", "", "w", (no, no, big, no), empty=True)


# ---------------------------------------------------------------- the activity gauge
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
    w, h, left, right, base, top = 960, 270, 46, 914, 212, 96
    step, most = (right - left) / len(weeks), max(max(n for _, n in weeks), 1)
    body = shape(cut_box(3, 3, w - 6, h - 6, (22, 46, 22, 46)), "url(#plate)", EDGE, 3) + "".join(bolt(x, y) for x, y in ((24, 24), (936, 246)))
    body += text(f"{total} contributions in the last year", left, 54, 30, SILVER, "start")
    body += shape(cut_box(left - 14, 74, right - left + 28, 170, (10, 10, 10, 10)), VOID, EDGE, 2)
    peak = max(range(len(weeks)), key=lambda i: weeks[i][1])
    month = None
    for i, (day, n) in enumerate(weeks):
        x = left + i * step
        body += rect(x + 2, base - 3, step - 4, 3, STEEL)
        if n:
            tall = max(n / most * (base - top - 20), 4)
            body += rect(x + 2, base - tall, step - 4, tall, "url(#hot)" if tall > 20 else RED, 2)
        if day.month != month and day.day <= 7 and i < len(weeks) - 1:
            body += text(f"{day:%b}", x + 2, base + 21, 15, "#A3A9B2", "start")
        month = day.month
    x = left + (peak + 0.5) * step
    label = f"{weeks[peak][1]} in the best week"
    body += text(label, min(x + step / 2, right), base - (base - top - 20) - 9, 16, SILVER, "end" if x > w / 2 else "start")
    picture(path, w, h, f"{total} contributions in the last year, one bar for each week. {label}.", body)


if __name__ == "__main__":
    if sys.argv[1:2] == ["activity"]:
        activity(*contributions(os.environ["GITHUB_TOKEN"]), Path(sys.argv[2]))
    else:
        banner()
        tiles()
