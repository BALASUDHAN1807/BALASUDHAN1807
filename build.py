"""Draws the pictures on this page. Run it with: pip install fonttools brotli && python build.py

The banner is a real sliding puzzle: the tiles are shuffled, A* search finds the shortest way back,
and the SVG plays those moves. The patterns follow the Athangudi floor tiles of Tamil Nadu.
"""

import heapq
import math
import random
from itertools import count
from pathlib import Path

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.ttLib import TTFont

HERE = Path(__file__).parent
OXIDE, GREEN, INDIGO = "#A5382B", "#1D6A56", "#2B4A8B"
MUSTARD, IVORY, INK = "#E3A72F", "#F7EDD8", "#231D22"

FONT = TTFont(HERE / "fonts" / "anek-tamil-800.woff2")
GLYPHS, CMAP = FONT.getGlyphSet(), FONT.getBestCmap()
UNITS, CAP = FONT["head"].unitsPerEm, FONT["OS/2"].sCapHeight


def text(words: str, x: float, y: float, size: float, fill: str, middle: bool = True) -> str:
    """Words as shapes, because GitHub does not load fonts for pictures. ``y`` is the baseline."""
    scale, at, parts = size / UNITS, 0, []
    for letter in words:
        glyph = GLYPHS[CMAP[ord(letter)]]
        pen = SVGPathPen(GLYPHS, ntos=lambda v: f"{v:.0f}")
        glyph.draw(pen)
        if pen.getCommands():
            parts.append(f'<path transform="translate({at:.0f})" d="{pen.getCommands()}"/>')
        at += glyph.width
    left = x - at * scale / 2 if middle else x
    return f'<g fill="{fill}" transform="translate({left:.1f} {y:.1f}) scale({scale:.4f} {-scale:.4f})">{"".join(parts)}</g>'


def circle(x, y, r, fill="none", stroke="none", width=0) -> str:
    line = f' stroke="{stroke}" stroke-width="{width}"' if width else ""
    return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="{fill}"{line}/>'


def line(points, stroke, width) -> str:
    path = " ".join(f"{x:.1f},{y:.1f}" for x, y in points)
    return f'<polyline points="{path}" fill="none" stroke="{stroke}" stroke-width="{width}" stroke-linecap="round" stroke-linejoin="round"/>'


def rect(x, y, w, h, fill, r=0, more="") -> str:
    return f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{r}" fill="{fill}"{more}/>'


def flower(x, y, length, petals, fill, turn=0.0, width=0.3) -> str:
    """Petals around a point, each one a pointed oval."""
    w = length * width
    shape = f"M0 0Q{length / 2:.1f} {-w:.1f} {length:.1f} 0Q{length / 2:.1f} {w:.1f} 0 0Z"
    return "".join(
        f'<path fill="{fill}" transform="translate({x:.1f} {y:.1f}) rotate({turn + 360 / petals * i:.2f})" d="{shape}"/>' for i in range(petals)
    )


def picture(name: str, width: float, height: float, title: str, body: str, style: str = "") -> None:
    style = f"<style>{style}</style>" if style else ""
    (HERE / "assets").mkdir(exist_ok=True)
    (HERE / "assets" / f"{name}.svg").write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width:g} {height:g}" role="img" aria-label="{title}"><title>{title}</title>{style}{body}</svg>\n'
    )


# ---------------------------------------------------------------- the banner
ROWS, COLS = 2, 6
WORD = "BALASUDHAN R"  # the space is the hole that lets the tiles move
GOAL = tuple(None if letter == " " else i for i, letter in enumerate(WORD))


def neighbours(state):
    hole = state.index(None)
    row, col = divmod(hole, COLS)
    for r, c in ((row - 1, col), (row + 1, col), (row, col - 1), (row, col + 1)):
        if 0 <= r < ROWS and 0 <= c < COLS:
            other, tiles = r * COLS + c, list(state)
            tiles[hole], tiles[other] = tiles[other], None
            yield tuple(tiles)


def distance(state) -> int:
    """How far all tiles are from home, counted in steps. It never overestimates, so A* finds the shortest way."""
    return sum(abs(i // COLS - t // COLS) + abs(i % COLS - t % COLS) for i, t in enumerate(state) if t is not None)


def solve(start) -> list:
    order, came, cost = count(), {start: None}, {start: 0}
    queue = [(distance(start), next(order), start)]
    while queue:
        _, _, state = heapq.heappop(queue)
        if state == GOAL:
            path = [state]
            while came[path[-1]]:
                path.append(came[path[-1]])
            return path[::-1]
        for after in neighbours(state):
            if cost[state] + 1 < cost.get(after, math.inf):
                cost[after], came[after] = cost[state] + 1, state
                heapq.heappush(queue, (cost[after] + distance(after), next(order), after))
    raise ValueError("no way back")


def shuffled(seed: int, moves: int):
    rng, state, last = random.Random(seed), GOAL, None
    for _ in range(moves):
        options = [n for n in neighbours(state) if n != last]
        state, last = rng.choice(options), state
    return state


def banner(seed=10, moves=34, step=0.34, wait=1.1) -> int:
    size, gap, edge = 150, 5, 16
    pitch = size + gap
    path = solve(shuffled(seed, moves))
    total = wait + step * (len(path) - 1)
    style, tiles = "", ""
    for home, letter in enumerate(WORD):
        if letter == " ":
            continue
        row, col = divmod(home, COLS)
        base = (GREEN, OXIDE, INDIGO)[col // 2]
        # Each block of 2 x 2 tiles shares one flower, so the pattern is whole only when the puzzle is solved
        cx, cy = size + gap / 2 if col % 2 == 0 else -gap / 2, size + gap / 2 if row == 0 else -gap / 2
        art = rect(0, 0, size, size, MUSTARD) + circle(cx, cy, 186, base) + circle(cx, cy, 174, stroke=IVORY, width=3)
        art += flower(cx, cy, 62, 8, IVORY, 22.5) + flower(cx, cy, 40, 8, MUSTARD, 22.5) + circle(cx, cy, 13, IVORY)
        out_x, out_y = 0 if col % 2 == 0 else size, 0 if row == 0 else size
        art += circle(out_x, out_y, 15, base)
        art += text(letter, size / 2, size / 2 + 36, 72 * UNITS / CAP, IVORY)
        x, y = edge + col * pitch, edge + row * pitch
        frames, before = [], None
        for i, state in enumerate(path):
            at = state.index(home)
            place = ((at % COLS - col) * pitch, (at // COLS - row) * pitch)
            if place != before:
                if before is not None:
                    frames.append(((wait + step * (i - 1)) / total, before))
                frames.append((0 if i == 0 else (wait + step * i - 0.05) / total, place))
            before = place
        if len(frames) > 1:
            keys = "".join(f"{t:.2%}{{transform:translate({a:g}px,{b:g}px)}}" for t, (a, b) in frames)
            style += f"@keyframes m{home}{{{keys}}}#t{home}{{animation:m{home} {total:.2f}s ease-in-out both}}"
        tiles += f'<g transform="translate({x} {y})"><g id="t{home}"><g clip-path="url(#tile)">{art}</g></g></g>'
    width, height = edge * 2 + COLS * pitch - gap, edge * 2 + ROWS * pitch - gap
    style = f"@media (prefers-reduced-motion:no-preference){{{style}}}"
    body = f'<defs><clipPath id="tile"><rect width="{size}" height="{size}" rx="7"/></clipPath></defs>'
    body += rect(0, 0, width, height, INK, 16) + rect(6, 6, width - 12, height - 12, "none", 11, f' stroke="{MUSTARD}" stroke-width="2"') + tiles
    picture("banner", width, height, "Balasudhan R, spelled by a sliding puzzle that solves itself", body, style)
    return len(path) - 1


# ---------------------------------------------------------------- one drawing for each project, centred on 150, 120
X, Y = 150, 120


def hand() -> str:
    """The 21 points that MediaPipe finds in a hand."""
    joints = [(0, 78), (-30, 58), (-52, 32), (-68, 10), (-82, -8), (-27, -4), (-34, -36), (-38, -56), (-41, -74), (-4, -10), (-5, -46),
              (-5, -68), (-5, -88), (18, -5), (23, -38), (26, -58), (28, -76), (38, 8), (48, -16), (54, -32), (59, -47)]  # fmt: skip
    p = [(X + a, Y + 4 + b) for a, b in joints]
    fingers = [[0, 1, 2, 3, 4], [0, 5, 6, 7, 8], [9, 10, 11, 12], [13, 14, 15, 16], [0, 17, 18, 19, 20]]
    palm = " ".join(f"{p[i][0]:.0f},{p[i][1]:.0f}" for i in (0, 1, 5, 9, 13, 17))
    skin = f'<polygon points="{palm}" fill="{IVORY}" stroke="{IVORY}" stroke-width="24" stroke-linejoin="round"/>'
    skin += "".join(line([p[i] for i in f], IVORY, 23) for f in fingers)
    bones = "".join(line([p[i] for i in f], OXIDE, 3) for f in [*fingers, [5, 9, 13, 17]])
    return skin + bones + "".join(circle(a, b, 5.5, OXIDE) for a, b in p)


def chip() -> str:
    pins = ""
    for i in range(5):
        at = -44 + 22 * i - 5
        pins += rect(X + at, Y - 74, 10, 148, IVORY, 2) + rect(X - 74, Y + at, 148, 10, IVORY, 2)
    body = rect(X - 58, Y - 58, 116, 116, INK, 6) + circle(X - 42, Y - 42, 6, IVORY)
    crack = line([(X - 6, Y - 26), (X + 8, Y - 8), (X + 2, Y + 4), (X + 22, Y + 22)], MUSTARD, 6)
    a, b, c, d = X - 24, Y - 42, X + 40, Y + 38
    corners = [((a, b + 14), (a, b), (a + 14, b)), ((c - 14, b), (c, b), (c, b + 14)), ((c, d - 14), (c, d), (c - 14, d)), ((a + 14, d), (a, d), (a, d - 14))]
    return pins + body + crack + "".join(line(k, IVORY, 4) for k in corners)


def coin() -> str:
    dots = "".join(circle(X + 72 * math.cos(math.tau * i / 24), Y + 72 * math.sin(math.tau * i / 24), 3.4, OXIDE) for i in range(24))
    # The rupee sign, drawn with four strokes
    r = line([(X - 28, Y - 38), (X + 30, Y - 38)], INK, 11) + line([(X - 28, Y - 15), (X + 30, Y - 15)], INK, 11)
    r += f'<path d="M{X - 28} {Y - 38}H{X - 8}A23 23 0 0 1 {X - 8} {Y + 8}H{X - 26}L{X + 16} {Y + 44}" fill="none" stroke="{INK}" stroke-width="11" stroke-linecap="round" stroke-linejoin="round"/>'
    return circle(X, Y, 84, MUSTARD) + dots + circle(X, Y, 60, IVORY) + r


def heat() -> str:
    sun = flower(X, Y - 16, 84, 16, MUSTARD, 11.25, 0.2) + circle(X, Y - 16, 44, INK) + circle(X, Y - 16, 39, IVORY) + circle(X, Y - 16, 25, OXIDE)
    blocks = ((-88, 26, 40), (-60, 32, 66), (-26, 24, 34), (0, 30, 54), (32, 24, 72), (58, 30, 42))
    town = "".join(rect(X + x, Y + 86 - tall, w, tall, INK) for x, w, tall in blocks)
    windows = "".join(rect(X + x + 7, Y + 94 - tall + 14 * k, 5, 6, MUSTARD) + rect(X + x + w - 12, Y + 94 - tall + 14 * k, 5, 6, MUSTARD) for x, w, tall in blocks for k in range(int(tall // 20)))
    return sun + town + windows


def districts() -> str:
    """38 dots, one for each district of Tamil Nadu."""
    out = ""
    for i in range(38):
        r, a = 13.2 * math.sqrt(i + 0.5), i * math.radians(137.508)
        out += circle(X + r * math.cos(a), Y + r * math.sin(a), 8.8, IVORY if i % 3 else INDIGO)
    return out


def pulse() -> str:
    cross = rect(X - 27, Y - 80, 54, 160, IVORY, 6) + rect(X - 80, Y - 27, 160, 54, IVORY, 6)
    beat = [(X - 70, Y), (X - 34, Y), (X - 20, Y - 22), (X - 2, Y + 44), (X + 16, Y - 50), (X + 30, Y), (X + 70, Y)]
    return cross + line(beat, OXIDE, 7)


def zero() -> str:
    """The zero of CAREER//ZERO, with its five districts around the final boss."""
    ring = f'<ellipse cx="{X}" cy="{Y}" rx="58" ry="78" fill="none" stroke="{IVORY}" stroke-width="24"/>'
    slash = "".join(line([(X - 34 + k, Y + 44), (X + 14 + k, Y - 44)], MUSTARD, 11) for k in (0, 22))
    stops = "".join(circle(X + 58 * math.sin(math.tau * i / 5), Y - 78 * math.cos(math.tau * i / 5), 7, OXIDE) for i in range(5))
    return ring + stops + slash


def board() -> str:
    out = rect(X - 82, Y - 82, 164, 164, INK, 8)
    for i, number in enumerate("12345678"):
        a, b = X - 76 + i % 3 * 51.5, Y - 76 + i // 3 * 51.5
        out += rect(a, b, 49, 49, IVORY if i % 2 else MUSTARD, 5) + text(number, a + 24.5, b + 36, 36, INK)
    return out


def tile(name: str, label: str, base: str, ground: str, art: str, ink: str = IVORY, corner: str = MUSTARD) -> None:
    body = f'<defs><clipPath id="c"><rect width="300" height="300" rx="12"/></clipPath></defs><g clip-path="url(#c)">{rect(0, 0, 300, 300, base)}'
    # Quarter flowers in the corners: four tiles that touch make a whole one
    for i, (x, y) in enumerate(((0, 0), (300, 0), (300, 300), (0, 300))):
        body += circle(x, y, 32, corner) + flower(x, y, 28, 8, base, 22.5, 0.34) + circle(x, y, 7, corner)
    body += circle(X, Y, 106, ground) + art + text(label, 150, 267, 32, ink) + "</g>"
    picture(name, 300, 300, label, body)


def tiles() -> None:
    tile("echogesture", "EchoGesture", GREEN, "#2F8069", hand())
    tile("wafersense", "WaferSense AI", OXIDE, "#BD5242", chip())
    tile("kdbank", "KDBank", INDIGO, "#3E61A8", coin())
    tile("climatepred", "ClimatePred AI", INDIGO, "#3E61A8", heat())
    tile("airguard", "AirGuard TN", MUSTARD, "#C98B1B", districts(), INK, INDIGO)
    tile("smarthealth", "SmartHealth AI", GREEN, "#2F8069", pulse())
    tile("careerzero", "CAREER//ZERO", OXIDE, "#7E261C", zero())
    tile("puzzle", "8 Puzzle Solver", GREEN, "#2F8069", board())
    for mode, fill, edge, ink in (("light", "#EFF1F4", "#C9D0D8", "#59636E"), ("dark", "#151B23", "#30373F", "#9198A1")):
        hole = rect(2, 2, 296, 296, fill, 12, f' stroke="{edge}" stroke-width="3"') + text("All my", 150, 146, 34, ink) + text("repositories", 150, 184, 34, ink)
        picture(f"more-{mode}", 300, 300, "All my repositories", hole)


if __name__ == "__main__":
    print(f"The banner solves itself in {banner()} moves.")
    tiles()
