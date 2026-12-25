"""Animated cover drawings, one per project. Plain SVG moved by the CSS at the bottom.

Canvas is 400x300; keep the subject inside x 30-370, y 45-255 because cards crop the edges.
Every drawing is complete when it stands still, so it also works with reduced motion.
A project without its own drawing gets the one for its group (GROUPS).
"""
import math, random

BLUE, SUN, INK, PINK, CORAL, PALE, MINT, W = "#1c3cff", "#ffd60a", "#0b0e1a", "#ffb8d2", "#ff5a3c", "#c3d1ff", "#5fdda6", "#fff"


def a(name, inner, **v):
    """Group with an animation. t = seconds per loop, d = delay, others become CSS variables."""
    style = ";".join(f"--{k}:{x}{'s' if k in 'td' else ''}" for k, x in v.items())
    return f'<g class="a {name}"' + (f' style="{style}"' if style else "") + f">{inner}</g>"


def at(x, y, inner, more=""):
    return f'<g transform="translate({x} {y}){more}">{inner}</g>'


def rect(x, y, w, h, fill, r=0, more=""):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" {more}/>'


def circ(x, y, r, fill, more=""):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}" {more}/>'


def path(d, fill="none", stroke="", w=0, more=""):
    s = f' stroke="{stroke}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"' if stroke else ""
    return f'<path d="{d}" fill="{fill}"{s} {more}/>'


def text(x, y, s, size, fill, more=""):
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" text-anchor="middle" font-weight="800" {more}>{s}</text>'


def draw(route, stroke, w, **v):
    style = ";".join(f"--{k}:{x}s" for k, x in v.items())
    return path(route, "none", stroke, w, f'pathLength="1" class="a draw" style="{style}"')


def person(x, y, c, s=1):
    return at(x, y, circ(0, -34, 13, c) + path("M-20 22V2a20 20 0 0 1 40 0V22Z", c), f" scale({s})")


def jet():
    blades = "".join(f'<path transform="rotate({i * 22.5})" d="M-3 -20C-20 -48 -14 -74 4 -84C18 -70 14 -44 5 -20Z" fill="{W if i % 2 else PALE}"/>' for i in range(16))
    fan = circ(0, 0, 86, "none") + blades + circ(0, 0, 25, SUN) + path("M0 0C10 -4 12 10 2 13C-12 14 -16 -4 -6 -13", "none", INK, 4)
    life = "".join(a("fade", rect(306, 66 + i * 34, 46, 25, [CORAL, CORAL, SUN, MINT, MINT][4 - i], 7), t=8, d=round(i * 1.1 - 8, 1)) for i in range(5))
    return PALE, circ(158, 150, 110, BLUE) + circ(158, 150, 93, INK) + at(158, 150, a("spin", fan, t=5)) + rect(296, 56, 66, 188, W, 16) + life


def radar():
    def tile(sar):
        random.seed(4)
        road, ground = ("#e9edf7", "#23283a") if sar else ("#f7f1df", "#8ccf8f")
        s = rect(0, 0, 210, 210, ground) + path("M-10 62C60 40 90 96 220 70M70 -10L104 220M-10 158L220 140", "none", road, 15)
        for x, y, w, h in [(12, 8, 38, 26), (108, 10, 44, 34), (164, 14, 32, 30), (14, 92, 48, 38), (112, 92, 36, 32), (160, 90, 34, 36), (20, 172, 52, 26), (116, 162, 34, 34), (164, 158, 34, 40)]:
            s += rect(x, y, w, h, "#aab3cf" if sar else random.choice([CORAL, "#f3a683", SUN]), 3)
        if sar:
            s += "".join(rect(random.randrange(207), random.randrange(207), 4, 3, random.choice([W, INK]), 0, 'opacity=".55"') for _ in range(110))
        return s
    clip = '<clipPath id="rl"><rect width="105" height="210"/></clipPath><clipPath id="rr"><rect x="105" width="105" height="210"/></clipPath>'
    half = f'<g clip-path="url(#rr)">{tile(1)}</g>' + rect(105, 0, 105, 210, "none", 0, f'stroke="{SUN}" stroke-width="5"')
    return BLUE, clip + at(95, 45, f'<g clip-path="url(#rl)">{tile(0)}</g>' + a("dock", half, t=7, x="46px", y="-26px", r="9deg"))


def brain():
    folds = "M-12 -62C-40 -70 -58 -44 -50 -26M-60 -8C-40 -14 -30 4 -44 18M-14 -30C-34 -34 -34 -12 -16 -8M-54 38C-36 26 -24 42 -34 58M-14 24C-28 20 -30 40 -14 46"
    half = path(folds, "none", "#6f7896", 6)
    head = f'<ellipse rx="86" ry="104" fill="{W}"/><ellipse rx="74" ry="92" fill="{INK}"/><ellipse rx="68" ry="86" fill="#aeb6cf"/>' + half + f'<g transform="scale(-1 1)">{half}</g>' + path("M0 -84V84", "none", "#6f7896", 5)
    bleed = a("pulse", path("M34 -34C54 -36 60 -8 52 14C44 30 28 20 30 2C32 -12 20 -30 34 -34Z", CORAL), t=2.4)
    scan = a("sweep", rect(-104, -4, 208, 8, SUN, 4), t=5, y="102px")
    return "#10142a", at(200, 150, head + bleed + a("blink", rect(12, -50, 64, 88, "none", 10, f'stroke="{SUN}" stroke-width="5"'), t=2.4) + scan, " scale(.98)")


def gta():
    def palm(x, y, s, d):
        leaf = "".join(path(f"M0 0Q{px} {py} {ex} {ey}Q{px * .8} {py + 16} 0 0Z", INK) for px, py, ex, ey in [(-34, -32, -66, 4), (-20, -46, -42, -40), (34, -32, 66, 4), (20, -46, 42, -40), (4, -40, 10, -60)])
        return at(x, y, a("sway", path("M-6 0C-2 -50 -2 -90 4 -132L12 -132C8 -90 8 -50 8 0Z", INK) + at(8, -132, leaf), t=5, d=d, r="3deg"), f" scale({s})")
    sky = '<linearGradient id="gs" x2="0" y2="1"><stop stop-color="#ff5fa2"/><stop offset="1" stop-color="#ffb35c"/></linearGradient>' + rect(-60, -60, 520, 420, "url(#gs)")
    line = "M-20 172L40 150L80 158L122 126L166 134L206 108L232 112L252 182L290 170L318 176L338 226L420 214"
    play = lambda x, y, d: at(x, y, a("pop", circ(0, 0, 17, W) + path("M-5 -8L9 0L-5 8Z", BLUE), t=8, d=d))
    late = lambda x, y, d: at(x, y, a("pop", circ(0, 0, 17, INK, f'stroke="{W}" stroke-width="4"') + path("M0 -9V0L7 5", "none", SUN, 4), t=8, d=d))
    return "#ff8a80", sky + circ(200, 138, 78, SUN) + palm(58, 300, 1.2, 0) + palm(352, 310, .95, -2) + draw(line, W, 8, t=8) + play(122, 98, 1) + play(206, 80, 1.7) + late(262, 146, 2.3) + late(346, 190, 3)


def flower():
    s, n = "", 17
    petals = [(4.6 * math.cos(k * math.pi / 3), 4.6 * math.sin(k * math.pi / 3)) for k in range(6)]
    for y in range(n):
        for x in range(n):
            dx, dy = x - 8, y - 8
            r = math.hypot(dx, dy)
            if r > 2.6 and all(math.hypot(dx - px, dy - py) > 2.75 for px, py in petals):
                continue
            hurt = dx > 1 and dy < 2
            fill = SUN if r < 2.6 else ("#ff7fb6" if (x + y) % 2 else PINK)
            s += a("heal" if hurt else "grow", rect(x * 13, y * 13, 11.5, 11.5, fill, 3), t=9, d=round(r * .13, 2))
    return "#141830", at(90, 40, s)


def voice():
    random.seed(8)
    hs = [18, 34, 58, 30, 66, 44, 22, 52, 36, 16]
    def bars(c, cls, base):
        return "".join(a(cls, rect(i * 17, -h / 2, 10, h, c, 5), t=round(random.uniform(.7, 1.2), 2), d=round(-random.random(), 2)) for i, h in enumerate(hs))
    one = rect(0, 0, 226, 92, W, 26) + path("M30 88L22 112L62 88Z", W) + at(32, 46, bars(BLUE, "eq", 0))
    two = rect(0, 0, 226, 92, INK, 26) + path("M196 88L206 112L164 88Z", INK) + at(32, 46, bars(CORAL, "eq glitch", 0))
    q = a("pulse", circ(0, 0, 25, CORAL) + text(0, 11, "?", 32, W), t=1.8)
    return SUN, at(38, 44, one) + at(136, 150, two) + at(352, 146, q)


def running():
    def shoe(c, plaster=""):
        return path("M-40 -30C-30 -24 -20 -24 -14 -34L8 -14C18 -6 40 -8 42 8V14H-42V-18Z", c) + rect(-44, 12, 88, 9, W, 4) + path("M-6 -22L2 -29M4 -13L12 -20", "none", W, 4) + plaster
    plaster = '<g transform="translate(-22 -6) rotate(-28)">' + rect(-15, -6, 30, 12, "#ffd9b0", 6) + circ(-3, 0, 1.6, INK) + circ(3, 0, 1.6, INK) + "</g>"
    lanes = "".join(rect(-60, y, 520, 5, W) for y in (54, 150, 246))
    end = "".join(rect(330 + 12 * (i % 2), 59 + i * 13, 12, 13, INK) + rect(342 - 12 * (i % 2), 59 + i * 13, 12, 13, W) for i in range(14))
    first = a("race", a("hop", shoe(BLUE, plaster), t=.5), t=7, x="-240px")
    second = a("race late", a("hop", shoe(INK), t=.62), t=7, x="-150px")
    return CORAL, lanes + end + at(306, 104, first) + at(210, 200, second)


def ted():
    rise = "".join(at(x, y, a("rise", path("M0 7C-16 -6 -9 -18 0 -9C9 -18 16 -6 0 7Z", c) if h else circ(0, 0, 13, c) + path("M-4 -6L7 0L-4 6Z", W), t=4, d=d)) for x, y, c, h, d in [(92, 128, PINK, 1, 0), (130, 84, CORAL, 0, -1.4), (276, 80, PINK, 1, -2.2), (314, 132, CORAL, 0, -.7), (330, 78, PINK, 1, -3.1), (74, 74, CORAL, 0, -2.7)])
    beam = a("sway", path("M200 -40L110 240H290Z", W, more='opacity=".22"'), t=6, r="4deg", o="50% 0")
    crowd = "".join(circ(x, 292, 20, "#150f42") for x in range(-10, 430, 46))
    talk = person(200, 212, W, 1.35) + at(228, 200, a("sway", path("M0 0L24 -22", "none", W, 11), t=1.6, r="16deg", o="0 100%"))
    return "#2a1f6e", beam + f'<ellipse cx="200" cy="240" rx="104" ry="20" fill="{CORAL}"/>' + talk + crowd + rise


def leaving():
    door = rect(284, 62, 78, 170, INK, 6) + rect(292, 70, 62, 162, SUN) + at(292, 70, a("door", path("M0 0L30 14V176L0 162Z", W) + circ(23, 92, 4, INK), t=6))
    crew = "".join(person(x, 210, BLUE, 1.25) for x in (62, 122))
    gone = at(200, 210, a("leave", person(0, 0, CORAL, 1.25) + rect(20, 2, 32, 26, INK, 5) + path("M29 2V-5H43V2", "none", INK, 4), t=6, x="122px"))
    return PINK, rect(-60, 232, 520, 130, W) + door + crew + gone


def ship():
    hull = lambda c: path("M-62 -20H34C56 -16 66 -6 70 0C66 6 56 16 34 20H-62Z", c) + rect(-52, -13, 26, 26, W, 4) + "".join(rect(-18 + i * 17, -12, 13, 24, k, 2) for i, k in enumerate([SUN, BLUE, SUN]))
    wake = path("M-70 -14L-150 -40M-70 0H-164M-70 14L-150 40", "none", W, 5, 'opacity=".6"')
    box = "".join(f'<path transform="scale({x} {y})" d="M-86 -22V-44H-62" fill="none" stroke="{SUN}" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"/>' for x in (1, -1) for y in (1, -1))
    waves = "".join(at(x, y, a("bob", path("M-16 0Q-8 -8 0 0T16 0", "none", "#7fa0ff", 5), t=3, d=-i * .7, y="7px")) for i, (x, y) in enumerate([(60, 70), (330, 66), (300, 236), (90, 250), (200, 54), (372, 160), (30, 160)]))
    return "#2348e0", waves + at(206, 152, a("sail", wake + hull(CORAL) + a("lock", box, t=4), t=7), " rotate(-14)")


def fraud():
    card = rect(-112, -70, 224, 140, BLUE, 18) + rect(-112, -46, 224, 24, INK) + rect(-92, -6, 38, 28, SUN, 6) + text(66, 50, "4 0 7", 21, W) + "".join(rect(-92 + i * 34, 40, 26, 8, PALE, 4) for i in range(3))
    ghost = rect(-112, -70, 224, 140, "none", 18, f'stroke="{INK}" stroke-width="5" stroke-dasharray="12 11"')
    warn = path("M0 -36L40 32H-40Z", CORAL, CORAL, 12) + rect(-4.5, -16, 9, 26, W, 4) + circ(0, 21, 5.5, W)
    return "#ffb29f", at(190, 158, a("slip", ghost, t=4, x="26px", y="-26px")) + at(190, 158, a("bob", card, t=4, y="6px")) + at(306, 92, a("ring", warn, t=2))


def bitcoin():
    nodes = [(80, 80, 1), (68, 196, 0), (160, 246, 1), (318, 226, 0), (342, 120, 1), (268, 58, 0), (138, 52, 0)]
    s = ""
    for i, (x, y, bad) in enumerate(nodes):
        s += path(f"M200 150L{x} {y}", "none", "#4a5688", 5)
        if bad:
            s += draw(f"M200 150L{x} {y}", CORAL, 6, t=6, d=i * .25)
    for i, (x, y, bad) in enumerate(nodes):
        s += circ(x, y, 19, PALE) + (at(x, y, a("pop", circ(0, 0, 21, CORAL) + path("M-7 -7L7 7M7 -7L-7 7", "none", W, 5), t=6, d=.9 + i * .25)) if bad else "")
    coin = circ(0, 0, 47, SUN) + circ(0, 0, 37, "none", 'stroke="#d99b00" stroke-width="5"') + path("M-9 -19V19M-15 -19H4C19 -19 19 0 4 0H-9M4 0C22 0 22 19 4 19H-15M-3 -27V-19M7 -27V-19M-3 19V27M7 19V27", "none", INK, 6)
    return "#1a2147", s + at(200, 150, a("flip", coin, t=5))


def spam():
    def msg(y, c, w, right=0):
        return rect(158 if not right else 242 - w + 8, y, w, 24, c, 11)
    phone = rect(138, 24, 124, 252, INK, 24) + rect(146, 34, 108, 232, W, 16) + msg(60, PALE, 70) + msg(94, BLUE, 62, 1) + msg(208, PALE, 58)
    bad = rect(-62, -22, 124, 44, CORAL, 20) + text(0, 9, "FREE!!!", 24, W)
    bin_ = path("M-26 -18H26L20 32H-20Z", INK) + path("M-9 -6L-7 20M9 -6L7 20", "none", MINT, 4) + a("lid", rect(-32, -30, 64, 9, INK, 4) + rect(-9, -37, 18, 9, INK, 4), t=5)
    return MINT, phone + at(326, 214, bin_) + at(200, 158, a("toss", bad, t=5))


def ask():
    q = rect(0, 0, 176, 58, W, 24) + path("M24 54L18 78L54 56Z", W) + "".join(rect(24 + x, 24, w, 10, BLUE, 5) for x, w in ((0, 40), (48, 26), (82, 46)))
    docs = "".join(at(40 + i * 66, 172, rect(0, 0, 54, 70, W if i != 1 else SUN, 8) + "".join(rect(9, 14 + k * 14, 36 - k % 2 * 10, 6, "#8b98c9" if i != 1 else INK, 3) for k in range(3))) for i in range(3))
    lens = a("seek", circ(0, 0, 32, "#ffffff33", f'stroke="{INK}" stroke-width="9"') + path("M24 24L46 46", "none", INK, 13), t=6)
    reply = rect(0, 0, 134, 88, INK, 24) + path("M108 84L118 110L78 86Z", INK) + "".join(at(22, 20 + k * 18, a("type", rect(0, 0, w, 9, c, 4), t=6, d=1.8 + k * .3)) for k, (w, c) in enumerate([(88, SUN), (70, W), (80, W)]))
    return "#6f8bff", at(34, 48, q) + docs + at(238, 116, a("pop", reply, t=6, d=1.4)) + at(133, 204, lens)


def cat():
    random.seed(2)
    eye = lambda x: at(x, -4, a("wink", f'<ellipse rx="17" ry="20" fill="{MINT if x < 0 else "#5cb8ff"}"/><ellipse rx="5.5" ry="16" fill="{INK}"/>', t=5))
    ear = path("M-78 -26L-74 -98L-22 -66Z", W) + path("M-66 -44L-64 -80L-38 -62Z", PINK)
    face = ear + f'<g transform="scale(-1 1)">{ear}</g><ellipse rx="86" ry="76" fill="{W}"/>' + eye(-36) + eye(36) + path("M-9 26H9L0 36Z", CORAL) + path("M0 36C0 50 -18 50 -20 42M0 36C0 50 18 50 20 42", "none", INK, 5) + path("M-54 30L-104 22M-54 40L-102 46M54 30L104 22M54 40L102 46", "none", INK, 4)
    noise = "".join(a("noise", rect(80 + x * 24, 36 + y * 24, 24.5, 24.5, random.choice([BLUE, PINK, SUN, CORAL, PALE, INK, W, "#8a5cff"])), t=8, d=round(random.random() * 2.4 - 1, 2)) for y in range(10) for x in range(10))
    return "#ff9d6b", at(200, 164, face) + f'<g class="veil">{noise}</g>'


def lift():
    plate = lambda x, h, c, w=15: rect(x, -h / 2, w, h, c, 6)
    side = plate(92, 106, CORAL) + plate(110, 86, SUN) + plate(128, 58, W)
    bar = rect(-160, -4, 320, 8, PALE, 4) + side + f'<g transform="scale(-1 1)">{side}</g>' + circ(-46, 0, 11, "#ffcf9f") + circ(46, 0, 11, "#ffcf9f")
    arms = path("M-30 12L-46 -72M30 12L46 -72", "none", "#ffcf9f", 17)
    body = circ(0, -26, 23, "#ffcf9f") + path("M-34 6H34L24 66H-24Z", W) + path("M-15 66L-28 112M15 66L28 112", "none", INK, 21)
    return BLUE, rect(-60, 262, 520, 90, INK) + at(200, 148, a("press", arms, t=3.4, o="50% 100%", s=".35")) + at(200, 148, body) + at(200, 76, a("heave", bar, t=3.4, y="55px"))


def loan():
    doc = rect(-72, -100, 144, 200, W, 12) + rect(-50, -78, 60, 13, INK, 6) + "".join(rect(-50, -48 + i * 21, w, 8, PALE, 4) for i, w in enumerate((100, 84, 96, 62)))
    mark = circ(0, 0, 37, "none", f'stroke="#0a9d63" stroke-width="8"') + path("M-16 0L-4 13L18 -12", "none", "#0a9d63", 10)
    stamp = rect(-38, 10, 76, 20, INK, 6) + path("M-12 10C-8 -12 -22 -20 -22 -36A22 22 0 0 1 22 -36C22 -20 8 -12 12 10Z", CORAL)
    return SUN, at(180, 150, doc) + at(206, 200, a("inked", mark, t=4)) + at(312, 118, a("stamp", stamp, t=4))


def click():
    page = rect(50, 48, 300, 204, W, 16) + path("M50 82V64A16 16 0 0 1 66 48H334A16 16 0 0 1 350 64V82Z", INK) + circ(72, 65, 6, CORAL) + circ(92, 65, 6, SUN) + circ(112, 65, 6, MINT) + "".join(rect(72, 102 + i * 22, w, 10, PALE, 5) for i, w in enumerate((92, 74, 88, 60, 82, 68)))
    ad = a("tap", rect(-76, -62, 152, 124, SUN, 14) + text(0, 4, "%", 58, INK) + rect(-44, 20, 88, 27, BLUE, 13), t=4)
    burst = a("burst", "".join(f'<path transform="rotate({i * 45})" d="M0 -20V-34" stroke="{CORAL}" stroke-width="7" stroke-linecap="round"/>' for i in range(8)), t=4)
    cur = a("point", path("M0 0L0 42L11 33L19 51L29 46L21 29L35 28Z", INK, W, 5), t=4, x="60px", y="54px")
    return "#ff9cc0", page + at(256, 164, ad) + at(262, 200, burst + cur)


def debt():
    coins = "".join(at(200, 252 - i * 17, a("drop", f'<rect x="-66" y="-9" width="132" height="17" rx="8" fill="{SUN}" stroke="#d99b00" stroke-width="4"/>', t=7, d=round(-i * .45, 2), x=f"{'-' if i % 2 else ''}170px")) for i in range(5))
    house = path("M-70 -46L0 -104L70 -46Z", CORAL, CORAL, 10) + rect(-54, -48, 108, 80, W) + rect(-14, -10, 28, 42, INK, 3) + rect(-42, -32, 22, 22, PALE, 3) + rect(20, -32, 22, 22, PALE, 3)
    return "#3d57ff", coins + at(200, 142, a("wobble", house, t=3.5, o="50% 100%"))


def houses():
    s = ""
    for i, (x, h, c) in enumerate([(74, 50, PALE), (158, 80, SUN), (248, 112, PINK)]):
        w = 58 + i * 12
        win = "".join(rect(10 + k % 2 * (w - 36), 12 + k // 2 * 30, 16, 17, INK if (k + i) % 3 else W, 2) for k in range(2 * (1 + i)))
        s += at(x - 18, 252 - h, a("build", path(f"M-9 2L{w / 2} -32L{w + 9} 2Z", CORAL, CORAL, 6) + rect(0, 0, w, h, c) + win, t=7, d=i * .4, o="50% 100%"))
    return "#7fd6c2", rect(-60, 252, 520, 80, INK) + s + draw("M36 164L120 128L200 92L330 46", BLUE, 9, t=7, d=.8) + at(330, 46, a("pop", path("M-24 -7L6 -9L-1 21", "none", BLUE, 9), t=7, d=2.6))


def titanic():
    boat = path("M-128 0H132L106 48H-104Z", INK) + rect(-92, -20, 178, 21, W) + rect(-72, -37, 136, 18, W) + "".join(rect(-58 + i * 32, -76, 17, 40, SUN) + rect(-58 + i * 32, -76, 17, 10, INK) for i in range(4)) + "".join(circ(-82 + i * 24, 15, 4.5, SUN) for i in range(8)) + rect(-122, 27, 236, 6, CORAL)
    smoke = "".join(at(178 + i * 32, 82, a("puff", circ(0, 0, 11, "#8c9bd6"), t=4, d=-i * 1.1)) for i in range(3))
    wave = lambda y, c, t, d: a("wave", path(f"M-120 {y}" + "q20 -16 40 0t40 0" * 9 + "V360H-120Z", c), t=t, d=d)
    berg = path("M330 214L350 120L372 146L392 100L440 214Z", W) + path("M350 120L358 170L372 146Z", PALE)
    stars = "".join(at(x, y, a("blink", circ(0, 0, 3, W), t=2.6, d=-i * .6)) for i, (x, y) in enumerate([(60, 60), (110, 92), (290, 58), (330, 88), (40, 120)]))
    return "#19236b", stars + smoke + berg + at(186, 178, a("sway", boat, t=5, r="3deg")) + wave(214, "#3d62ff", 4, 0) + wave(234, BLUE, 6, -2)


def author():
    random.seed(5)
    left = draw("M58 104q8 -22 16 0t16 0t16 -4t16 4t16 -2t14 0", INK, 6, t=6) + draw("M58 146q10 -20 20 0t16 -4t18 4t18 0t18 -4", INK, 6, t=6, d=.7) + draw("M58 188q8 -20 16 0t20 0t14 -4t16 4", INK, 6, t=6, d=1.4)
    right = "".join(at(228 + c * 19, 90 + r * 28, a("key", rect(0, 0, 13, 17, SUN if (r * 7 + c) % 5 == 0 else MINT, 2), t=6, d=round((r * 6 + c) * .1, 2))) for r in range(5) for c in range(6 if r < 4 else 3))
    pen = path("M0 0L10 -26L70 -86L88 -68L28 -8Z", CORAL) + path("M0 0L10 -26L28 -8Z", "#ffd9b0") + circ(3, -3, 4, INK)
    return PALE, rect(40, 46, 150, 208, W, 14) + rect(210, 46, 150, 208, INK, 14) + left + right + at(124, 200, a("write", pen, t=1.1))


def student():
    books = rect(48, 214, 176, 34, BLUE, 6) + rect(64, 180, 150, 34, CORAL, 6) + rect(54, 146, 160, 34, W, 6) + rect(70, 156, 60, 9, INK, 4) + rect(86, 190, 50, 9, W, 4) + rect(70, 224, 70, 9, SUN, 4)
    clock = circ(134, 92, 46, INK) + circ(134, 92, 36, W) + at(134, 92, a("hand", path("M0 0V-25", "none", INK, 6), t=3) + a("hand", path("M0 0V-16", "none", CORAL, 7), t=18) + circ(0, 0, 5, INK))
    paper = rect(-52, -72, 104, 144, W, 8) + "".join(rect(-34, 22 + i * 15, 68 - i * 18, 7, PALE, 3) for i in range(3))
    return SUN, rect(-60, 248, 520, 100, INK) + books + clock + at(302, 150, paper) + at(302, 124, draw("M-34 4C-38 -34 36 -40 38 -2C40 32 -28 34 -36 2", CORAL, 6, t=5, d=1) + a("pop", text(0, 15, "A+", 42, CORAL), t=5, d=.4))


def cells():
    calm = "".join(at(x, y, a("bob", circ(0, 0, r, "#ffd9e6") + circ(3, 2, r * .4, "#ff7fb6"), t=4, d=-i * .8, y="8px")) for i, (x, y, r) in enumerate([(70, 84, 30), (92, 200, 34), (180, 62, 24), (340, 78, 30), (350, 214, 27), (176, 236, 24), (36, 146, 20), (268, 240, 20)]))
    bad = a("mutate", path("M0 -40L16 -26L40 -30L34 -6L46 14L22 22L14 44L-8 30L-34 36L-32 12L-48 -4L-26 -16L-26 -38Z", CORAL, CORAL, 9) + circ(-2, 0, 19, INK), t=5)
    lens = a("focus", circ(0, 0, 66, "#ffffff40", f'stroke="{INK}" stroke-width="11"') + path("M48 48L88 88", "none", INK, 19), t=7)
    return "#ff8fb8", calm + at(236, 148, bad + lens)


def g_vision():
    pic = rect(60, 52, 280, 196, W, 14) + rect(72, 64, 256, 172, PALE, 6) + circ(272, 104, 22, SUN) + path("M72 236L146 138L196 200L232 160L328 236Z", BLUE)
    return CORAL, pic + at(146, 176, a("pulse", rect(-52, -56, 104, 96, "none", 10, f'stroke="{SUN}" stroke-width="7"'), t=2.4)) + at(200, 150, a("sweep", rect(-140, -3, 280, 6, W, 3), t=5, y="84px"))


def g_language():
    line = lambda y, w, c, d: at(28, y, a("type", rect(0, 0, w, 11, c, 5), t=5, d=d))
    return PALE, at(46, 52, rect(0, 0, 200, 92, W, 26) + path("M30 88L22 114L64 88Z", W) + line(28, 140, INK, 0) + line(52, 96, BLUE, .4)) + at(154, 158, rect(0, 0, 200, 88, BLUE, 26) + path("M168 84L180 108L138 84Z", BLUE) + line(26, 130, W, 1) + line(50, 90, SUN, 1.4))


def g_tabular():
    bars = "".join(at(74 + i * 54, 246 - h, a("build", rect(0, 0, 38, h, c, 6), t=6, d=i * .25, o="50% 100%")) for i, (h, c) in enumerate([(62, W), (98, W), (80, W), (136, SUN), (168, W)]))
    return BLUE, bars + rect(56, 246, 288, 7, PALE, 3)


def g_experiment():
    bub = "".join(at(x, y, a("rise", circ(0, 0, r, W), t=3, d=d)) for x, y, r, d in [(188, 160, 8, 0), (212, 176, 6, -1), (198, 130, 6, -2), (206, 90, 9, -1.6)])
    return SUN, path("M172 52H228M182 54V122L124 226C116 242 124 252 140 252H260C276 252 284 242 276 226L218 122V54", W, INK, 9) + path("M150 190H250L271 228C276 240 270 246 260 246H140C130 246 124 240 129 228Z", CORAL) + bub


SCENES = {
 "nasa-jet-engine-c-mapss-remaining-useful-life-rul": jet, "sn9-optical-sar-registration-eda-baselines": radar, "brain-hemorrhage-detection-seg-u-net": brain,
 "gta-vi-hype-vs-stock-causal-inference": gta, "growing-neural-cellular-automata-self-healing": flower, "deepfake-voice-detection-leakage-aware": voice,
 "teaching-a-robot-to-run-then-injuring-it": running, "ted-talks-why-do-some-go-viral": ted, "why-do-employees-leave-eda-lightgbm-s6e12": leaving,
 "satellite-ship-detection": ship, "predicting-credit-card-fraud-ps-s6e11": fraud, "bitcoin-anti-money-laundering-eda-graph-drift": bitcoin,
 "sms-spam-detection-end-to-end-ml-pipeline": spam, "rag-based-q-a-for-apple-devices": ask, "image-generation-with-keras-stable-diffusion": cat,
 "multioutput-prediction-for-powerlifting-lifts": lift, "s4e10-loan-approval-prediction-lightautoml": loan, "ad-click-prediction": click,
 "home-equity-loan-prediction": debt, "house-price-prediction": houses, "titanic-survival-prediction": titanic, "human-vs-ai-text-classifier-nlp": author,
 "student-performance": student, "breast-cancer-diagnosis-pipeline-rbf-svm-xai": cells}
GROUPS = {"vision": g_vision, "language": g_language, "tabular": g_tabular, "experiment": g_experiment}


def scene(slug, group):
    """(background colour, svg)"""
    bg, inner = SCENES.get(slug, GROUPS[group])()
    return bg, f'<svg class="scene" viewBox="0 0 400 300" preserveAspectRatio="xMidYMid slice" aria-hidden="true">{inner}</svg>'


# name: (keyframes, timing). Resting state = the finished drawing. Times leave a long hold on it.
MOVES = {
 "spin": ("to{rotate:360deg}", "linear"), "hand": ("to{rotate:360deg}", "linear"),
 "fade": ("0%,45%{opacity:1}55%,92%{opacity:.13}100%{opacity:1}", "ease"),
 "dock": ("0%,12%{translate:var(--x) var(--y);rotate:var(--r)}42%,88%{translate:0 0;rotate:0deg}100%{translate:var(--x) var(--y);rotate:var(--r)}", "cubic-bezier(.5,0,.2,1)"),
 "pulse": ("50%{scale:1.12}", "ease-in-out"), "blink": ("50%{opacity:.25}", "ease-in-out"),
 "sweep": ("0%,100%{translate:0 calc(var(--y)*-1)}50%{translate:0 var(--y)}", "ease-in-out"),
 "sway": ("0%,100%{rotate:calc(var(--r)*-1)}50%{rotate:var(--r)}", "ease-in-out"),
 "draw": ("0%{stroke-dashoffset:1;opacity:1}45%,92%{stroke-dashoffset:0;opacity:1}100%{stroke-dashoffset:0;opacity:0}", "ease-in-out"),
 "pop": ("0%{scale:0}7%{scale:1.2}11%,80%{scale:1}86%,100%{scale:0}", "ease-out"),
 "grow": ("0%{scale:0}8%,92%{scale:1}97%,100%{scale:0}", "ease-out"),
 "heal": ("0%{scale:0}8%,42%{scale:1}46%,58%{scale:0}70%,92%{scale:1}97%,100%{scale:0}", "ease-out"),
 "eq": ("50%{scale:1 .35}", "ease-in-out"),
 "race": ("0%{translate:var(--x) 0}55%,92%{translate:0 0;opacity:1}96%{translate:0 0;opacity:0}97%{translate:var(--x) 0;opacity:0}100%{translate:var(--x) 0;opacity:1}", "linear"),
 "hop": ("0%,100%{translate:0 0;rotate:4deg}50%{translate:0 -11px;rotate:-9deg}", "ease-in-out"),
 "rise": ("0%{translate:0 40px;opacity:0}25%,70%{opacity:1}100%{translate:0 -36px;opacity:0}", "linear"),
 "door": ("0%,20%{scale:.1 1}40%,85%{scale:1}100%{scale:.1 1}", "ease-in-out"),
 "leave": ("0%,25%{translate:0 0;opacity:1}62%{translate:var(--x) 0;opacity:1}70%,90%{translate:var(--x) 0;opacity:0}91%{translate:0 0;opacity:0}100%{translate:0 0;opacity:1}", "ease-in-out"),
 "bob": ("50%{translate:0 var(--y)}", "ease-in-out"),
 "sail": ("0%,100%{translate:-26px 0}50%{translate:30px 0}", "ease-in-out"),
 "lock": ("0%{scale:1.45;opacity:0}22%,85%{scale:1;opacity:1}100%{scale:1.45;opacity:0}", "cubic-bezier(.2,.9,.2,1)"),
 "slip": ("0%,100%{translate:0 0}50%{translate:var(--x) var(--y)}", "ease-in-out"),
 "ring": ("0%,50%,100%{rotate:0deg}10%,30%{rotate:-11deg}20%,40%{rotate:11deg}", "ease-in-out"),
 "flip": ("0%,60%,100%{scale:1 1}70%{scale:.05 1}80%{scale:1 1}90%{scale:.05 1}", "ease-in-out"),
 "toss": ("0%{scale:0;translate:0 0}8%,45%{scale:1;translate:0 0;rotate:0deg;opacity:1}60%{scale:.7;translate:88px -60px;rotate:40deg;opacity:1}74%{scale:.22;translate:126px 34px;rotate:120deg;opacity:1}76%,99%{scale:.2;translate:126px 50px;opacity:0}100%{scale:0;translate:0 0;opacity:0}", "ease-in"),
 "lid": ("0%,52%{translate:0 0;rotate:0deg}60%,72%{translate:14px -16px;rotate:28deg}80%,100%{translate:0 0;rotate:0deg}", "ease-in-out"),
 "seek": ("0%,8%{translate:-66px 0}22%{translate:66px 0}36%,90%{translate:0 0}100%{translate:-66px 0}", "ease-in-out"),
 "type": ("0%{scale:0 1}10%,85%{scale:1}92%,100%{scale:0 1}", "steps(9)"),
 "wink": ("0%,44%,52%,100%{scale:1}48%{scale:1 .08}", "ease"),
 "noise": ("0%,8%{opacity:1}34%,82%{opacity:0}96%,100%{opacity:1}", "steps(5)"),
 "press": ("0%,18%,86%,100%{scale:1 var(--s)}44%,64%{scale:1}", "cubic-bezier(.5,0,.2,1)"),
 "heave": ("0%,18%,86%,100%{translate:0 var(--y)}44%,64%{translate:0 0}", "cubic-bezier(.5,0,.2,1)"),
 "stamp": ("0%,15%{translate:0 0}32%,38%{translate:-106px 54px}55%,100%{translate:0 0}", "cubic-bezier(.6,0,.3,1)"),
 "inked": ("0%,34%{opacity:0;scale:1.2}38%,92%{opacity:1;scale:1}100%{opacity:0}", "ease-out"),
 "tap": ("0%,40%,50%,100%{scale:1}45%{scale:.93}", "ease"),
 "burst": ("0%,43%{scale:.4;opacity:0}48%{opacity:1}62%{scale:1.5;opacity:0}100%{opacity:0}", "ease-out"),
 "point": ("0%,100%{translate:var(--x) var(--y)}36%,40%{translate:0 0;scale:1}45%{translate:0 0;scale:.84}50%,72%{translate:0 0;scale:1}", "ease-in-out"),
 "drop": ("0%{translate:0 -260px;opacity:1}10%,82%{translate:0 0;opacity:1}92%{translate:var(--x) 0;opacity:0}93%,99%{translate:0 -260px;opacity:0}100%{translate:0 -260px;opacity:1}", "ease-in"),
 "wobble": ("0%,100%{rotate:-5deg}50%{rotate:5deg}", "ease-in-out"),
 "build": ("0%{scale:1 0}14%{scale:1 1.06}18%,90%{scale:1}100%{scale:1 0}", "ease-out"),
 "puff": ("0%{translate:0 0;scale:.3;opacity:0}25%{opacity:.8}100%{translate:-46px -38px;scale:1.7;opacity:0}", "linear"),
 "wave": ("to{translate:80px 0}", "linear"), "key": ("0%{opacity:0}1%,90%{opacity:1}91%,100%{opacity:0}", "linear"),
 "write": ("0%,100%{translate:0 0}30%{translate:7px -9px}60%{translate:13px 3px}", "ease-in-out"),
 "mutate": ("0%,100%{scale:.86;rotate:0deg}50%{scale:1.06;rotate:40deg}", "ease-in-out"),
 "focus": ("0%,100%{translate:-120px -34px}35%,75%{translate:0 0}", "ease-in-out"),
}
CSS = """
/* animated covers, generated from scripts/scenes.py */
.scene{display:block;width:100%;height:100%;font-family:inherit}
.a{transform-box:fill-box;transform-origin:var(--o,50% 50%);animation:var(--t,6s) var(--d,0s) infinite backwards}
.spin,.hand{transform-box:view-box;transform-origin:0 0}
.sweep,.heave{transform-origin:50% 50%}.door{transform-origin:0 50%}.type{transform-origin:0 50%}
.draw{stroke-dasharray:1}
.wait .a,.off .a{animation-play-state:paused}
@media(prefers-reduced-motion:reduce){.veil,.burst{display:none}}
""" + "".join(f".{k}{{animation-name:{k};animation-timing-function:{t}}}@keyframes {k}{{{f}}}\n" for k, (f, t) in MOVES.items()) + """.glitch{animation-timing-function:steps(3)}
.late{animation-name:late}@keyframes late{0%{translate:var(--x) 0}55%,92%{translate:0 0;opacity:1}96%{translate:0 0;opacity:0}97%{translate:var(--x) 0;opacity:0}100%{translate:var(--x) 0;opacity:1}}
"""
