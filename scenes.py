"""The drawn night scenes: the banner, one small scene for each project and the city of contributions.

Everything here is original and made of simple shapes. Colours: midnight black, cobalt blue, moonlight and one warm lamp light.
"""

import math
import random

NIGHT, DEEP, COBALT, SKY, MIST, MOON, LAMP = "#04070F", "#0A1638", "#1F5EE8", "#6E9CFF", "#C4D6FF", "#F3F7FF", "#FFC873"


def motion(name, values, seconds, begin=0.0, more=""):
    return f'<animate attributeName="{name}" values="{";".join(map(str, values))}" dur="{seconds}s" begin="{begin}s" repeatCount="indefinite"{more}/>'


def drift(values, seconds, kind="translate", begin=0.0):
    return f'<animateTransform attributeName="transform" type="{kind}" values="{";".join(values)}" dur="{seconds}s" begin="{begin}s" repeatCount="indefinite"/>'


def rect(x, y, w, h, fill, more="", inside=""):
    return f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" fill="{fill}"{more}>{inside}</rect>'


def dot(x, y, r, fill, more="", inside=""):
    return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="{fill}"{more}>{inside}</circle>'


def path(d, fill="none", stroke="none", width=0.0, more="", inside=""):
    line = f' stroke="{stroke}" stroke-width="{width}" stroke-linecap="round" stroke-linejoin="round"' if width else ""
    return f'<path d="{d}" fill="{fill}"{line}{more}>{inside}</path>'


def fade(name, stops, vertical=True):
    end = 'x2="0" y2="1"' if vertical else 'x2="1" y2="0"'
    return f'<linearGradient id="{name}" x1="0" y1="0" {end}>' + "".join(f'<stop offset="{o}" stop-color="{c}" stop-opacity="{a}"/>' for o, c, a in stops) + "</linearGradient>"


def halo(name, colour, strength=0.5):
    return f'<radialGradient id="{name}"><stop offset="0" stop-color="{colour}" stop-opacity="{strength}"/><stop offset=".45" stop-color="{colour}" stop-opacity="{strength * 0.3:.2f}"/><stop offset="1" stop-color="{colour}" stop-opacity="0"/></radialGradient>'


def stars(w, h, n, seed):
    pick, out = random.Random(seed), ""
    for i in range(n):
        x, y, r = pick.uniform(0, w), h * pick.random() ** 1.5, pick.choice((0.5, 0.6, 0.8, 1.1))
        blink = motion("opacity", (1, 0.25, 1), f"{pick.uniform(3, 7):.1f}", -round(pick.uniform(0, 6), 1)) if i % 5 == 0 else ""
        out += dot(x, y, r, MOON if i % 3 else SKY, f' opacity="{pick.uniform(0.45, 1):.2f}"', blink)
    return out


def glint(x, y, r, seconds=5, begin=0.0):
    """The four-pointed star of light."""
    k = r * 0.09
    d = f"M{x} {y - r}L{x + k:.1f} {y - k:.1f}L{x + r} {y}L{x + k:.1f} {y + k:.1f}L{x} {y + r}L{x - k:.1f} {y + k:.1f}L{x - r} {y}L{x - k:.1f} {y - k:.1f}Z"
    return path(d, MOON, inside=motion("opacity", (0.15, 1, 0.15), seconds, begin))


def cloud(x, y, size, seed, tones, spread=2.4, puffs=11):
    """A tall summer cloud: round puffs drawn three times, so that light falls on the upper side."""
    pick, balls = random.Random(seed), []
    for i in range(puffs):
        t = i / (puffs - 1) * 2 - 1
        balls.append((x + t * size * spread, y - (1 - t * t) * size * pick.uniform(0.35, 1.0), size * (0.36 + 0.34 * (1 - t * t)) * pick.uniform(0.85, 1.15)))
    out = ""
    for colour, dx, dy, k in zip(tones, (0, 0.05, 0.1), (0, 0.09, 0.24), (1, 0.97, 0.9)):
        out += "".join(dot(a + size * dx, b + size * dy, r * k, colour) for a, b, r in balls) + rect(x - size * spread, y - size * 0.1 + size * dy, size * spread * 2, size * 0.44, colour, f' rx="{size * 0.2:.1f}"')
    return out


def shooting(x, y, length, seconds, begin):
    line = f'<path d="M0 0L{length} {-length * 0.42:.0f}" stroke="url(#tail)" stroke-width="2" stroke-linecap="round" opacity="0">{motion("opacity", (0, 0, 1, 0, 0), seconds, begin, " keyTimes=&quot;0;.02;.05;.1;1&quot;".replace("&quot;", chr(34)))}'
    move = f'<animateTransform attributeName="transform" type="translate" values="{x} {y};{x - 190} {y + 80};{x - 190} {y + 80}" keyTimes="0;.1;1" dur="{seconds}s" begin="{begin}s" repeatCount="indefinite"/>'
    return line + move + "</path>"


def towers(x0, x1, base, low, high, seed, colour, lights=0.25, step=(9, 20)):
    pick, out, x = random.Random(seed), "", x0
    while x < x1:
        w, h = pick.uniform(*step), pick.uniform(low, high)
        out += rect(x, base - h, w + 0.6, h, colour)
        for wx in range(int(w // 5)):
            for wy in range(int(h // 7)):
                if pick.random() < lights:
                    out += rect(x + 2.4 + wx * 5, base - h + 4 + wy * 7, 1.9, 2.6, LAMP if pick.random() < 0.7 else MIST, ' opacity=".9"')
        x += w
    return out


def person(x, y, k):
    """Someone in an open jacket seen from behind, looking out to sea. Hair and jacket move in the wind."""
    ink, edge = "#02040A", "#5C8DFF"
    legs = path("M-6.4 -40L-6.8 -2L-9 0H-2.2L-.4 -34L1.4 0H7.6L6.8 -2L6.6 -40Z", ink)
    coat = [f"M-2.6 -65.4C-7.6 -64.4 -9.4 -61.4 -9.8 -56L-10.4 -34Q-10.6 -29 -{a} -25.4Q-6 -27.4 0 -26.4Q6 -27.6 {b} -{c}Q11.4 -31 10.4 -36L9.8 -56C9.4 -61.4 7.6 -64.4 2.6 -65.4Z" for a, b, c in ((11, 13.4, 25), (10.2, 18, 28.4), (11, 13.4, 25))]
    # five locks of hair, all blown the same way
    hair = [f"M-5.6 -72C-7.2 -75.4 -6.6 -79.4 -4.4 -81.6Q-4 -84 {-1 + t} -{85.4 + t}Q-.4 -84.2 .4 -83.8Q2.4 -85.6 {6 + t} -85.2Q4.4 -83.6 4.8 -82.6Q7 -83.2 {9.6 + t} -81.4Q7 -80.6 6.8 -79.4Q8.6 -79 {10 + t} -76.6Q7.4 -77 6.6 -76Q7 -73.4 {8.2 + t} -71.6Q5.6 -72 5 -70.6C3.6 -68.4 1.8 -67.6 0 -67.6C-2.6 -67.6 -4.6 -69 -5.6 -72Z" for t in (0, 1.1, 0)]
    out = legs + path("M-2.1 -69H2.1V-63H-2.1Z", ink) + path(coat[0], ink, inside=motion("d", coat, 3.4)) + path(hair[0], ink, inside=motion("d", hair, 2.6))
    out += path("M-9.6 -56C-11.6 -49 -11.8 -42 -10.2 -36.4M9.6 -56C11.6 -49 11.8 -42 10.2 -36.4", stroke=ink, width=3)
    out += path("M3 -65C7.8 -64.2 9.9 -61.4 10.4 -56C12.4 -49.6 13.2 -43 11.8 -37", stroke=edge, width=0.9)
    return f'<g transform="translate({x} {y}) scale({k})">{out}</g>'


def banner(w, h):
    sea, mx, my, r = 292, 640, 146, 88
    out = "<defs>" + fade("sky", ((0, NIGHT, 1), (0.42, "#0A1C52", 1), (0.8, "#1C4DC0", 1), (1, "#7FA9FF", 1))) + fade("sea", ((0, "#3C6FE0", 1), (0.12, "#1A3F9C", 1), (1, "#050B1E", 1)))
    out += fade("tail", ((0, MOON, 1), (1, MOON, 0)), False) + halo("glow", SKY, 0.7) + halo("lamp", LAMP, 0.8) + fade("shade", ((0, NIGHT, 0.72), (0.55, NIGHT, 0.35), (1, NIGHT, 0)), False)
    out += f'<radialGradient id="moon" cx=".4" cy=".36"><stop offset="0" stop-color="#FFFFFF"/><stop offset=".7" stop-color="#E2ECFF"/><stop offset="1" stop-color="#B7CDFF"/></radialGradient><clipPath id="water"><rect y="{sea}" width="{w}" height="{h - sea}"/></clipPath></defs>'
    out += rect(0, 0, w, sea + 2, "url(#sky)") + stars(w, sea * 0.85, 150, 4) + glint(498, 58, 13, 5) + glint(782, 44, 10, 6, -2) + glint(414, 118, 7, 4, -1)
    out += shooting(560, 40, 74, 13, 1) + shooting(860, 26, 56, 17, 8)
    out += dot(mx, my, 210, "url(#glow)") + dot(mx, my, r, "url(#moon)")
    out += "".join(dot(mx + a, my + b, c, "#A9C2FA", ' opacity=".35"') for a, b, c in ((-30, -26, 15), (18, -44, 9), (30, 8, 19), (-22, 32, 11), (4, 52, 7), (-54, 6, 7)))
    far, mid, near = ("#86ACFF", "#3E6FDD", "#2A56BE"), ("#A9C4FF", "#2F5FCE", "#183F9E"), ("#C9DAFF", "#2450B4", "#102C74")
    out += f'<g>{cloud(520, 270, 36, 3, far, 2.2)}{cloud(792, 270, 44, 8, far, 2.6)}{drift(("0 0", "14 0", "0 0"), 60)}</g>'
    out += f'<g>{cloud(508, 292, 40, 12, mid, 2.3, 13)}{cloud(846, 290, 40, 21, mid, 2.4)}{drift(("0 0", "-18 0", "0 0"), 46)}</g>'
    out += f'<g>{cloud(706, 296, 24, 30, near, 3)}{drift(("0 0", "22 0", "0 0"), 40)}</g>'
    # the sea, with the moon's path of light
    out += rect(0, sea, w, h - sea, "url(#sea)")
    pick, water = random.Random(9), ""
    for i in range(46):
        t = i / 45
        y, half = sea + 3 + t * (h - sea - 8), (16 + 96 * t) * pick.uniform(0.35, 1)
        x = mx + pick.uniform(-1, 1) * (8 + 34 * t)
        water += rect(x - half / 2, y, half, 1 + 1.5 * t, MOON, f' rx="1" opacity="{0.85 - 0.45 * t:.2f}"', motion("width", (f"{half:.0f}", f"{half * 0.55:.0f}", f"{half:.0f}"), f"{pick.uniform(2.2, 4.6):.1f}", -round(pick.uniform(0, 4), 1)))
    for _ in range(40):
        y = pick.uniform(sea + 6, h)
        water += rect(pick.uniform(0, w), y, pick.uniform(10, 46), 1, SKY, ' opacity=".28"')
    out += f'<g clip-path="url(#water)">{water}</g>'
    # the lighthouse of Chennai, with its turning beam
    lx = 806
    beam = path(f"M{lx} 206L{lx - 260} 150V196Z", "url(#beam)", inside=motion("opacity", (0, 0.75, 0, 0), 9, 0, ' keyTimes="0;.18;.36;1"')) + path(f"M{lx} 206L{lx + 160} 168V206Z", "url(#beam2)", inside=motion("opacity", (0, 0, 0.75, 0), 9, 0, ' keyTimes="0;.5;.68;.86"'))
    beam += fade("beam", ((0, LAMP, 0), (1, LAMP, 0.75)), False) + fade("beam2", ((0, LAMP, 0.75), (1, LAMP, 0)), False)
    out += beam + path(f"M{lx - 8} 300L{lx - 6} 214H{lx + 6}L{lx + 8} 300Z", "#081230") + path(f"M{lx - 44} 302C{lx - 30} 288 {lx - 12} 290 {lx} 289S{lx + 34} 292 {lx + 48} 302Z", "#050B1E") + path(f"M{lx - 9} 214H{lx + 9}V210H{lx - 9}ZM{lx - 5} 210V201H{lx + 5}V210ZM{lx - 7} 201H{lx + 7}L{lx} 193Z", "#081230") + dot(lx, 206, 20, "url(#lamp)") + rect(lx - 3.5, 202.5, 7, 6.5, LAMP)
    out += "".join(rect(lx - 6.6 - i * 0.35, 230 + i * 20, 13.2 + i * 0.7, 8, "#1B3C8F") for i in range(3))
    # the shore wall, the power lines and the person
    out += path(f"M486 {h}C540 366 620 358 700 354S820 346 {w} 340V{h}Z", "#02040A") + path(f"M486 {h}C540 366 620 358 700 354S820 346 {w} 340", stroke="#3E74F0", width=1.2, more=' opacity=".8"')
    for px, top in ((566, 226), (752, 192)):
        out += path(f"M{px} 362V{top}M{px - 17} {top + 12}H{px + 17}M{px - 12} {top + 26}H{px + 12}", stroke="#02040A", width=3)
    out += "".join(path(f"M{566 + d} {238 + j * 14}Q{659 + d} {262 + j * 15} {752 + d} {204 + j * 14}Q{830 + d} {232 + j * 13} 912 {184 + j * 12}", stroke="#02040A", width=1.1) for j, d in ((0, -17), (0, 17), (1, -12), (1, 12)))
    grass = random.Random(2)
    out += "".join(path(f"M{x} {371 - (x - 560) * 0.084:.0f}q{grass.uniform(-4, 5):.1f} {-grass.uniform(5, 13):.1f} {grass.uniform(3, 9):.1f} {-grass.uniform(7, 15):.1f}", stroke="#02040A", width=1.6) for x in range(560, w, 9))
    return out + person(668, 357, 1.12) + rect(0, 0, 520, h, "url(#shade)")


# ---------------------------------------------------------------- one small scene for each project, 184 by 112
def _night(name, seed, low="#1C4DC0"):
    return "<defs>" + fade(name, ((0, NIGHT, 1), (0.55, "#0B2060", 1), (1, low, 1))) + "</defs>" + rect(0, 0, 184, 112, f"url(#{name})") + stars(184, 74, 34, seed)


def hand():
    """A signing hand that leaves light behind it."""
    out = _night("a", 1) + "<defs>" + halo("ah", SKY, 0.7) + "</defs>" + dot(98, 58, 62, "url(#ah)")
    for i, (dx, o) in enumerate(((-46, 0.2), (-31, 0.34), (-16, 0.55))):
        out += f'<g transform="translate({dx} {6 - i * 2})" opacity="{o}">{_hand(COBALT, 0)}{motion("opacity", (o * 0.4, o, o * 0.4), 3, -i * 0.4)}</g>'
    out += _hand(MOON, 1)
    tips = ((96, 36), (107, 28), (118, 31), (128, 41), (83, 62))
    return out + "".join(path(f"M{x - 52} {y + 9}Q{x - 24} {y - 12} {x} {y}", stroke=SKY, width=1.3, more=' stroke-dasharray="60" ', inside=motion("stroke-dashoffset", (60, 0, 0, 60), 4, -i * 0.15)) for i, (x, y) in enumerate(tips))


def _hand(colour, solid):
    line = f'fill="none" stroke="{colour}" stroke-linecap="round" stroke-linejoin="round"'
    fingers = "M98 66L96 40M106 62L107 32M114 62L118 35M121 66L128 45M98 78L84 64"
    palm = "M96 64Q110 56 124 66L121 86Q119 94 118 116H100Q100 96 96 88Z"
    if solid:
        return f'<path d="{fingers}" {line} stroke-width="8.6"/>' + path(palm, colour) + path("M103 74Q111 70 119 76M102 82Q109 80 113 86", stroke="#8FAEF5", width=1.2)
    return f'<path d="{fingers}" {line} stroke-width="8.6"/>' + path(palm, colour)


def chip():
    """A chip under inspection, with the scan passing over it."""
    out = _night("b", 2, "#123A9A") + "<defs>" + halo("bh", COBALT, 0.95) + fade("scan", ((0, SKY, 0), (1, SKY, 0.75))) + "</defs>" + dot(92, 62, 78, "url(#bh)")
    for i in range(7):
        a = 62 + i * 10
        out += path(f"M{a} 34V{18 - i % 3 * 5}H{a + (i - 3) * 7}V-2M{a} 90V{100 + i % 3 * 4}V114", stroke=SKY, width=1.1, more=' opacity=".6"') + path(f"M58 {32 + i * 10}H{38 - i % 2 * 9}V{26 + i * 11}H-2M126 {32 + i * 10}H{146 + i % 2 * 9}V{26 + i * 11}H186", stroke=SKY, width=1.1, more=' opacity=".6"')
        out += rect(a - 2, 27, 4, 8, MIST) + rect(a - 2, 89, 4, 8, MIST) + rect(51, 30 + i * 10, 8, 4, MIST) + rect(125, 30 + i * 10, 8, 4, MIST)
    out += rect(57, 33, 70, 58, "#050B1C", f' stroke="{SKY}" stroke-width="1.4"') + rect(70, 45, 44, 34, "#0E2A78", f' stroke="{COBALT}" stroke-width="1.2"')
    out += path("M74 52H92V60H108M74 70H84V64M98 74V66H110", stroke=SKY, width=1.2) + rect(98, 50, 11, 9, "none", f' stroke="{LAMP}" stroke-width="1.8"', motion("opacity", (1, 0.3, 1), 1.8))
    return out + f'<g><rect x="57" y="13" width="70" height="20" fill="url(#scan)"/><rect x="57" y="32" width="70" height="1.4" fill="{MOON}"/>{drift(("0 0", "0 58", "0 0"), 5)}</g>' + glint(128, 32, 11, 4)


def heat():
    """Tomorrow's sun coming up behind the city."""
    out = "<defs>" + fade("c", ((0, "#050A1E", 1), (0.5, "#17409F", 1), (0.86, "#6E9CFF", 1), (1, "#FFD9A0", 1))) + halo("ch", LAMP, 0.95) + "</defs>" + rect(0, 0, 184, 112, "url(#c)") + stars(184, 34, 18, 3)
    out += f'<g>{dot(118, 74, 74, "url(#ch)")}{dot(118, 74, 27, "#FFE4B5")}{drift(("0 7", "0 -3", "0 7"), 14)}</g>'
    out += f'<g>{cloud(38, 70, 18, 5, ("#E3ECFF", "#8FB0FF", "#5B86EC"), 2.5)}{cloud(166, 58, 13, 7, ("#FFE9C9", "#9DB9FF", "#6790F0"), 2.4)}{drift(("0 0", "9 0", "0 0"), 24)}</g>'
    return out + towers(-2, 186, 114, 14, 36, 6, "#1B3F98", 0.12, (8, 15)) + towers(-2, 186, 114, 5, 25, 16, "#060E26", 0.3, (10, 18))


def pulse():
    """A heartbeat drawn in light."""
    out = _night("d", 4, "#0F2F86") + "<defs>" + halo("dh", COBALT, 0.95) + "</defs>" + dot(92, 54, 74, "url(#dh)")
    heart = "M92 92C58 70 48 52 54 38C60 24 80 22 92 40C104 22 124 24 130 38C136 52 126 70 92 92Z"
    out += path(heart, "#0E2C80", SKY, 1.8) + path("M62 42C65 33 74 31 80 34", stroke=MOON, width=2.6, more=' opacity=".8"')
    line = "M-2 60H52L62 60L69 48L78 78L89 26L99 74L106 60H186"
    return out + path(line, stroke=COBALT, width=5, more=' opacity=".45"') + path(line, stroke=MOON, width=2.2, more=' stroke-dasharray="330" pathLength="330"', inside=motion("stroke-dashoffset", (330, 0, 0), 3.6, 0, ' keyTimes="0;.6;1"')) + glint(89, 26, 10, 3.6)


def vault():
    """The door of a bank vault."""
    out = "<defs>" + fade("e", ((0, "#071030", 1), (1, "#0C2364", 1))) + halo("eh", SKY, 0.6) + f'<linearGradient id="steel" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#BFD2FF"/><stop offset=".45" stop-color="#4A78E2"/><stop offset="1" stop-color="#122E7C"/></linearGradient></defs>' + rect(0, 0, 184, 112, "url(#e)")
    out += "".join(rect(4 + i * 30, 5 + j * 26, 27, 23, "#0A1B4E", ' stroke="#1D47A8" stroke-width="1"') for i in range(6) for j in range(4)) + dot(92, 56, 80, "url(#eh)")
    out += dot(92, 56, 47, "url(#steel)") + dot(92, 56, 39, "#0B1F5C") + dot(92, 56, 35, "url(#steel)")
    out += "".join(dot(92 + 43 * math.cos(i * math.tau / 12), 56 + 43 * math.sin(i * math.tau / 12), 1.9, "#071030") for i in range(12))
    spokes = "".join(path(f"M92 56L{92 + 25 * math.cos(i * math.tau / 5):.1f} {56 + 25 * math.sin(i * math.tau / 5):.1f}", stroke="#071030", width=4.6) + dot(92 + 25 * math.cos(i * math.tau / 5), 56 + 25 * math.sin(i * math.tau / 5), 4, "#071030") for i in range(5))
    turn = '<animateTransform attributeName="transform" type="rotate" values="0 92 56;0 92 56;144 92 56;144 92 56;0 92 56" keyTimes="0;.3;.5;.8;1" dur="9s" repeatCount="indefinite"/>'
    return out + f"<g>{spokes}{turn}</g>" + dot(92, 56, 9, MIST) + dot(92, 56, 4, COBALT) + path("M64 32A37 37 0 0 1 90 19.6", stroke=MOON, width=2.2) + glint(60, 26, 11, 5)


def wind():
    """Clean air over the hills, with turning windmills."""
    out = _night("f", 6, "#3A70E6") + "<defs>" + halo("fh", MIST, 0.7) + "</defs>" + dot(44, 34, 40, "url(#fh)") + dot(44, 34, 13, MOON)
    out += f'<g>{cloud(140, 74, 15, 9, ("#BFD2FF", "#5C88EA", "#3765D0"), 2.8)}{drift(("0 0", "-10 0", "0 0"), 22)}</g>'
    out += path("M0 84Q40 62 88 80T184 72V112H0Z", "#1A3F9C") + path("M0 98Q50 78 104 94T184 88V112H0Z", "#07112C")
    for x, y, k, s in ((74, 40, 1.0, 9), (118, 52, 0.75, 7), (152, 42, 0.9, 10)):
        blades = "".join(f'<path d="M0 0Q3 -10 0 -24Q-3 -10 0 0Z" fill="{MOON}" transform="rotate({a}) scale({k})"/>' for a in (0, 120, 240))
        turn = f'<animateTransform attributeName="transform" type="rotate" from="0" to="360" dur="{s}s" repeatCount="indefinite"/>'
        out += path(f"M{x - 1.3} {y}L{x - 2.2} 96H{x + 2.2}L{x + 1.3} {y}Z", MIST) + f'<g transform="translate({x} {y})"><g>{blades}{turn}</g><circle r="2.2" fill="{COBALT}"/></g>'
    return out + "".join(path(d, stroke=MOON, width=1.4, more=' stroke-dasharray="40 120" opacity=".8"', inside=motion("stroke-dashoffset", (160, 0), s)) for d, s in (("M-10 60Q50 44 100 58T200 50", 5), ("M-10 74Q60 60 110 74T200 66", 7), ("M-10 24Q70 12 120 26T200 18", 6)))


def street():
    """A city at night, and the road into it."""
    out = _night("g", 7, "#2A60DC") + "<defs>" + halo("gh", SKY, 0.95) + "</defs>" + dot(92, 66, 62, "url(#gh)") + dot(92, 60, 19, MOON)
    out += towers(-2, 66, 74, 14, 46, 23, "#17388C", 0.2, (9, 15)) + towers(118, 186, 74, 14, 46, 27, "#17388C", 0.2, (9, 15)) + towers(-2, 46, 78, 26, 66, 31, "#060D24", 0.4, (13, 19)) + towers(140, 188, 78, 26, 66, 37, "#060D24", 0.4, (13, 19))
    out += rect(0, 74, 184, 40, "#050A1A") + "".join(path(f"M92 74L{92 + d} 114", stroke=COBALT, width=1.1) for d in (-190, -120, -72, -34, 34, 72, 120, 190))
    for i in range(5):
        out += rect(0, 74, 184, 1.1, COBALT, "", motion("y", (74, 78, 88, 114), 3, -i * 0.6, ' calcMode="spline" keyTimes="0;.4;.7;1" keySplines=".3 0 .8 1;.3 0 .8 1;.3 0 .8 1"'))
    return out + rect(7, 34, 5, 24, SKY, "", motion("opacity", (1, 0.55, 1), 3)) + rect(171, 28, 5, 28, LAMP, "", motion("opacity", (0.7, 1, 0.7), 4)) + person(92, 107, 0.52)


def tiles(draw):
    """The sliding puzzle. One tile moves into the gap and back."""
    out = _night("h", 8, "#123A9A") + "<defs>" + halo("hh", COBALT, 0.9) + "</defs>" + dot(92, 56, 72, "url(#hh)") + rect(44, 8, 96, 96, "#040916", f' stroke="{SKY}" stroke-width="1.6"')
    for n in range(8):
        x, y = 47 + n % 3 * 31, 11 + n // 3 * 31
        face = rect(x, y, 28, 28, "#17409F" if n != 7 else COBALT) + path(f"M{x} {y + 28}V{y}H{x + 28}", stroke="#7DA6FF", width=1.4) + draw(str(n + 1), x + 14, y + 21, 21)
        out += f"<g>{face}{drift(('0 0', '0 0', '31 0', '31 0', '0 0'), 5)}</g>" if n == 7 else face
    return out + glint(140, 9, 11, 5)


def city(w, h, base, weeks, tall):
    """One tower for each week. More contributions make a taller tower with more lights."""
    out = "<defs>" + fade("k", ((0, NIGHT, 1), (0.6, "#0A1C52", 1), (1, "#1C4DC0", 1))) + halo("kh", MIST, 0.7) + halo("kl", LAMP, 0.8) + "</defs>" + rect(0, 0, w, h, "url(#k)") + stars(w, base * 0.8, 110, 12)
    out += dot(486, 66, 74, "url(#kh)") + dot(486, 66, 23, MOON) + f'<g>{cloud(250, base - 6, 22, 14, ("#5F8CF2", "#2A56BE", "#173C96"), 3.2)}{cloud(520, base - 2, 26, 15, ("#5F8CF2", "#2A56BE", "#173C96"), 3)}{drift(("0 0", "20 0", "0 0"), 50)}</g>'
    out += towers(0, w, base, 4, 20, 41, "#112C74", 0.1, (9, 18))
    step, most, pick = (w - 40) / len(weeks), max(max(n for _, n in weeks), 1), random.Random(5)
    peak = max(range(len(weeks)), key=lambda i: weeks[i][1])
    for i, (_, n) in enumerate(weeks):
        x, size = 20 + i * step, n / most * tall
        if n:
            out += rect(x + 0.8, base - size, step - 1.6, size, "#050A1A") + rect(x + step - 2.4, base - size, 1.6, size, "#2F66E4")
            for wy in range(max(int((size - 4) // 7), 0)):
                for wx in range(2):
                    if pick.random() < 0.72:
                        blink = motion("opacity", (1, 0.2, 1), f"{pick.uniform(5, 11):.1f}", -round(pick.uniform(0, 9), 1)) if pick.random() < 0.15 else ""
                        out += rect(x + 3 + wx * 5.4, base - size + 4 + wy * 7, 3, 3.4, LAMP if pick.random() < 0.75 else MIST, "", blink)
        if i == peak:
            out += path(f"M{x + step / 2:.1f} {base - size:.1f}V{base - size - 11:.1f}", stroke=MIST, width=1.4) + dot(x + step / 2, base - size - 12, 11, "url(#kl)", "", motion("opacity", (1, 0.2, 1), 2.4)) + dot(x + step / 2, base - size - 12, 2, LAMP)
    return out + rect(0, base, w, h - base, "#03060E") + rect(0, base, w, 1.2, COBALT)
