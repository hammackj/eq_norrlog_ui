"""Small pictures that replace the classic EverQuest art still seen in normal
play: the selector-bar buttons, empty inventory slots, coins and crystals,
buff backgrounds and player status icons, loot buttons, highlight corners and
the in-game cursor animations.

Glyphs are thin lines in the button's text colour, like the main-menu icons.
Each glyph function draws into cv centred on (cx, cy) inside a box of size s.
"""

import math

from kit import Canvas, rrect, polyline, polygon, hline, vline, wash, SCRIM, YOU, ACCENT, ENEMY, \
    HEAL, PET, DIM, TEXT


def _arc(cx, cy, r, a0, a1, n=12):
    return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)),
             cy + r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


def _line(cv, cx, cy, pts, c, t, s):
    polyline(cv, cx, cy, pts, c, t, s * 2.5)


def _ring(cv, x, y, r, c, t):
    rrect(cv, x - r, y - r, 2 * r, 2 * r, r, border=c, bw=t)


def _dot(cv, x, y, r, c):
    rrect(cv, x - r, y - r, 2 * r, 2 * r, r, fill=c)


# -- glyphs ------------------------------------------------------------------

def envelope(cv, cx, cy, s, c, t, dot=None):
    q = s / 2
    polygon(cv, [(cx - q, cy - .62 * q), (cx + q, cy - .62 * q), (cx + q, cy + .62 * q),
                 (cx - q, cy + .62 * q)], outline=c, thick=t)
    _line(cv, cx, cy, [(-q, -.62 * q), (0, .12 * q), (q, -.62 * q)], c, t, s)
    if dot:
        _dot(cv, cx + q * .9, cy - q * .7, max(2.2, s * .14), dot)


def paw(cv, cx, cy, s, c, t):
    q = s / 2
    rrect(cv, cx - .5 * q, cy + .02 * q, q, .78 * q, .36 * q, border=c, bw=t)
    for x, y in ((-.72, -.25), (-.27, -.72), (.27, -.72), (.72, -.25)):
        _ring(cv, cx + x * q, cy + y * q, .2 * q, c, t * .9)


def grid(cv, cx, cy, s, c, t):
    q, g = s / 2, s * .1
    for x in (-q, g / 2):
        for y in (-q, g / 2):
            rrect(cv, cx + x, cy + y, q - g / 2, q - g / 2, 1.5, border=c, bw=t)


def buff(cv, cx, cy, s, c, t):
    q = s / 2
    _ring(cv, cx, cy, q, c, t)
    _line(cv, cx, cy, [(0, .5 * q), (0, -.5 * q)], c, t, s)
    _line(cv, cx, cy, [(-.4 * q, -.1 * q), (0, -.5 * q), (.4 * q, -.1 * q)], c, t, s)


def note(cv, cx, cy, s, c, t):
    q = s / 2
    rrect(cv, cx - .62 * q, cy + .35 * q, .55 * q, .45 * q, .22 * q, fill=c)
    rrect(cv, cx + .28 * q, cy + .2 * q, .55 * q, .45 * q, .22 * q, fill=c)
    _line(cv, cx, cy, [(-.1 * q, .55 * q), (-.1 * q, -.75 * q), (.8 * q, -.95 * q), (.8 * q, .4 * q)],
          c, t, s)


def shield(cv, cx, cy, s, c, t):
    q = s / 2
    pts = [(-.8, -.85), (0, -1.0), (.8, -.85), (.75, .1), (.45, .6), (0, .95), (-.45, .6), (-.75, .1)]
    polygon(cv, [(cx + x * q, cy + y * q) for x, y in pts], outline=c, thick=t)
    _line(cv, cx, cy, [(0, -.75 * q), (0, .7 * q)], c, t * .8, s)


def folded_map(cv, cx, cy, s, c, t):
    q = s / 2
    pts = [(-1, -.7), (-.33, -.9), (.33, -.7), (1, -.9), (1, .7), (.33, .9), (-.33, .7), (-1, .9)]
    polygon(cv, [(cx + x * q, cy + y * q) for x, y in pts], outline=c, thick=t)
    _line(cv, cx, cy, [(-.33 * q, -.9 * q), (-.33 * q, .7 * q)], c, t * .8, s)
    _line(cv, cx, cy, [(.33 * q, -.7 * q), (.33 * q, .9 * q)], c, t * .8, s)


def open_book(cv, cx, cy, s, c, t):
    q = s / 2
    _line(cv, cx, cy, [(0, -.55 * q), (-.45 * q, -.78 * q), (-q, -.7 * q), (-q, .72 * q),
                       (-.45 * q, .62 * q), (0, .85 * q)], c, t, s)
    _line(cv, cx, cy, [(0, -.55 * q), (.45 * q, -.78 * q), (q, -.7 * q), (q, .72 * q),
                       (.45 * q, .62 * q), (0, .85 * q)], c, t, s)
    _line(cv, cx, cy, [(0, -.55 * q), (0, .85 * q)], c, t * .8, s)


def notebook(cv, cx, cy, s, c, t):
    q = s / 2
    rrect(cv, cx - .72 * q, cy - q, 1.44 * q, 2 * q, 2, border=c, bw=t)
    for y in (-.45, 0, .45):
        _line(cv, cx, cy, [(-.38 * q, y * q), (.42 * q, y * q)], c, t * .8, s)


def swords(cv, cx, cy, s, c, t):
    q = s / 2
    for k in (1, -1):
        _line(cv, cx, cy, [(-k * .85 * q, -.85 * q), (k * .55 * q, .55 * q)], c, t, s)
        _line(cv, cx, cy, [(k * .3 * q, .8 * q), (k * .8 * q, .3 * q)], c, t, s)
        _line(cv, cx, cy, [(k * .6 * q, .6 * q), (k * .9 * q, .9 * q)], c, t, s)


def sparkle(cv, cx, cy, s, c, t):
    q = s / 2
    pts = []
    for i in range(8):
        r = q if i % 2 == 0 else q * .28
        a = -math.pi / 2 + i * math.pi / 4
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    polygon(cv, pts, outline=c, thick=t)


def person(cv, cx, cy, s, c, t, dx=0.0, scale=1.0):
    q = s / 2 * scale
    x = cx + dx
    _ring(cv, x, cy - .5 * q, .32 * q, c, t)
    _line(cv, x, cy, _arc(0, .95 * q, .72 * q, 200, 340, 10), c, t, s)


def friends(cv, cx, cy, s, c, t):
    q = s / 2
    person(cv, cx, cy + .05 * q, s, c, t, dx=-.38 * q, scale=.85)
    person(cv, cx, cy + .05 * q, s, c, t, dx=.38 * q, scale=.85)


def magnifier(cv, cx, cy, s, c, t):
    q = s / 2
    _ring(cv, cx - .18 * q, cy - .18 * q, .58 * q, c, t)
    _line(cv, cx, cy, [(.25 * q, .25 * q), (.85 * q, .85 * q)], c, t * 1.3, s)


def contact(cv, cx, cy, s, c, t):
    q = s / 2
    rrect(cv, cx - q, cy - .72 * q, 2 * q, 1.44 * q, 2, border=c, bw=t)
    _ring(cv, cx - .42 * q, cy - .12 * q, .22 * q, c, t * .9)
    _line(cv, cx, cy, _arc(-.42 * q, .55 * q, .38 * q, 200, 340, 8), c, t * .9, s)
    for y in (-.2, .2):
        _line(cv, cx, cy, [(.15 * q, y * q), (.7 * q, y * q)], c, t * .8, s)


def sync(cv, cx, cy, s, c, t):
    q = s / 2
    r = .72 * q
    _line(cv, cx, cy, _arc(0, 0, r, 200, 340, 10), c, t, s)
    _line(cv, cx, cy, _arc(0, 0, r, 20, 160, 10), c, t, s)
    a = (r * math.cos(math.radians(340)), r * math.sin(math.radians(340)))
    b = (r * math.cos(math.radians(160)), r * math.sin(math.radians(160)))
    _line(cv, cx, cy, [(a[0] - .35 * q, a[1] - .05 * q), a, (a[0] + .05 * q, a[1] - .4 * q)], c, t, s)
    _line(cv, cx, cy, [(b[0] + .35 * q, b[1] + .05 * q), b, (b[0] - .05 * q, b[1] + .4 * q)], c, t, s)


def helmet(cv, cx, cy, s, c, t):
    q = s / 2
    pts = _arc(cx, cy + .1 * q, .85 * q, 180, 360, 12) + [(cx + .85 * q, cy + .85 * q),
                                                          (cx + .2 * q, cy + .85 * q),
                                                          (cx + .2 * q, cy + .3 * q),
                                                          (cx - .2 * q, cy + .3 * q),
                                                          (cx - .2 * q, cy + .85 * q),
                                                          (cx - .85 * q, cy + .85 * q)]
    polygon(cv, pts, outline=c, thick=t)


def closed_book(cv, cx, cy, s, c, t):
    q = s / 2
    rrect(cv, cx - .7 * q, cy - q, 1.4 * q, 2 * q, 2, border=c, bw=t)
    _line(cv, cx, cy, [(-.4 * q, -q), (-.4 * q, q)], c, t * .8, s)
    sparkle(cv, cx + .18 * q, cy - .05 * q, s * .38, c, t * .8)


def hamburger(cv, cx, cy, s, c, t):
    q = s / 2
    for y in (-.6, 0, .6):
        _line(cv, cx, cy, [(-.85 * q, y * q), (.85 * q, y * q)], c, t * 1.3, s)


def cart(cv, cx, cy, s, c, t):
    q = s / 2
    _line(cv, cx, cy, [(-q, -.8 * q), (-.68 * q, -.8 * q), (-.4 * q, .4 * q), (.7 * q, .4 * q),
                       (.92 * q, -.45 * q), (-.55 * q, -.45 * q)], c, t, s)
    _ring(cv, cx - .25 * q, cy + .8 * q, .14 * q, c, t)
    _ring(cv, cx + .55 * q, cy + .8 * q, .14 * q, c, t)


def check(cv, cx, cy, s, c, t):
    q = s / 2
    _line(cv, cx, cy, [(-.8 * q, 0), (-.25 * q, .55 * q), (.85 * q, -.6 * q)], c, t * 1.3, s)


def pencil(cv, cx, cy, s, c, t):
    q = s / 2
    pts = [(.55, -.95), (.95, -.55), (-.45, .85), (-.9, .9), (-.85, .45)]
    polygon(cv, [(cx + x * q, cy + y * q) for x, y in pts], outline=c, thick=t)
    _line(cv, cx, cy, [(.3 * q, -.7 * q), (.7 * q, -.3 * q)], c, t * .8, s)


def octagon(cv, cx, cy, s, c, t):
    q = s / 2
    pts = [(cx + q * math.cos(math.radians(22.5 + 45 * i)), cy + q * math.sin(math.radians(22.5 + 45 * i)))
           for i in range(8)]
    polygon(cv, pts, outline=c, thick=t)
    _line(cv, cx, cy, [(-.4 * q, 0), (.4 * q, 0)], c, t * 1.2, s)


def cross(cv, cx, cy, s, c, t):
    q = s / 2 * .75
    _line(cv, cx, cy, [(-q, -q), (q, q)], c, t * 1.2, s)
    _line(cv, cx, cy, [(-q, q), (q, -q)], c, t * 1.2, s)


def die(cv, cx, cy, s, c, t, pips=True):
    q = s / 2
    rrect(cv, cx - .85 * q, cy - .85 * q, 1.7 * q, 1.7 * q, .3 * q, border=c, bw=t)
    if pips:
        for x, y in ((-.42, -.42), (0, 0), (.42, .42)):
            _dot(cv, cx + x * q, cy + y * q, max(1.2, .13 * q), c)


def qmark(cv, cx, cy, s, c, t):
    q = s * .42
    _line(cv, cx, cy, [(-q * .8, -q * .6), (-q * .5, -q * 1.05), (0, -q * 1.2), (q * .55, -q * 1.05),
                       (q * .8, -q * .55), (q * .5, -q * .05), (0, q * .25), (0, q * .6)], c, t, s)
    _dot(cv, cx, cy + q * 1.05, max(1.0, t * .8), c)


def qmark_done(cv, cx, cy, s, c, t):
    qmark(cv, cx - s * .12, cy, s * .85, c, t)
    check(cv, cx + s * .3, cy + s * .3, s * .38, c, t)


def qmark_roll(cv, cx, cy, s, c, t):
    die(cv, cx, cy, s, c, t, pips=False)
    qmark(cv, cx, cy, s * .62, c, t)


def columns(cv, cx, cy, s, c, t):
    q = s / 2
    for x in (-.6, 0, .6):
        _line(cv, cx, cy, [(x * q, -.75 * q), (x * q, .75 * q)], c, t * 1.2, s)


def hourglass(cv, cx, cy, s, c, t):
    q = s / 2
    _line(cv, cx, cy, [(-.6 * q, -q), (.6 * q, -q)], c, t, s)
    _line(cv, cx, cy, [(-.6 * q, q), (.6 * q, q)], c, t, s)
    polygon(cv, [(cx - .45 * q, cy - q), (cx + .45 * q, cy - q), (cx, cy), (cx + .45 * q, cy + q),
                 (cx - .45 * q, cy + q), (cx, cy)], outline=c, thick=t)


def plus_sign(cv, cx, cy, s, c, t):
    q = s / 2 * .8
    _line(cv, cx, cy, [(-q, 0), (q, 0)], c, t * 1.5, s)
    _line(cv, cx, cy, [(0, -q), (0, q)], c, t * 1.5, s)


def down_arrows(cv, cx, cy, s, c, t):
    q = s / 2
    for y in (-.45, .15):
        _line(cv, cx, cy, [(-.6 * q, y * q), (0, (y + .5) * q), (.6 * q, y * q)], c, t * 1.2, s)


def standing(cv, cx, cy, s, c, t):
    q = s / 2
    _ring(cv, cx, cy - .72 * q, .22 * q, c, t)
    _line(cv, cx, cy, [(0, -.42 * q), (0, .3 * q)], c, t, s)
    _line(cv, cx, cy, [(-.5 * q, -.15 * q), (0, -.32 * q), (.5 * q, -.15 * q)], c, t, s)
    _line(cv, cx, cy, [(-.35 * q, q), (0, .3 * q), (.35 * q, q)], c, t, s)


GLYPHS = {
    "envelope": envelope, "paw": paw, "grid": grid, "buff": buff, "note": note, "shield": shield,
    "map": folded_map, "open_book": open_book, "notebook": notebook, "swords": swords,
    "sparkle": sparkle, "friends": friends, "magnifier": magnifier, "contact": contact, "sync": sync,
    "helmet": helmet, "closed_book": closed_book, "hamburger": hamburger, "cart": cart,
    "check": check, "pencil": pencil, "octagon": octagon, "cross": cross, "die": die, "qmark": qmark,
    "qmark_done": qmark_done, "qmark_roll": qmark_roll, "columns": columns,
}


# -- a 5x7 pixel font for slot labels ------------------------------------------

_ROWS = {
    "A": [".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "B": ["####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."],
    "C": [".####", "#....", "#....", "#....", "#....", "#....", ".####"],
    "D": ["####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."],
    "E": ["#####", "#....", "#....", "####.", "#....", "#....", "#####"],
    "F": ["#####", "#....", "#....", "####.", "#....", "#....", "#...."],
    "G": [".####", "#....", "#....", "#..##", "#...#", "#...#", ".####"],
    "H": ["#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "I": ["#####", "..#..", "..#..", "..#..", "..#..", "..#..", "#####"],
    "K": ["#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"],
    "L": ["#....", "#....", "#....", "#....", "#....", "#....", "#####"],
    "M": ["#...#", "##.##", "#.#.#", "#...#", "#...#", "#...#", "#...#"],
    "N": ["#...#", "##..#", "#.#.#", "#..##", "#...#", "#...#", "#...#"],
    "O": [".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
    "P": ["####.", "#...#", "#...#", "####.", "#....", "#....", "#...."],
    "R": ["####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"],
    "S": [".####", "#....", "#....", ".###.", "....#", "....#", "####."],
    "T": ["#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."],
    "W": ["#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"],
}
FONT = {k: "".join(v) for k, v in _ROWS.items()}


def text(cv, x, y, s, c):
    for i, ch in enumerate(s):
        bits = FONT[ch]
        for r in range(7):
            for k in range(5):
                if bits[r * 5 + k] == "#":
                    cv.blend(x + i * 6 + k, y + r, c[:3], (c[3] / 255) if len(c) == 4 else 1.0)


def text_width(s):
    return len(s) * 6 - 1


# -- whole pictures ------------------------------------------------------------

SLOT_LABEL = {
    "Ear": "EAR", "Neck": "NECK", "Head": "HEAD", "Face": "FACE", "Chest": "CHEST",
    "AboutBody": "BACK", "Arms": "ARMS", "Shoulders": "SHLDR", "Wrist": "WRIST", "Waist": "WAIST",
    "Hands": "HANDS", "Ring": "RING", "Legs": "LEGS", "Feet": "FEET", "Primary": "PRI",
    "Secondary": "SEC", "Range": "RANGE", "Ammo": "AMMO", "PowerSource": "POWER", "Charm": "CHARM",
}


def slot(w, h, label=None):
    """An empty item slot: a dark well with a faint label naming the slot."""
    cv = Canvas(w, h)
    rrect(cv, 0, 0, w, h, 4, fill=SCRIM + (200,), border=wash(0.14))
    if label:
        tw = text_width(label)
        text(cv, (w - tw) // 2, (h - 7) // 2, label, DIM + (120,))
    return cv


COIN = {"Platinum": (206, 214, 228), "Gold": ACCENT, "Silver": (168, 174, 186),
        "Copper": (200, 118, 70)}


def _coin(cv, x, y, r, c):
    dark = tuple(round(v * .55) for v in c)
    rrect(cv, x - r, y - r, 2 * r, 2 * r, r, fill=c, border=dark, bw=1)
    hi = tuple(min(255, round(v + (255 - v) * .45)) for v in c)
    _line(cv, x, y, _arc(0, 0, r * .55, 200, 290, 6), hi, 1.0, r * 2)


def coin(w, h, metal):
    cv = Canvas(w, h)
    _coin(cv, w / 2, h / 2, min(w, h) / 2 - .5, COIN[metal])
    return cv


def all_coins(w, h):
    cv = Canvas(w, h)
    r = min(w, h) / 4.2
    for (fx, fy), m in zip(((.32, .32), (.68, .32), (.32, .7), (.68, .7)),
                           ("Platinum", "Gold", "Silver", "Copper")):
        _coin(cv, w * fx, h * fy, r, COIN[m])
    return cv


def crystal(w, h, kind):
    cv = Canvas(w, h)
    fill, edge = ((200, 236, 250), YOU) if kind == "Radiant" else ((58, 42, 78), PET)
    cx, cy = w / 2, h / 2
    rx, ry = w * .36, h * .46
    pts = [(cx, cy - ry), (cx + rx, cy - ry * .25), (cx + rx * .6, cy + ry * .55), (cx, cy + ry),
           (cx - rx * .6, cy + ry * .55), (cx - rx, cy - ry * .25)]
    polygon(cv, pts, fill=fill, outline=edge, thick=1.1)
    _line(cv, cx, cy, [(-rx, -ry * .25), (0, ry * .05), (rx, -ry * .25)], edge, .9, max(w, h))
    _line(cv, cx, cy, [(0, ry * .05), (0, ry)], edge, .9, max(w, h))
    return cv


def plain_button(w, h, state, glyph, scale=0.62, r=4):
    from kit import BUTTON, GLYPH
    cv = Canvas(w, h)
    st = BUTTON.get(state, BUTTON["Normal"])
    rrect(cv, 0, 0, w, h, r, fill=st["fill"], border=st["border"])
    c = GLYPH.get(state, GLYPH["Normal"])
    s = min(w, h) * scale
    t = max(1.3, min(w, h) / 20)
    GLYPHS[glyph](cv, w / 2, h / 2, s, c, t)
    return cv


def mail_button(w, h, state, dot):
    cv = plain_button(w, h, state, "envelope")
    from kit import GLYPH
    if dot:
        s = min(w, h) * .62
        _dot(cv, w / 2 + s / 2 * .9, h / 2 - s / 2 * .7, max(2.2, s * .14), dot)
    return cv


def icon_only(w, h, glyph, c, scale=0.62):
    cv = Canvas(w, h)
    GLYPHS_ALL[glyph](cv, w / 2, h / 2, min(w, h) * scale, c, max(1.4, min(w, h) / 16))
    return cv


GLYPHS_ALL = dict(GLYPHS, hourglass=hourglass, plus=plus_sign, down=down_arrows, standing=standing)


def icon_backdrop(w, h, c, a):
    """Buff slot backdrops: a flat tint the client stretches behind an icon."""
    return Canvas(w, h, c + (a,))


def highlight(w, h, part):
    """Selection highlight pieces: a 2px cyan rule on the outside edges."""
    cv = Canvas(w, h)
    t = 2
    if "Top" in part:
        for y in range(t):
            hline(cv, 0, y, w, YOU)
    if "Bottom" in part:
        for y in range(h - t, h):
            hline(cv, 0, y, w, YOU)
    if "Left" in part:
        for x in range(t):
            vline(cv, x, 0, h, YOU)
    if "Right" in part:
        for x in range(w - t, w):
            vline(cv, x, 0, h, YOU)
    return cv


# -- cursors, drawn at the animation's size --------------------------------------

def cursor(w, h, pts, edge=YOU, fill=(8, 9, 11)):
    from cursors import SIZE
    k = min(w, h) / SIZE
    cv = Canvas(w, h)
    polygon(cv, [(x * k, y * k) for x, y in pts], fill=fill, outline=edge, thick=1.3)
    return cv


SELECTOR = {
    "Inventory": "bag", "PetInfo": "paw", "Hotbox": "grid", "Buff": "buff", "Song": "note",
    "Guild": "shield", "Map": "map", "Story": "open_book", "Journal": "notebook",
    "CombatSkill": "swords", "Actions": "bolt", "CastSpell": "sparkle", "Friends": "friends",
    "Help": "qmark", "LFG": "magnifier", "Options": "gear", "AddressBook": "contact",
    "AddressBookSync": "sync", "Mercenary": "helmet", "Mail": "envelope", "Book": "closed_book",
    "EQ": "hamburger", "SC": "cart",
}
LOOT = {"Check": "check", "Edit": "pencil", "Stop": "octagon", "Cancel": "cross", "Roll": "die",
        "Question": "qmark", "QuestionDone": "qmark_done", "QuestionRoll": "qmark_roll"}
STATUS = {"InCombat": ("swords", ENEMY), "Timer": ("hourglass", ACCENT), "Debuff": ("down", PET),
          "Standing": ("standing", DIM), "Regen": ("plus", HEAL)}
BACKDROP = {"Blue": (YOU, 70), "Red": (ENEMY, 90), "Yellow": (ACCENT, 80), "White": (TEXT, 60),
            "PetBlue": (YOU, 70), "PetRed": (ENEMY, 90)}
