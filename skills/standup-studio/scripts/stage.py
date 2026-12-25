"""Original 720x1280 vector stage. All transforms use logical stage coordinates."""

from functools import lru_cache
from math import cos, sin, sqrt

import skia as sk

W, H = 720, 1280
sf = sk.Surface(W, H)
c = sf.getCanvas()

fonts = []


def configure(glyphs, font_file=None):
    """Resolve by glyph coverage, including on Linux hosts without macOS fonts."""
    fm = sk.FontMgr.RefDefault()
    names = [
        "PingFang SC",
        "Microsoft YaHei",
        "Noto Sans CJK SC",
        "Source Han Sans SC",
        "WenQuanYi Zen Hei",
        "Heiti SC",
        "Arial Unicode MS",
        "Arial",
        "DejaVu Sans",
    ]
    candidates = (
        [sk.Typeface.MakeFromFile(str(font_file))]
        if font_file
        else [fm.matchFamilyStyle(n, sk.FontStyle.Bold()) for n in names]
    )
    chosen = next(
        (
            f
            for f in candidates
            if f and all(sk.Font(f, 32).textToGlyphs("".join(sorted(set(glyphs)))))
        ),
        None,
    )
    if chosen is None:
        raise ValueError(
            "No font covers all text. Install Noto Sans CJK SC or pass --font FILE. Check emoji and uncommon characters."
        )
    latin = fm.matchFamilyStyle("DIN Condensed", sk.FontStyle.Bold()) or chosen
    fonts[:] = [chosen, chosen, chosen, latin]
    font.cache_clear()
    return chosen.getFamilyName()


def C(k):
    return int("ff" + k, 16) if len(k) == 6 else int(k, 16)


@lru_cache(None)
def paint(col, width=0, blur=0):
    p = sk.Paint(Color=C(col), AntiAlias=True)
    if width:
        p.setStyle(sk.Paint.kStroke_Style)
        p.setStrokeWidth(width)
        p.setStrokeCap(sk.Paint.kRound_Cap)
        p.setStrokeJoin(sk.Paint.kRound_Join)
    if blur:
        p.setMaskFilter(sk.MaskFilter.MakeBlur(sk.BlurStyle.kNormal_BlurStyle, blur))
    return p


def P(k, w=0, b=0):
    return paint(k, w, b) if isinstance(k, str) else k


def grad(x, y, X, Y, *cols):
    return sk.Paint(
        Shader=sk.GradientShader.MakeLinear([(x, y), (X, Y)], [C(a) for a in cols]),
        AntiAlias=True,
    )


def rect(x, y, w, h, r, k, d=0, b=0):
    c.drawRoundRect(sk.Rect.MakeXYWH(x, y, w, h), r, r, P(k, d, b))


def oval(x, y, rx, ry, k, d=0, b=0):
    c.drawOval(sk.Rect.MakeXYWH(x - rx, y - ry, rx * 2, ry * 2), P(k, d, b))


def ln(x, y, X, Y, k, w=3, b=0):
    c.drawLine(x, y, X, Y, P(k, w, b))


def path(pts, k, w=0, b=0):
    p = sk.Path()
    p.moveTo(*pts[0])
    for a in pts[1:]:
        {2: p.lineTo, 4: p.quadTo, 6: p.cubicTo}[len(a)](*a)
    if not w:
        p.close()
    c.drawPath(p, P(k, w, b))


def tr(x=0, y=0, a=0, s=1):
    c.save()
    c.translate(x, y)
    c.rotate(a)
    c.scale(s, s)


def re():
    c.restore()


@lru_cache(None)
def font(f, z):
    g = sk.Font(fonts[f], z)
    g.setSubpixel(True)
    return g


def txt(s, x, y, z, k, f=0, w=0, b=0):
    g = font(f, z)
    c.drawString(s, x - g.measureText(s) * 0.5, y, g, P(k, w, b))


ink = "171323"
lamp = "ffcc73"
cream = "fff1c9"
aqua = "84ffe6"


def stage(title=None):
    c.clear(C("20101b"))
    rect(
        -100,
        0,
        930,
        980,
        0,
        grad(0, 0, 0, 990, "2b1122", "61223c", "a2313d", "591b31", "170f21"),
    )
    for i in range(-3, 23):
        x = i * 43
        path(
            [(x, 0), (x + 15, 0), (x + 20 + (x - 360) / 24, 990), (x - 15, 990)],
            grad(x - 7, 0, x + 28, 0, "00170814", "8a190917", "1b220715"),
        )
        ln(x + 21, 0, x + 18, 970, "22ff8665", 7, 3)
    for x in [100, 620]:
        path(
            [
                (x - 25, 0),
                (x + 25, 0),
                (553 + (360 - x) * 0.4, 1010),
                (138 + (360 - x) * 0.4, 1010),
            ],
            grad(0, 0, 0, 990, "64fff9d1", "18ffd789", "04ff9957"),
        )
    for x in (23, 697):
        rect(x - 6, 0, 12, 976, 0, "28141b")
        for y in range(10, 943, 63):
            oval(x, y, 11, 12, "ff7948", 0, 12)
            oval(x, y, 5, 6, "ffd289")
            oval(x, y, 3, 3, "fffcd7")
    for i in range(13):
        rect(
            0,
            947 + 26 * i,
            720,
            25,
            0,
            grad(0, 0, 720, 0, "2b1424", "85353c", "331829"),
        )
    for y in (949, 951, 960):
        ln(0, y, 720, y, "df7057", 2)
    oval(360, 987, 301, 50, "41ffb774", 0, 12)
    oval(360, 987, 295, 47, "42ffb474")
    # small stage furniture
    tr(591, 834)
    for x in [-26, 26]:
        ln(x, 2, x * 1.6, 135, "190f1e", 10)
        ln(x - 2, 0, x * 1.6 - 2, 131, "df8164", 2)
    ln(-36, 88, 35, 88, "190f1e", 7)
    oval(0, 6, 58, 13, "170e1a")
    oval(0, -1, 58, 12, "e79664")
    oval(0, 1, 55, 9, "8e4437")
    rect(-10, -47, 20, 46, 4, "a3dcda")
    rect(-7, -55, 14, 9, 3, "e8f7f2")
    rect(-8, -60, 16, 7, 2, "448c9d")
    rect(-10, -34, 20, 19, 2, "35819a")
    ln(-6, -40, -6, -6, "caeff6")
    re()
    if not title:
        return sf.makeImageSnapshot()
    for i in range(7):
        x = 100 + i * 83
        oval(x, 81, 3, 3, "ffeb9b")
        oval(x, 81, 10, 10, "ffc15a", 0, 11)
    tr(360, 156, -4)
    for r, col in [(18, "c03037"), (6, "ff7950")]:
        rect(-247, -58, 494, 114, 48, col, 4, r)
    rect(-247, -58, 494, 114, 48, "ffc487", 3)
    for b, k in [(13, "feb455"), (4, "ff8448"), (0, "fff5d0")]:
        txt(title, 0, 22, fit(title, 440, 64), k, 0, 0, b)
    re()
    for x in (66, 651):
        for t in range(3):
            ln(
                x + (-1 if x == 66 else 1) * 4,
                155 + t * 18,
                x + (1 if x == 66 else -1) * 25,
                162 + t * 13,
                lamp,
                4,
            )
    txt("S T A N D U P    /    S T U D I O", 360, 263, 22, "f5c790", 3)
    return sf.makeImageSnapshot()


def mic():
    tr(0, 0, 19)
    rect(-13, -43, 26, 113, 11, ink)
    rect(-10, -38, 20, 102, 9, grad(-10, 0, 11, 0, "3c4050", "757988", "272534"))
    oval(0, -45, 24, 28, ink)
    oval(0, -46, 21, 24, grad(-10, -61, 13, -33, "fff4ce", "a6abba", "505065"))
    for y in range(-4, 5):
        for x in range(-4, 5):
            if x * x + y * y < 20:
                oval(x * 4.2, -46 + y * 4.7, 1.1, 1.4, "ad171323")
    ln(-21, -43, 21, -43, ink, 5)
    ln(-20, -44, 20, -44, "9a9ea7", 2)
    ln(-9, -14, 9, -14, lamp, 4)
    re()


def arm(x, y, X, Y, r):
    # two articulated links
    u, v = X - x, Y - y
    d = max(0.1, sqrt(u * u + v * v))
    h = min(67, sqrt(max(0, 89**2 - (d * 0.5) ** 2)))
    ex = x + u * 0.5 - v / d * h * r
    ey = y + v * 0.5 + u / d * h * r
    for w, k in [(37, ink), (28, "464258"), (18, "2e2b3c")]:
        ln(x, y, ex, ey, k, w)
        ln(ex, ey, X, Y, k, w)
    oval(ex, ey, 22, 22, ink)
    oval(ex, ey, 16, 16, "69637a")
    oval(ex, ey, 8, 8, "373244")
    ln(x, y, ex, ey, "666678", 5)
    ln(ex, ey, X, Y, "a6afad", 4)
    for t in [0.2, 0.4, 0.6, 0.8]:
        oval(ex * (1 - t) + X * t, ey * (1 - t) + Y * t, 13, 13, "303243", 3)


def shoe(x):
    tr(x, 188)
    c.scale(1 if x > 0 else -1, 1)
    ln(0, -28, 0, 50, ink, 49)
    ln(0, -30, 0, 50, "484658", 35)
    for y in (4, 15, 26):
        ln(-16, y, 16, y, ink, 4)
    rect(-31, 35, 106, 53, 21, ink)
    rect(-26, 40, 95, 43, 18, "e45936")
    rect(-28, 69, 99, 15, 6, "ffdf9e")
    ln(-13, 51, 13, 51, cream, 6)
    ln(-13, 61, 13, 61, cream, 6)
    re()


def bot(t, v, em, beat, look, pose):
    # eyes, cheeks and jaw on the CRT
    sway = sin(t * 2.5) * 6 + look * 10
    dy = sin(t * 4) * 3 + beat * 6
    tr(360, 719)
    oval(0, 268, 171, 21, "63110916")
    for x in [-52, 52]:
        shoe(x)
    tr(sway, dy)
    X = -94 - 8 * look
    Y = -65 + 8 * sin(3 * t) - v * 9 + (25 if em == 2 else 0)
    xx, yy = [(126, 113), (196, -20), (181, -99), (143, 47), (150, -52), (101, -112)][
        pose
    ]
    ex = xx + sin(3.7 * t) * 8
    ey = yy + sin(5 * t + 1) * 10 - 12 * beat
    arm(-77, 42, X, Y, -1)
    arm(78, 41, ex, ey, 1)
    rect(-93, -7, 186, 189, 53, ink)
    rect(-86, -2, 172, 175, 46, grad(-90, 0, 90, 113, "ffe8af", "f7c175", "d88050"))
    rect(-79, 104, 158, 57, 24, "d98951")
    rect(-61, 105, 122, 41, 14, "382536")
    rect(-56, 109, 112, 33, 10, "201426")
    txt("MIC", 0, 136, 29, cream, 3)
    rect(-58, 8, 116, 53, 21, "422237")
    # scarf
    path([(14, 3), (52, 21), (29, 100), (6, 91), (-15, 97)], ink)
    path([(15, 9), (46, 22), (26, 93), (5, 84), (-10, 88)], "e74332")
    rect(-90, -27, 180, 57, 24, ink)
    rect(-85, -22, 170, 47, 21, "d93a32")
    rect(-80, -18, 154, 24, 16, "f55738")
    # head
    tr(
        look * 9,
        -125 + 6 * sin(4.1 * t) + v * 4,
        look * 5 + sin(t * 2.8) * 3 + beat * 4 + (-7 if em == 2 else 0),
    )
    ln(0, -99, 10 * sin(t * 2.5), -150, ink, 10)
    ln(0, -99, 10 * sin(t * 2.5), -149, "f6a35c", 4)
    ax = 10 * sin(t * 2.5)
    oval(ax, -152, 15, 15, ink)
    oval(ax, -152, 11, 11, "ff5841")
    oval(ax - 3, -155, 4, 4, cream)
    for x in [-145, 145]:
        rect(x - 24, -45, 48, 96, 18, ink)
        rect(x - 18, -38, 36, 82, 15, "c46744")
        for y in [-13, 0, 13]:
            ln(x - 11, y, x + 10, y, "763c35", 5)
    rect(-154, -116, 308, 231, 62, ink)
    rect(
        -147, -109, 294, 218, 56, grad(-100, -109, 0, 106, "fff6cd", "ffdd95", "e09358")
    )
    rect(-133, -93, 266, 178, 44, "a96742")
    rect(-133, -87, 266, 175, 44, ink)
    tr(look * 4, -2)
    rect(-126, -78, 252, 160, 39, grad(0, -77, 0, 80, "254554", "172737", "101826"))
    for y in range(-59, 66, 6):
        ln(-117, y, 117, y, "0b78ffee", 1)
    blink = min(1, abs((t + 0.12) % 3.77 - 1.08) * 12, abs(t % 6.7 - 4.42) * 13)
    for j in [-1, 1]:
        x = j * 52 + look * 11
        y = -13
        if em == 1:
            ln(x - 21, y - j * 8, x + 21, y + j * 8, lamp, 9)
            ln(x - 21, y + j * 8, x + 21, y - j * 8, lamp, 9)
        elif em == 2:
            ln(x - 20, y + 3 + j * 4, x + 18, y + 3 - j * 4, aqua, 6)
            oval(x, y + 8, 8, 6 * blink + 1, aqua)
        elif em == 3:
            path([(x - 18, y + 7), (x, y - 26, x + 18, y + 7)], aqua, 7)
        else:
            oval(x, y, 12, 23 * blink + 1, aqua)
            if em == 4:
                ln(x - 17, y - 33 + j * 9, x + 17, y - 33 - j * 9, lamp, 6)
        for dx in [-7, 0, 7]:
            ln(x + dx - 3, 20, x + dx + 1, 13, "d66756", 3)
    h = v * 26
    if v < 0.12:
        path([(-23, 39), (0, 42 + (-10 if em in [2, 4] else 11), 23, 39)], aqua, 5)
    else:
        oval(0, 40, 17 + v * 12, 4 + h, aqua)
        if v > 0.32:
            oval(0, 42, 13 + v * 11, h - 1, "122133")
            oval(0, 40 + h * 0.7, 11, h * 0.26, "ff916a")
    re()
    for x in (79, 89, 99):
        ln(x, 95, x + 3, 91, "714333", 3)
    re()
    path(
        [
            (X - 15, Y + 48),
            (X - 103, Y + 270, -132, 255, -274, 269),
            (-337, 275, -291, 314, -470, 310),
        ],
        ink,
        5,
    )
    tr(X, Y)
    mic()
    rect(-30, -6, 53, 55, 19, ink)
    rect(-25, -1, 43, 45, 16, "ffcb86")
    for j in range(3):
        rect(-4, 3 + j * 12, 30, 14, 6, ink)
        rect(-4, 5 + j * 12, 26, 10, 5, "ffe3a6")
    re()
    tr(ex, ey, 18 * sin(t * 3) + look * 5)
    if pose in (3, 5):
        rect(-28, -69, 63, 104, 12, ink)
        rect(-22, -63, 51, 92, 9, "718094")
        oval(-8, -49, 8, 8, ink)
        oval(-8, -49, 4, 4, "6592ab")
    if pose == 2:
        rect(-19, -66, 23, 68, 11, ink)
        rect(-14, -60, 13, 62, 7, "ffdd96")
    if pose in (1, 4):
        for i in (0, 1, 2):
            ln(2, i * 14 - 19, 41 - i * 6, i * 16 - 24, ink, 22)
            ln(2, i * 14 - 19, 41 - i * 6, i * 16 - 24, "ffe1a3", 13)
    rect(-28, -24, 54, 57, 19, ink)
    rect(-22, -18, 43, 45, 15, "ffca86")
    ln(-11, -12, 6, 2, "fff0c2", 10)
    re()
    re()
    re()


def crowd(t, laugh):
    for i, x in enumerate([-3, 112, 230, 379, 499, 623, 717]):
        y = (
            1167
            - 48 * cos(i * 5)
            + 7 * sin(i * 9 + t * 2)
            + laugh * 10 * sin(t * 14 + i * 4)
        )
        for d, k in [(-4, "663444"), (0, "1d1223")]:
            oval(x, y + d, 71, 85, k)
            oval(x, 135 + y + d, 122, 102, k)
    for i, x in enumerate([27, 197, 377, 535, 702]):
        y = 1233 + 32 * sin(8 * i) + laugh * 12 * cos(t * 15 + i)
        oval(x, y, 86, 92, "0d0c1b")
        oval(x, y + 141, 140, 103, "0d0c1b")


MOODS = ["talk", "punch", "dry", "smile", "angry"]
POSES = ["rest", "open", "point", "phone"]


@lru_cache(1024)
def fit(s, w, max_size):
    size = max_size
    while size > 0 and font(0, size).measureText(s) > w:
        size -= 1
    return size


@lru_cache(1024)
def split_caption(s):
    if fit(s, 618, 48) >= 41:
        return (s,)
    candidates = []
    for i in range(1, len(s)):
        if s[i] in "，。、；！：？！,.:?!）…”」" or s[i - 1] in "（“「":
            continue
        if (
            s[i - 1].isascii()
            and s[i].isascii()
            and s[i - 1].isalnum()
            and s[i].isalnum()
        ):
            continue
        left, right = s[:i].strip(), s[i:].strip()
        if not left or not right:
            continue
        w1, w2 = (font(0, 40).measureText(line) for line in [left, right])
        candidates.append(
            (abs(w1 - w2) - (125 if left[-1] in "，。！？、,?!" else 0), left, right)
        )
    return min(candidates)[1:] if candidates else (s,)


def check_layout(title, cues):
    if fit(title, 440, 64) < 32:
        raise ValueError("Shorten title")
    for item in cues:
        for tag in ("card", "stamp"):
            if item.get(tag) and fit(item[tag], 427, 62) < 34:
                raise ValueError(f"Shorten {tag}: {item[tag]}")
        if any(fit(line, 618, 48) < 34 for line in split_caption(item["text"])):
            raise ValueError("Split caption into shorter cues: " + item["text"])


def draw_prop(item, q):
    stamp = item.get("stamp")
    label = stamp or item.get("card")
    if not label:
        return
    scale = min(1, 0.72 + q * 3) + 0.08 * max(0, 1 - abs(q - 0.12) * 9)
    tr(360, 202, -7 if stamp else 3, scale)
    rect(-239, -58, 488, 138, 14, "7a0c0910")
    rect(-244, -68, 488, 136, 14, cream)
    if stamp:
        rect(-236, -60, 472, 120, 9, "c63829", 6)
    else:
        rect(-244, -68, 488, 28, 9, "dd4731")
        for x in [-214, 214]:
            oval(x, -54, 5, 5, cream)
    z = fit(label, 427, 62)
    txt(label, 0, z * 0.35 + (0 if stamp else 13), z, "c63829" if stamp else ink)
    re()


def render(backgrounds, t, item, index, v, laugh):
    q = t - item["at"]
    mood = item.get("mood", "talk")
    strong = mood == "punch"
    pose = item.get("pose", ["open", "rest", "point"][index % 3])
    zoom = 1.48 if strong else (1, 1.24, 1.06, 1.33)[index % 4]
    prop = item.get("stamp") or item.get("card")
    tr(360, 610, 0, zoom + 0.03 * min(1, q / 3))
    c.translate(-360, -610)
    c.drawImage(backgrounds[int(zoom == 1 and not prop)], 0, 0)
    bot(
        t,
        v,
        MOODS.index(mood),
        max(0, 1 - 3 * q) * sin(q * 14),
        0.46 * sin(t * 1.1) + 0.56 * cos(index * 1.7),
        POSES.index(pose),
    )
    re()
    crowd(t, laugh)
    draw_prop(item, q)
    if t < item["end"]:
        lines = split_caption(item["text"])
        z = min(fit(line, 618, 48) for line in lines)
        for i, line in enumerate(lines):
            y = 1070 - 32 * (len(lines) - 1) + i * 60
            txt(line, 360, y + 2, z, ink, 0, 11)
            txt(line, 360, y, z, "ffe354" if strong else cream)
