"""Draws every picture on my GitHub profile page.

    pip install fonttools brotli
    python build.py               the fixed pictures, into assets/
    python build.py live DIR      the pictures with live numbers, from GitHub (needs GITHUB_TOKEN)

Each picture is drawn twice: for computers, and with bigger letters for phones (names ending in -m).
Letters are drawn as shapes, because GitHub does not load fonts for pictures.
"""

import base64
import json
import math
import os
import sys
import urllib.request
from collections import Counter
from datetime import date, timedelta
from pathlib import Path

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.ttLib import TTFont

HERE = Path(__file__).parent
SRC = HERE / "src"
USER = "BALASUDHAN1807"
CARD, RAISED, LINE, INK, GREY, DIM = "#101114", "#1C1D22", "#2A2C33", "#F6F3F0", "#B4B6BD", "#8D9099"
RED, GOLD, TEAL, BLUE = "#F5455C", "#FFB84D", "#3FD0AE", "#7AA5FF"
DARK = "#16090C"
ICONS = json.loads((SRC / "icons.json").read_text())


# ---------------------------------------------------------------- letters
class Font:
    def __init__(self, key: str, file: str):
        font = TTFont(SRC / "fonts" / file)
        self.key, self.glyphs, self.cmap, self.units = key, font.getGlyphSet(), font.getBestCmap(), font["head"].unitsPerEm

    def width(self, words: str, size: float) -> float:
        return sum(self.glyphs[self.cmap[ord(c)]].width for c in words) * size / self.units


BODY, BOLD = Font("a", "schibsted-grotesk-latin-500-normal.woff2"), Font("b", "schibsted-grotesk-latin-800-normal.woff2")
USED: dict[str, str] = {}  # every letter is stored once in a picture, then reused


def text(words, x, y, size, fill=INK, font=BODY, anchor="start") -> str:
    words = str(words)
    k = size / font.units
    at = (x - font.width(words, size) * {"start": 0, "middle": 0.5, "end": 1}[anchor]) / k
    out, start = "", at
    for c in words:
        glyph = font.glyphs[font.cmap[ord(c)]]
        name = f"{font.key}{ord(c)}"
        if name not in USED:
            pen = SVGPathPen(font.glyphs, ntos=lambda v: f"{v:.0f}")
            glyph.draw(pen)
            USED[name] = pen.getCommands()
        if USED[name]:
            out += f'<use href="#{name}" x="{at - start:.0f}"/>'
        at += glyph.width
    return f'<g fill="{fill}" transform="translate({start * k:.1f} {y:.1f}) scale({k:.4f} {-k:.4f})">{out}</g>'


def wrap(words: str, size: float, room: float, font=BODY) -> list[str]:
    lines = [""]
    for word in words.split():
        longer = f"{lines[-1]} {word}".strip()
        if font.width(longer, size) > room and lines[-1]:
            lines.append(word)
        else:
            lines[-1] = longer
    return lines


def para(words, x, y, size, room, fill=GREY, font=BODY, leading=1.36) -> tuple[str, float]:
    lines = wrap(words, size, room, font)
    return "".join(text(line, x, y + i * size * leading, size, fill, font) for i, line in enumerate(lines)), y + len(lines) * size * leading


# ---------------------------------------------------------------- shapes
def box(x, y, w, h, fill, r=0.0, stroke="", more="") -> str:
    line = f' stroke="{stroke}"' if stroke else ""
    return f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{r}" fill="{fill}"{line}{more}/>'


def dot(x, y, r, fill, more="") -> str:
    return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="{fill}"{more}/>'


def light(colour: str) -> float:
    return sum(int(colour[i : i + 2], 16) * k for i, k in ((1, 0.299), (3, 0.587), (5, 0.114)))


def shade(colour: str, k: float) -> str:
    return "#" + "".join(f"{min(255, int(int(colour[i:i + 2], 16) * k)):02X}" for i in (1, 3, 5))


def blend(colour: str) -> str:
    """A dark brand colour, made light enough for a dark page."""
    return "#" + "".join(f"{round(int(colour[i:i + 2], 16) * 0.6 + 255 * 0.4):02X}" for i in (1, 3, 5))


def icon(name, cx, cy, size, fill="") -> str:
    path, colour = ICONS[name]
    fill = fill or (INK if light(colour) < 45 else colour if light(colour) > 125 else blend(colour))
    k = size / 24
    return f'<path transform="translate({cx - size / 2:.1f} {cy - size / 2:.1f}) scale({k:.3f})" fill="{fill}" d="{path}"/>'


def image(file: str) -> str:
    return "data:image/webp;base64," + base64.b64encode((SRC / file).read_bytes()).decode()


def panel(w, h) -> str:
    return box(0.5, 0.5, w - 1, h - 1, CARD, 18, LINE)


def save(path: Path, w, h, title: str, body: str, style: str = "") -> None:
    """Without motion every picture shows its finished state."""
    path.parent.mkdir(parents=True, exist_ok=True)
    letters = "".join(f'<path id="{k}" d="{d}"/>' for k, d in USED.items() if d)
    USED.clear()
    css = f"<style>{style}@media(prefers-reduced-motion:reduce){{*{{animation-play-state:paused!important}}.once{{animation:none!important}}}}</style>" if style else ""
    title = title.replace("&", "&amp;")
    path.write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w:g} {h:g}" role="img" aria-label="{title}"><title>{title}</title>{css}<defs>{letters}</defs>{body}</svg>\n')


# ---------------------------------------------------------------- 1. the header (live)
ROLES = ("AI and machine learning developer", "I teach machines sign language", "I build AI that has to prove itself")
ORBIT = ("python", "pytorch", "opencv", "fastapi", "react", "docker", "postgresql", "openjdk")


def portrait(cx, cy, r, weeks) -> tuple[str, str]:
    """My photo inside a ring with one mark for each week of the last year. Longer marks mean more work."""
    top = max(max(weeks), 1)
    body = f'<defs><radialGradient id="glow"><stop offset="0" stop-color="{RED}" stop-opacity=".42"/><stop offset="1" stop-color="{RED}" stop-opacity="0"/></radialGradient><linearGradient id="disc" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#FF6B6E"/><stop offset="1" stop-color="#A3122B"/></linearGradient><clipPath id="cut"><path d="M{cx - r} {cy - r * 1.6}H{cx + r}V{cy}A{r} {r} 0 0 1 {cx - r} {cy}Z"/></clipPath></defs>'
    body += dot(cx, cy, r * 1.62, "url(#glow)")
    for i, count in enumerate(weeks):
        a = 2 * math.pi * i / len(weeks) - math.pi / 2
        inner, outer = r + 11, r + 17 + 22 * math.sqrt(count / top)
        colour = LINE if not count else GOLD if count == top else RED
        body += f'<path d="M{cx + inner * math.cos(a):.1f} {cy + inner * math.sin(a):.1f}L{cx + outer * math.cos(a):.1f} {cy + outer * math.sin(a):.1f}" stroke="{colour}" stroke-width="5" stroke-linecap="round"/>'
    body += dot(cx, cy, r, "url(#disc)")
    size = r * 2.16
    body += f'<image clip-path="url(#cut)" href="{image("photo.webp")}" x="{cx - size * 0.49:.1f}" y="{cy + r - size * 1.03:.1f}" width="{size:.1f}" height="{size * 640 / 600:.1f}"/>'
    # the tools move round the photo
    far = r + 58
    steps = "".join(f"{i * 5}%{{transform:translate({far * math.cos(i * math.pi / 10):.1f}px,{far * math.sin(i * math.pi / 10):.1f}px)}}" for i in range(21))
    for i, name in enumerate(ORBIT):
        body += f'<g transform="translate({cx} {cy})"><g class="o" style="animation-delay:{-80 * i / len(ORBIT):.1f}s">{dot(0, 0, 18, RAISED, f""" stroke="{LINE}" """)}{icon(name, 0, 0, 19)}</g></g>'
    return body, f"@keyframes o{{{steps}}}.o{{animation:o 80s linear infinite}}"


def typed(x, y, size) -> tuple[str, str]:
    """The three lines take turns, typed letter by letter."""
    n, each, body, style = len(ROLES), 5, "", ""
    for i, role in enumerate(ROLES):
        wide = BODY.width(role, size)
        a, b = 100 / n, 100 / (n * each)
        # line 0 starts typed, so the picture is never empty
        style += f"@keyframes t{i}{{0%{{transform:translateX({-wide - 8:.0f}px)}}{b * 1.3:.1f}%,{a - b * 0.5:.1f}%{{transform:none}}{a:.1f}%,100%{{transform:translateX({-wide - 8:.0f}px)}}}}.t{i}{{animation:t{i} {n * each}s linear {i * each - each * 0.3 if i else -each * 0.3:.1f}s infinite backwards}}"
        body += f'<clipPath id="c{i}"><rect class="t{i}" x="{x - 2}" y="{y - size}" width="{wide + 6:.0f}" height="{size * 1.5:.0f}"/></clipPath><g clip-path="url(#c{i})">{text(role, x, y, size, GOLD)}</g>'
    return body, style


def pin(kind, x, y, s, colour) -> str:
    paths = {
        "place": "M12 2a7 7 0 0 0-7 7c0 5 7 13 7 13s7-8 7-13a7 7 0 0 0-7-7zm0 9.5A2.5 2.5 0 1 1 12 6.500a2.500 2.500 0 0 1 0 5z",
        "study": "M12 3 1 9l11 6 9-4.900V17h2V9zM5 13.200v4L12 21l7-3.800v-4L12 17z",
        "work": "M9 4h6a2 2 0 0 1 2 2v1h3a2 2 0 0 1 2 2v9a2 2 0 0 1-2 2H4a2 2 0 0 1-2-2V9a2 2 0 0 1 2-2h3V6a2 2 0 0 1 2-2zm0 3h6V6H9z",
    }
    return f'<path transform="translate({x} {y - s * 0.8:.1f}) scale({s / 24:.3f})" fill="{colour}" fill-rule="evenodd" d="{paths[kind]}"/>'


def header(data, folder: Path) -> None:
    days = data["days"]
    weeks = [sum(n for _, n in days[max(0, i - 7) : i]) for i in range(len(days), 0, -7)][::-1]
    facts = (("place", "Kattankulathur, Tamil Nadu"), ("study", "Computer science at SRM, class of 2028"), ("work", "Open to AI and ML internships"))
    counts = ((9, "live projects"), (data["repos"], "public repositories"), (data["total"], "contributions in a year"))
    label = f"Balasudhan R, AI and machine learning developer. {'. '.join(f for _, f in facts)}. {', '.join(f'{n} {t}' for n, t in counts)}."

    w, h = 880, 430
    ring, motion = portrait(218, 222, 124, weeks)
    line, typing = typed(440, 160, 23)
    body = panel(w, h) + ring + text("Balasudhan R", 437, 118, 58, INK, BOLD) + line
    for i, (kind, words) in enumerate(facts):
        body += pin(kind, 440, 212 + i * 32, 20, (RED, GOLD, TEAL)[i]) + text(words, 470, 212 + i * 32, 18, GREY)
    body += box(440, 306, 400, 1, LINE)
    x = 440
    for n, words in counts:
        body += text(n, x, 354, 36, INK, BOLD) + text(words, x, 379, 14.5, DIM)
        x += BODY.width(words, 14.5) + 24
    save(folder / "header.svg", w, h, label, body, motion + typing)

    w, h = 440, 742
    ring, motion = portrait(220, 212, 118, weeks)
    line, typing = typed(24, 490, 24)
    body = panel(w, h) + ring + text("Balasudhan R", 22, 452, 58, INK, BOLD) + line
    for i, (kind, words) in enumerate(facts):
        body += pin(kind, 24, 538 + i * 35, 22, (RED, GOLD, TEAL)[i]) + text(words, 54, 538 + i * 35, 19.5, GREY)
    body += box(24, 634, 392, 1, LINE)
    for (n, words), x in zip(counts, (24, 150, 250)):
        body += text(n, x, 682, 38, INK, BOLD) + text(words.replace("public repositories", "repos").replace(" in a year", "").replace("live ", ""), x, 710, 20, DIM)
    save(folder / "header-m.svg", w, h, label, body, motion + typing)


# ---------------------------------------------------------------- 2. about me, as a chat
CHAT = (
    ("What do you build?", "AI that has to prove itself, with live demos and measured results."),
    ("Show me one?", "EchoGesture. Sign a word to your camera and it tells you if you got it right."),
    ("What are you working on now?", "Finding lung disease in CT scans, as a research intern at SRM."),
    ("Are you open to work?", "Yes! AI and ML internships where something real has to be built."),
)


def about() -> None:
    for name, w, size, room in (("about", 880, 18, 720), ("about-m", 440, 21, 330)):
        pad, body = 16, ""
        body += f'<clipPath id="f"><circle cx="50" cy="40" r="23"/></clipPath>{dot(50, 40, 23, RED)}<image clip-path="url(#f)" href="{image("face.webp")}" x="24" y="14" width="52"/>'
        body += dot(67, 57, 6.5, TEAL, f' stroke="{CARD}" stroke-width="3"') + text("Balasudhan R", 86, 37, size + 1, INK, BOLD) + text("Ask me anything", 86, 58, size - 3, DIM) + box(1, 80, w - 2, 1, LINE)
        y, n = 102, 0
        for pair in CHAT:
            for mine, words in enumerate(pair):
                lines = wrap(words, size, room)
                bw, bh = max(BODY.width(l, size) for l in lines) + pad * 2, len(lines) * size * 1.36 + 20
                x = w - 24 - bw if mine else 24
                fill, ink = (RED, DARK) if mine else (RAISED, INK)
                tail = f"M{x + bw - 18:.1f} {y + bh - 14:.1f}h18v20z" if mine else f"M{x + 18:.1f} {y + bh - 14:.1f}h-18v20z"
                bubble = f'<path d="{tail}" fill="{fill}"/>' + box(x, y, bw, bh, fill, 16) + "".join(text(l, x + pad, y + size + 9 + i * size * 1.36, size, ink) for i, l in enumerate(lines))
                body += f'<g class="once m" style="animation-delay:{n * 0.45:.2f}s;transform-origin:{x + (bw if mine else 0):.0f}px {y + bh:.0f}px">{bubble}</g>'
                y, n = y + bh + (18 if mine else 12), n + 1
        h = round(y + 12)
        save(HERE / "assets" / f"{name}.svg", w, h, "About me. " + " ".join(f"{q} {a}" for q, a in CHAT), panel(w, h) + body, "@keyframes m{from{opacity:0;transform:scale(.7)}to{opacity:1;transform:none}}.m{animation:m .35s ease-out backwards}")


# ---------------------------------------------------------------- 3. projects
# file: name, what it does, result, what the result means, colour
MAIN = {
    "echogesture": ("EchoGesture", "Learn sign language with your camera. It reads 100 American and 151 Indian signs.", "84.1%", "of 258 real test videos read right (American)", RED),
    "wafersense": ("WaferSense AI", "Finds defects on chips, measures them, then decides: pass, rework or scrap.", "95.1%", "of 307 generated test parts judged right", GOLD),
    "climatepred": ("ClimatePred AI", "Predicts tomorrow's highest temperature in six Tamil Nadu cities, and shows why.", "1.0 °C", "average error on 20 months it never saw", TEAL),
    "careerzero": ("CAREER//ZERO", "A game that trains you for placements and brings back what you forget.", "Award", "Best Implementation, among 30+ teams", BLUE),
}


def screen(file, x, y, w, turn) -> str:
    h = w * 400 / 640
    return f'<g transform="rotate({turn} {x + w / 2:.0f} {y + h / 2:.0f})">{box(x - 5, y - 18, w + 10, h + 23, DARK, 9)}{"".join(dot(x + 6 + i * 10, y - 9, 2.8, c) for i, c in enumerate(("#F5455C", "#FFB84D", "#3FD0AE")))}<image href="{image(f"shots/{file}.webp")}" x="{x}" y="{y}" width="{w}" height="{h:.1f}"/></g>'


def projects() -> None:
    folder = HERE / "assets"
    for i, (file, (name, about_it, result, meaning, colour)) in enumerate(MAIN.items()):
        label = f"{name}. {about_it} {result}: {meaning}. Opens the code."
        # the empty edge is part of the picture, so two cards always fit side by side
        side = 0 if i % 2 == 0 else 6
        w, h = 440, 318
        body = f'<clipPath id="k">{box(side, 0, w - 6, h - 8, "#000", 18)}</clipPath><g clip-path="url(#k)">{box(side, 0, w - 6, h - 8, colour)}{dot(side + 400, 300, 190, shade(colour, 0.86))}{screen(file, side + 206, 172, 262, -5)}</g>'
        body += text(name, side + 22, 46, 30, DARK, BOLD) + para(about_it, side + 22, 76, 17, 392, DARK)[0]
        body += text(result, side + 22, 206, 44, DARK, BOLD) + para(meaning, side + 22, 230, 15.5, 150, DARK)[0]
        save(folder / f"{file}.svg", w, h, label, body)

        w, h = 300, 440
        side = 0 if i % 2 == 0 else 5
        body = f'<clipPath id="k">{box(side, 0, w - 5, h - 8, "#000", 20)}</clipPath><g clip-path="url(#k)">{box(side, 0, w - 5, h - 8, colour)}{dot(side + 260, 430, 170, shade(colour, 0.86))}{screen(file, side + 62, 292, 270, -5)}</g>'
        body += text(name, side + 18, 46, 34 if len(name) < 13 else 32, DARK, BOLD) + text(result, side + 18, 116, 58, DARK, BOLD) + para(meaning, side + 18, 152, 23, 262, DARK)[0]
        save(folder / f"{file}-m.svg", w, h, label, body)

    glyphs = {"demo": '<path d="M0-8 13 0 0 8z"/>', "code": '<path d="M-3-7-10 0-3 7M9-7 16 0 9 7" fill="none" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>'}
    for kind, words in (("demo", "Live demo"), ("code", "Code")):
        # the pair under a right-hand card starts and ends where that card does
        spots = {"demo": ((0, 213), (6, 211)), "code": ((0, 214), (3, 217))}[kind]
        for edge, w, size, k, (x0, iw) in (("", 220, 18, 1, spots[0]), ("-r", 220, 18, 1, spots[1]), ("-m", 150, 24, 0.68, spots[0]), ("-r-m", 150, 24, 0.68, spots[1])):
            x0, iw, h = x0 * k, iw * k, 46
            short = words.replace("Live demo", "Demo") if w < 200 else words
            fill, ink = (INK, DARK) if kind == "demo" else (RAISED, INK)
            wide = BOLD.width(short, size) + 28
            x = x0 + (iw - wide) / 2
            body = box(x0 + 0.5, 0.5, iw - 1, 43, fill, 12, LINE if kind == "code" else "") + f'<g transform="translate({x + (2 if kind == "demo" else 4):.1f} 22)" fill="{ink}" stroke="{ink if kind == "code" else "none"}">{glyphs[kind]}</g>' + text(short, x + 28, 22 + size * 0.35, size, ink, BOLD)
            save(folder / f"{kind}{edge}.svg", w, h, words, body)


MORE = {
    "kdbank": ("KDBank", "An online bank. The same money can't be spent twice.", "Safe money transfers"),
    "campusflow": ("CampusFlow", "A fair queue for college desks. Hold your place during class.", "Fair college queues"),
    "airguard": ("AirGuard TN", "Air quality now and tomorrow in all 38 Tamil Nadu districts.", "Air in 38 districts"),
    "smarthealth": ("SmartHealth AI", "Shows how urgent symptoms look. Not a diagnosis.", "How urgent is it?"),
    "puzzle": ("8 Puzzle Solver", "Watch A*, BFS and greedy search solve the same board.", "A* against BFS"),
    "mule": ("Mule Detector", "Finds bank accounts used to move stolen money. In progress.", "In progress"),
}


def network() -> str:
    """Money moving between accounts, with one suspicious account in the middle."""
    spots = [(150, 58), (52, 30), (40, 88), (96, 112), (212, 108), (252, 62), (228, 22), (118, 18), (274, 112), (16, 56)]
    links = [(1, 0), (2, 0), (3, 0), (7, 0), (0, 4), (0, 5), (0, 6), (5, 8), (9, 1), (4, 8)]
    out = box(0, 0, 293, 130, "#17181D") + "".join(f'<path d="M{spots[a][0]} {spots[a][1]}L{spots[b][0]} {spots[b][1]}" stroke="{RED if 0 in (a, b) else "#4A4D57"}" stroke-width="2"/>' for a, b in links)
    return out + "".join(dot(x, y, 16 if not i else 8, RED if not i else "#8D9099", ' stroke="#17181D" stroke-width="3"') for i, (x, y) in enumerate(spots))


def more() -> None:
    for i, (file, (name, about_it, short)) in enumerate(MORE.items()):
        for edge, w, h, pic, size in (("", 293, 242, 130, 21), ("-m", 220, 208, 112, 25)):
            iw = w - 8
            x = (0, 4, 8)[i % 3]
            art = f'<g transform="translate({x} 0) scale({iw / 293:.3f})">{network()}</g>' if file == "mule" else f'<image href="{image(f"shots/{file}.webp")}" x="{x}" y="0" width="{iw}" height="{iw * 0.625:.0f}"/>'
            body = box(x + 0.5, 0.5, iw - 1, h - 9, CARD, 16, LINE) + f'<clipPath id="k"><path d="M{x} {pic}V16a16 16 0 0 1 16-16h{iw - 32}a16 16 0 0 1 16 16V{pic}z"/></clipPath><g clip-path="url(#k)">{art}</g>'
            if edge:
                body += text(name, x + 14, pic + 42, size if BOLD.width(name, size) < iw - 26 else size * (iw - 26) / BOLD.width(name, size), INK, BOLD) + text(short, x + 14, pic + 74, 19, GREY)
            else:
                body += text(name, x + 18, pic + 36, size, INK, BOLD) + para(about_it, x + 18, pic + 62, 15.5, iw - 34)[0]
            save(HERE / "assets" / f"{file}{edge}.svg", w, h, f"{name}. {about_it} {'Opens the code' if file == 'mule' else 'Opens the live demo'}.", body)


# ---------------------------------------------------------------- 4. tools, on turning rings
RINGS = (
    ("Languages and web", RED, (("python", "Python"), ("openjdk", "Java"), ("javascript", "JavaScript"), ("cplusplus", "C++"), ("c", "C"), ("react", "React"), ("nodedotjs", "Node.js"), ("html5", "HTML"), ("threedotjs", "Three.js"))),
    ("AI and machine learning", GOLD, (("pytorch", "PyTorch"), ("opencv", "OpenCV"), ("mediapipe", "MediaPipe"), ("ultralytics", "YOLO11"), ("scikitlearn", "scikit-learn"), ("onnx", "ONNX"), ("tensorflow", "TensorFlow"), ("pandas", "pandas"), ("numpy", "NumPy"))),
    ("Back end, data and shipping", TEAL, (("fastapi", "FastAPI"), ("flask", "Flask"), ("docker", "Docker"), ("postgresql", "PostgreSQL"), ("mysql", "MySQL"), ("mongodb", "MongoDB"), ("githubactions", "Actions"), ("vercel", "Vercel"), ("linux", "Linux"))),
)


def stack() -> None:
    for name, w, rx, ry, gap, top, k, title in (("stack", 880, 370, 46, 186, 132, 1.0, 24), ("stack-m", 440, 172, 62, 232, 154, 1.18, 27)):
        h = top + gap * 2 + ry + 80
        # one trip round the ring; each tool starts at its own place. The far half fades and shrinks.
        steps, front = "", ""
        for i in range(37):
            a = i * math.pi / 18
            near = (math.sin(a) + 1) / 2
            steps += f"{i / 0.36:.2f}%{{transform:translate({rx * math.cos(a):.1f}px,{ry * math.sin(a):.1f}px) scale({k * (0.58 + 0.42 * near):.3f});opacity:{0.28 + 0.72 * near:.2f}}}"
        style = f"@keyframes r{{{steps}}}.r{{animation:r 60s linear infinite}}@keyframes l{{0%,4%,46%,100%{{opacity:0}}12%,38%{{opacity:1}}}}.l{{animation:l 60s linear infinite}}@keyframes b{{0%,50%{{visibility:hidden}}50.01%,100%{{visibility:visible}}}}@keyframes f{{0%,50%{{visibility:visible}}50.01%,100%{{visibility:hidden}}}}.b{{animation:b 60s linear infinite}}.f{{animation:f 60s linear infinite}}"
        body = panel(w, h) + text("Tools I use", 24, 44, title, INK, BOLD)
        for j, (group, colour, tools) in enumerate(RINGS):
            cy = top + j * gap
            back, front = "", ""
            for i, (slug, words) in enumerate(tools):
                late = -60 * i / len(tools) - j * 3
                face = dot(0, 0, 27, RAISED, f' stroke="{colour}" stroke-opacity=".55" stroke-width="1.5"') + icon(slug, 0, 0, 29)
                for layer in "bf":
                    named = f'<g class="l" style="animation-delay:{late:.2f}s">{text(words, 0, 46, 15.5, INK, BODY, "middle")}</g>' if layer == "f" else ""
                    item = f'<g class="{layer}" style="animation-delay:{late:.2f}s"><g class="r" style="animation-delay:{late:.2f}s">{face}{named}</g></g>'
                    if layer == "b":
                        back += item
                    else:
                        front += item
            orbit = f'<ellipse rx="{rx}" ry="{ry}" fill="none" stroke="{LINE}" stroke-width="1.5"/>'
            size = 19 if w > 500 else 21
            middle = text(group if w > 500 else group.replace("Back end, data and shipping", "Back end and data"), 0, 0, size, colour, BOLD, "middle")
            body += f'<g transform="translate({w / 2} {cy})">{orbit}{back}{middle}{front}</g>'
        save(HERE / "assets" / f"{name}.svg", w, h, "Tools I use. " + " ".join(f"{g}: {', '.join(t for _, t in tools)}." for g, _, tools in RINGS), body, style)


# ---------------------------------------------------------------- 5. award and experience
PATH = (
    ("Dec 2026", "Winter research intern", "Machine Vision Intelligence Lab, SRM"),
    ("2026", "Samsung PRISM XR Hackathon", "Entered Track 2 with EchoGesture"),
    ("2026", "Full-stack intern", "Tamizhan Skills, RISE program"),
    ("2024", "B.Tech in computer science", "SRM, Kattankulathur. NPTEL certified in Java"),
)


def trophy(cx, y, k) -> str:
    return f"""<defs><linearGradient id="g"><stop offset="0" stop-color="#8A5212"/><stop offset=".28" stop-color="#FFE3A3"/><stop offset=".5" stop-color="#FFB84D"/><stop offset="1" stop-color="#8A5212"/></linearGradient><radialGradient id="h"><stop offset="0" stop-color="{GOLD}" stop-opacity=".3"/><stop offset="1" stop-color="{GOLD}" stop-opacity="0"/></radialGradient></defs>
<g transform="translate({cx} {y}) scale({k})"><circle cy="66" r="118" fill="url(#h)"/><path d="M-44 16c-34-6-38 44 4 50M44 16c34-6 38 44-4 50" fill="none" stroke="url(#g)" stroke-width="9"/><path d="M-48 2h96c2 52-14 82-36 88v18h-24V90C-34 84-50 54-48 2z" fill="url(#g)"/><ellipse cy="2" rx="48" ry="9" fill="#6E3F0B"/><ellipse cy="2" rx="48" ry="9" fill="none" stroke="#FFE3A3" stroke-width="2.500"/><path d="M-12 106h24l8 16h-40z" fill="url(#g)"/><path d="M-36 122h72v24h-72z" fill="{RAISED}" stroke="{LINE}"/><path d="M0 26l6.500 13 14.500 2-10.500 10 2.500 14.500L0 58.700l-13 6.800 2.500-14.500L-21 41l14.500-2z" fill="#8A5212"/></g>"""


def journey() -> None:
    label = "Best Implementation Award at Iridescence 1.0, a 36-hour hackathon with more than 30 teams, for CAREER//ZERO. " + " ".join(f"{a}: {b}, {c}." for a, b, c in PATH)
    w, h = 880, 366
    body = panel(w, h) + trophy(180, 48, 1.02) + text("Best Implementation Award", 180, 254, 23, INK, BOLD, "middle") + text("Iridescence 1.0, 36-hour hackathon", 180, 283, 17, GREY, BODY, "middle") + text("30+ teams. We built CAREER//ZERO", 180, 307, 17, GREY, BODY, "middle")
    body += box(371, 58, 2, 252, LINE)
    for i, (when, what, where) in enumerate(PATH):
        y = 58 + i * 80
        body += dot(372, y, 7, (RED, GOLD, TEAL, BLUE)[i], f' stroke="{CARD}" stroke-width="4"') + text(when, 398, y + 6, 17, (RED, GOLD, TEAL, BLUE)[i], BOLD) + text(what, 494, y + 6, 20, INK, BOLD) + text(where, 494, y + 32, 17, GREY)
    save(HERE / "assets" / "journey.svg", w, h, label, body)
    w, h = 440, 770
    body = panel(w, h) + trophy(220, 48, 1.05) + text("Best Implementation Award", 220, 262, 28, INK, BOLD, "middle") + text("Iridescence 1.0, 36-hour hackathon", 220, 296, 21, GREY, BODY, "middle") + text("30+ teams. We built CAREER//ZERO", 220, 324, 21, GREY, BODY, "middle")
    body += box(33, 378, 2, 312, LINE)
    for i, (when, what, where) in enumerate(PATH):
        y = 378 + i * 100
        body += dot(34, y, 8, (RED, GOLD, TEAL, BLUE)[i], f' stroke="{CARD}" stroke-width="4"') + text(when, 58, y + 7, 20, (RED, GOLD, TEAL, BLUE)[i], BOLD) + text(what, 58, y + 33, 23, INK, BOLD) + text(where.replace("SRM, Kattankulathur. ", "SRM. "), 58, y + 61, 19, GREY)
    save(HERE / "assets" / "journey-m.svg", w, h, label, body)


# ---------------------------------------------------------------- 6. languages and rhythm (live)
TINT = {"Python": BLUE, "Java": GOLD, "JavaScript": "#F3E05B", "HTML": RED, "CSS": "#B08CFF", "Shell": TEAL, "TypeScript": "#4C8DDB"}


def ring(cx, cy, r, thick, parts) -> str:
    out, at = "", -math.pi / 2
    for share, colour in parts:
        end = at + 2 * math.pi * min(share, 0.9999)
        out += f'<path d="M{cx + r * math.cos(at):.2f} {cy + r * math.sin(at):.2f}A{r} {r} 0 {int(share > 0.5)} 1 {cx + r * math.cos(end):.2f} {cy + r * math.sin(end):.2f}" fill="none" stroke="{colour}" stroke-width="{thick}"/>'
        at = end
    return out


def languages(data, folder: Path) -> None:
    count = Counter({k: v for k, v in data["languages"].items() if k != "Jupyter Notebook"})  # notebooks are mostly saved output
    total = sum(count.values())
    top = [(k, v / total) for k, v in count.most_common(5)]
    top.append(("Other", 1 - sum(s for _, s in top)))
    colours = [TINT.get(k, DIM) if k != "Other" else "#4A4D57" for k, _ in top]
    label = "Languages in my public code, without notebooks. " + ", ".join(f"{k} {s:.1%}" for k, s in top) + "."
    parts = [(s, c) for (_, s), c in zip(top, colours)]
    w, h = 440, 296
    body = panel(w - 6, h - 8) + text("Languages I write", 22, 42, 22, INK, BOLD) + ring(118, 168, 66, 26, parts) + text(f"{top[0][1]:.0%}", 118, 175, 30, INK, BOLD, "middle") + text(top[0][0], 118, 195, 15, GREY, BODY, "middle")
    for i, ((k, s), c) in enumerate(zip(top, colours)):
        body += box(230, 88 + i * 30, 12, 12, c, 3) + text(k, 252, 99 + i * 30, 17, INK) + text(f"{s:.1%}", 410, 99 + i * 30, 17, GREY, BODY, "end")
    save(folder / "languages.svg", w, h, label, body)
    w, h = 300, 440
    body = panel(w - 5, h - 8) + text("Languages", 20, 46, 30, INK, BOLD) + ring(147, 158, 66, 26, parts) + text(f"{top[0][1]:.0%}", 147, 169, 34, INK, BOLD, "middle")
    for i, ((k, s), c) in enumerate(list(zip(top, colours))[:5]):
        body += box(20, 262 + i * 34, 15, 15, c, 4) + text(k, 46, 277 + i * 34, 23, INK) + text(f"{s:.0%}", 275, 277 + i * 34, 23, GREY, BODY, "end")
    save(folder / "languages-m.svg", w, h, label, body)


def streaks(days) -> tuple[int, int]:
    best = run = 0
    for _, n in days:
        run = run + 1 if n else 0
        best = max(best, run)
    now, past = 0, [n for _, n in days]
    if past and not past[-1]:
        past.pop()  # today is not over yet
    while past and past.pop():
        now += 1
    return now, best


def rhythm(data, folder: Path) -> None:
    now, best = streaks(data["days"])
    last = data["days"][-30:]
    active, month = sum(1 for _, n in last if n), sum(n for _, n in last)
    label = f"Last 30 days: {month} contributions on {active} days. Current streak {now} days, longest streak {best} days."
    facts = ((month, "contributions"), (now, "days in a row now"), (best, "days, best streak"))

    def dial(cx, cy, r):
        out = ""
        for i, (_, n) in enumerate(last):
            a, b = (2 * math.pi * (i + e) / 30 - math.pi / 2 for e in (0.12, 0.88))
            out += f'<path d="M{cx + r * math.cos(a):.1f} {cy + r * math.sin(a):.1f}A{r} {r} 0 0 1 {cx + r * math.cos(b):.1f} {cy + r * math.sin(b):.1f}" fill="none" stroke="{RED if n else LINE}" stroke-width="26"/>'
        return out

    w, h = 440, 296
    body = f'<g transform="translate(6 0)">{panel(w - 6, h - 8)}{text("Last 30 days", 22, 42, 22, INK, BOLD)}{dial(118, 168, 66)}{text(active, 118, 175, 34, INK, BOLD, "middle")}{text("active days", 118, 195, 15, GREY, BODY, "middle")}'
    for i, (n, words) in enumerate(facts):
        body += text(n, 240, 118 + i * 58, 32, (RED, GOLD, TEAL)[i], BOLD) + text(words, 240, 139 + i * 58, 16, GREY)
    save(folder / "rhythm.svg", w, h, label, body + "</g>")
    w, h = 300, 440
    body = f'<g transform="translate(5 0)">{panel(w - 5, h - 8)}{text("Last 30 days", 20, 46, 30, INK, BOLD)}{dial(147, 158, 66)}{text(active, 147, 160, 40, INK, BOLD, "middle")}{text("active", 147, 183, 21, GREY, BODY, "middle")}'
    for i, (n, words) in enumerate(facts):
        body += text(n, 78, 296 + i * 50, 33, (RED, GOLD, TEAL)[i], BOLD, "end") + text(words, 88, 294 + i * 50, 21, GREY)
    save(folder / "rhythm-m.svg", w, h, label, body + "</g>")


# ---------------------------------------------------------------- 7. the year in blocks (live)
def blocks(data, folder: Path) -> None:
    days = [(date.fromisoformat(d), n) for d, n in data["days"]]
    peak_day, peak = max(days, key=lambda d: d[1])
    label = f"{data['total']} contributions in the last year. Best day: {peak} on {peak_day.day} {peak_day:%B}. Taller blocks mean more work."
    for name, w, h, weeks, cw, ch, ox, oy, tall in (("blocks", 880, 430, 20, 30, 8.8, 236, 138, 104), ("blocks-m", 440, 462, 13, 20.5, 8.6, 156, 214, 110)):
        first = days[-1][0] - timedelta(days=(days[-1][0].weekday() + 1) % 7 + 7 * (weeks - 1))
        shown = [(d, n) for d, n in days if d >= first]
        body, tag, seen = "", "", set()
        for d, n in sorted(shown, key=lambda s: ((s[0] - first).days // 7 + (s[0] - first).days % 7, (s[0] - first).days)):
            i, j = divmod((d - first).days, 7)
            x, y = ox + (i - j) * cw, oy + (i + j) * ch
            up = 3 + (tall * math.sqrt(n / peak) if n else 0)
            k = math.sqrt(n / peak)
            c = "#24262C" if not n else GOLD if n == peak else "#" + "".join(f"{round(a + (b - a) * k):02X}" for a, b in ((110, 255), (28, 84), (44, 104)))
            a, b = cw * 0.9, ch * 0.9
            cube = f'<path d="M{x - a:.1f} {y - up:.1f}l{a:.1f} {b:.1f}v{up:.1f}l{-a:.1f} {-b:.1f}z" fill="{shade(c, 0.55)}"/><path d="M{x + a:.1f} {y - up:.1f}l{-a:.1f} {b:.1f}v{up:.1f}l{a:.1f} {-b:.1f}z" fill="{shade(c, 0.76)}"/><path d="M{x:.1f} {y - up - b:.1f}l{a:.1f} {b:.1f}l{-a:.1f} {b:.1f}l{-a:.1f} {-b:.1f}z" fill="{c}"/>'
            body += cube
            if n == peak and not tag:
                words = f"{n} on {d.day} {d:%b}"
                size = 16 if w > 500 else 20
                wide = BOLD.width(words, size) + 22
                tag = f'<path d="M{x:.1f} {y - up - 10:.1f}v-18" stroke="{INK}" stroke-width="2"/>' + box(x - wide / 2, y - up - 56, wide, 30, INK, 9) + text(words, x, y - up - 35, size, DARK, BOLD, "middle")
            if d.day <= 7 and d.month not in seen and i < weeks - 1:
                seen.add(d.month)
                mx, my = ox + (i - 7) * cw, oy + (i + 7) * ch
                if mx > 60:
                    body += text(f"{d:%b}", mx - 4, my + 14, 16 if w > 500 else 20, DIM, BODY, "end")
        big, small = (52, 18) if w > 500 else (58, 22)
        words = "contributions in the last year"
        if w > 500:
            head = text(data["total"], w - 24, 62, big, INK, BOLD, "end") + text(words, w - 24, 90, small, GREY, BODY, "end")
        else:
            head = text(data["total"], 22, 66, big, INK, BOLD) + text(words, 22, 98, small, GREY)
        span = f"Showing the last {weeks} weeks. Taller means more."
        save(folder / f"{name}.svg", w, h, label, panel(w, h) + head + body + tag + text(span, 24, h - 22, 16 if w > 500 else 18, DIM))


# ---------------------------------------------------------------- 8. contact
def contact() -> None:
    art = {
        "email": ("Email", RED, '<path d="M2 5h20v14H2zM2 6l10 8 10-8" fill="none" stroke-width="2.400" stroke-linejoin="round"/>'),
        "linkedin": ("LinkedIn", BLUE, '<path d="M5 9v10M5 5v.1M10 19V9M10 13c0-5 9-5 9 0v6" fill="none" stroke-width="3" stroke-linecap="round"/>'),
        "portfolio": ("Portfolio", GOLD, '<path d="M12 2a10 10 0 1 0 0 20 10 10 0 0 0 0-20zM2 12h20M12 2c-6 6-6 14 0 20M12 2c6 6 6 14 0 20" fill="none" stroke-width="2.200"/>'),
    }
    for i, (file, (words, colour, path)) in enumerate(art.items()):
        for edge, w, size in (("", 293, 23), ("-m", 200, 26)):
            x, iw = (0, 4, 8)[i % 3], w - 8
            wide = BOLD.width(words, size) + 36
            at = x + (iw - wide) / 2
            body = box(x, 0, iw, 64, colour, 16) + f'<g transform="translate({at:.1f} 20)" stroke="{DARK}">{path}</g>' + text(words, at + 36, 32 + size * 0.35, size, DARK, BOLD)
            save(HERE / "assets" / f"{file}{edge}.svg", w, 68, words, body)


# ---------------------------------------------------------------- live numbers
def fetch(token: str) -> dict:
    query = """query($user:String!){user(login:$user){
      contributionsCollection{contributionCalendar{totalContributions weeks{contributionDays{date contributionCount}}}}
      repositories(first:100,ownerAffiliations:OWNER,isFork:false,privacy:PUBLIC){totalCount nodes{languages(first:20){edges{size node{name}}}}}}}"""
    request = urllib.request.Request(
        "https://api.github.com/graphql",
        json.dumps({"query": query, "variables": {"user": USER}}).encode(),
        {"Authorization": f"Bearer {token}", "Content-Type": "application/json"},
    )
    with urllib.request.urlopen(request, timeout=30) as reply:
        user = json.load(reply)["data"]["user"]
    calendar, sizes = user["contributionsCollection"]["contributionCalendar"], Counter()
    for repo in user["repositories"]["nodes"]:
        for edge in repo["languages"]["edges"]:
            sizes[edge["node"]["name"]] += edge["size"]
    days = [(d["date"], d["contributionCount"]) for week in calendar["weeks"] for d in week["contributionDays"]]
    return {"total": calendar["totalContributions"], "repos": user["repositories"]["totalCount"], "days": days, "languages": dict(sizes)}


if __name__ == "__main__":
    if sys.argv[1:2] == ["live"]:
        saved = os.environ.get("PROFILE_DATA")  # numbers from a file, for trying a design without a token
        numbers = json.loads(Path(saved).read_text()) if saved else fetch(os.environ["GITHUB_TOKEN"])
        for draw in (header, languages, rhythm, blocks):
            draw(numbers, Path(sys.argv[2]))
    else:
        for draw in (about, projects, more, stack, journey, contact):
            draw()
