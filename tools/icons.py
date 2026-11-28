"""Pictures the skin draws itself: the main-menu buttons, small indicators,
and a few flat pieces. Line glyphs in Norrlog's text colours: dim at rest,
white on hover, cyan when pressed.
"""

import math
import re

import pieces
import cursors

from kit import (Canvas, rrect, polyline, polygon, gradient_h, hline, wash, SCRIM, YOU, BUTTON,
                 GLYPH, DIM, TEXT, ACCENT)

MENU_GLYPH = {"AABtn": "star", "AchievBtn": "trophy", "EQActionsBtn": "bolt",
              "EQHelpBtn": "qmark", "EQInventoryBtn": "bag", "EQOptionsBtn": "gear"}


def menu_button(w, h, state, glyph):
    cv = Canvas(w, h)
    st = BUTTON.get(state, BUTTON["Normal"])
    rrect(cv, 0, 0, w, h, 4, fill=st["fill"], border=st["border"])
    c = GLYPH.get(state, GLYPH["Normal"])
    s = min(w, h) * 0.62               # glyph box
    cx, cy = w / 2, h / 2
    t = 1.3
    if glyph == "star":
        pts = []
        for i in range(10):
            r = s / 2 if i % 2 == 0 else s / 4.6
            a = -math.pi / 2 + i * math.pi / 5
            pts.append((cx + r * math.cos(a), cy + 0.6 + r * math.sin(a)))
        polygon(cv, pts, outline=c, thick=t)
    elif glyph == "trophy":
        q = s / 2
        polyline(cv, cx, cy, [(-q * 0.6, -q), (-q * 0.6, -q * 0.2), (-q * 0.3, q * 0.25), (q * 0.3, q * 0.25),
                              (q * 0.6, -q * 0.2), (q * 0.6, -q), (-q * 0.6, -q)], c, t, s * 2)
        polyline(cv, cx, cy, [(-q * 0.6, -q * 0.75), (-q, -q * 0.75), (-q, -q * 0.35), (-q * 0.6, -q * 0.15)],
                 c, t, s * 2)
        polyline(cv, cx, cy, [(q * 0.6, -q * 0.75), (q, -q * 0.75), (q, -q * 0.35), (q * 0.6, -q * 0.15)],
                 c, t, s * 2)
        polyline(cv, cx, cy, [(0, q * 0.25), (0, q * 0.65)], c, t, s * 2)
        polyline(cv, cx, cy, [(-q * 0.45, q * 0.95), (q * 0.45, q * 0.95)], c, t, s * 2)
        polyline(cv, cx, cy, [(-q * 0.25, q * 0.65), (q * 0.25, q * 0.65)], c, t, s * 2)
    elif glyph == "bolt":
        q = s / 2
        pts = [(0.15, -1), (-0.55, 0.12), (-0.02, 0.12), (-0.18, 1), (0.55, -0.15), (0.02, -0.15)]
        polygon(cv, [(cx + x * q, cy + y * q) for x, y in pts], outline=c, thick=t)
    elif glyph == "qmark":
        q = s * 0.42
        polyline(cv, cx, cy, [(-q * 0.8, -q * 0.6), (-q * 0.5, -q * 1.05), (0, -q * 1.2), (q * 0.55, -q * 1.05),
                              (q * 0.8, -q * 0.55), (q * 0.5, -q * 0.05), (0, q * 0.25), (0, q * 0.6)],
                 c, t, s * 2)
        rrect(cv, cx - 1, cy + q * 1.0, 2, 2, 1, fill=c)
    elif glyph == "bag":
        q = s / 2
        body = [(-0.68, -0.25), (0.68, -0.25), (0.95, 0.95), (-0.95, 0.95)]
        polygon(cv, [(cx + x * q, cy + y * q) for x, y in body], outline=c, thick=t)
        polyline(cv, cx, cy, [(-q * 0.32, -q * 0.25), (-q * 0.32, -q * 0.6), (-q * 0.12, -q * 0.85),
                              (q * 0.12, -q * 0.85), (q * 0.32, -q * 0.6), (q * 0.32, -q * 0.25)],
                 c, 1.1, s * 2)
    elif glyph == "gear":
        R, r, n = s / 2, s / 2 * 0.68, 8
        pts = []
        for i in range(n):
            a = i * 2 * math.pi / n
            for da, rad in ((-0.24, r), (-0.15, R), (0.15, R), (0.24, r)):
                pts.append((cx + rad * math.cos(a + da), cy + rad * math.sin(a + da)))
        polygon(cv, pts, outline=c, thick=1.1)
        hole = s * 0.22
        rrect(cv, cx - hole, cy - hole, hole * 2, hole * 2, hole, border=c, bw=1.1)
    else:
        pieces.GLYPHS[glyph](cv, cx, cy, s, c, max(t, min(w, h) / 22))
    return cv


def target_arrow(w, h, c=DIM):
    """The little hook arrow (a turned-down 'reply' arrow) before a target's
    target / pet's target name."""
    cv = Canvas(w, h)
    q = min(w, h) * 0.3
    cx, cy = w / 2, h / 2
    polyline(cv, cx, cy, [(-q, -q), (-q, q * 0.4), (q, q * 0.4)], c, 1.5, q * 4)
    polyline(cv, cx, cy, [(q * 0.45, -q * 0.1), (q, q * 0.4), (q * 0.45, q * 0.9)], c, 1.5, q * 4)
    return cv


def solid(w, h, c):
    return Canvas(w, h, c if len(c) == 4 else c + (255,))


def drag_indicator(w, h):
    cv = Canvas(w, h)
    cx, cy, r = w / 2, h / 2, min(w, h) / 2 - 0.5
    polygon(cv, [(cx, cy - r), (cx + r, cy), (cx, cy + r), (cx - r, cy)], fill=YOU)
    return cv


def unit_back(w, h):
    """Group unit frame backdrop: dark, edged top and bottom (the sides would
    smear when the client stretches it across the frame)."""
    cv = Canvas(w, h, SCRIM + (215,))
    if h >= 6:
        hline(cv, 0, 0, w, wash(0.16))
        hline(cv, 0, h - 1, w, wash(0.16))
    return cv


def unit_fill(w, h):
    """Health fill: tinted by the XML; a soft top sheen and a darkening run
    toward the right, inset a pixel top and bottom inside the backdrop's edge."""
    cv = Canvas(w, h)
    inset = 1 if h >= 6 else 0
    for y in range(inset, h - inset):
        t = (y - inset) / max(1, h - 2 * inset - 1)
        v = round(255 * (1.0 - 0.18 * t))
        hline(cv, 0, y, w, (v, v, v))
    gradient_h(cv, 0, inset, w, h - 2 * inset, (0, 0, 0), 0.0, 0.18)
    return cv


# Compass letters as strokes in a unit box (x, y in -0.5..0.5, y down).
LETTERS = {
    "N": [[(-.5, .5), (-.5, -.5), (.5, .5), (.5, -.5)]],
    "E": [[(.45, -.5), (-.45, -.5), (-.45, .5), (.45, .5)], [(-.45, 0), (.3, 0)]],
    "S": [[(.5, -.35), (.3, -.5), (-.3, -.5), (-.5, -.3), (-.35, -.06), (.35, .06),
           (.5, .3), (.3, .5), (-.3, .5), (-.5, .35)]],
    "W": [[(-.65, -.5), (-.32, .5), (0, -.15), (.32, .5), (.65, -.5)]],
}
# Where the client expects each heading on its 180px strip (2 degrees a pixel,
# matching live's art): E, S, W, N, 45px apart.
COMPASS_POINTS = [(10, "E"), (55, "S"), (100, "W"), (145, "N")]


def compass_strip(w, h):
    """The tape the client scrolls behind the compass window. Transparent so
    the panel shows through; it tiles, so marks near an edge wrap around."""
    cv = Canvas(w, h)
    mid = h / 2
    lh, lw = 8, 6                       # letter height, width

    def wrapped(x):
        return (x - w, x, x + w)

    tick = wash(0.30)
    for i in range(16):                 # every 22.5 degrees
        x = 10 + i * w / 16
        if i % 4 == 0:
            continue                    # a letter goes here
        long = i % 2 == 0               # intercardinal
        th = 5 if long else 3
        for xx in wrapped(x):
            for y0 in (1, h - 1 - th):
                polyline(cv, xx, y0 + th / 2, [(0, -th / 2), (0, th / 2)],
                         tick if long else wash(0.18), 1.2, th + 2)
    for x, ch in COMPASS_POINTS:
        c = ACCENT if ch == "N" else TEXT
        for xx in wrapped(x):
            for stroke in LETTERS[ch]:
                polyline(cv, xx, mid, [(px * lw, py * lh) for px, py in stroke], c, 1.4, 14)
    return cv


def compass_overlay(w, h):
    """Drawn over the tape: fades the tape out at both ends and marks your
    heading with a cyan notch top and bottom."""
    cv = Canvas(w, h)
    fade = min(14, w // 5)
    for i in range(fade):
        a = 1.0 - (i + 0.5) / fade
        for x in (i, w - 1 - i):
            for y in range(h):
                cv.blend(x, y, SCRIM, a * 0.9)
    cx = w / 2
    polygon(cv, [(cx - 3.5, 0), (cx + 3.5, 0), (cx, 4.5)], fill=YOU)
    polygon(cv, [(cx - 3.5, h), (cx + 3.5, h), (cx, h - 4.5)], fill=YOU)
    return cv


DONE = (20, 72, 36)


def done_title(w, h, part):
    """Title strip of a completed achievement: green where live's is blue,
    with a bright rule down the left edge and along the bottom."""
    from kit import HEAL, PANEL_ALPHA
    PANEL = SCRIM + (PANEL_ALPHA,)
    cv = Canvas(w, h)
    for y in range(h - 1):
        hline(cv, 0, y, w, PANEL)
        hline(cv, 0, y, w, DONE, 0.92)
    hline(cv, 0, h - 1, w, HEAL, 0.7)
    if part == "Left":
        for x in range(3):
            for y in range(h):
                cv.blend(x, y, HEAL, 0.9)
    return cv


def extra_art(base, state):
    """Drawing function for a piece classify() has no family rule for."""
    if base in ("NLUnitBack", "NLPowerBack", "NLThinBack"):
        return unit_back if base == "NLUnitBack" else (lambda w, h: Canvas(w, h, SCRIM + (215,)))
    if base in ("NLUnitFill", "NLPowerFill", "NLThinFill"):
        return unit_fill
    m = re.fullmatch(r"(AABtn|AchievBtn|EQActionsBtn|EQHelpBtn|EQInventoryBtn|EQOptionsBtn)"
                     r"(Normal|Flyby|Pressed|PressedFlyby|Disabled)", base)
    if m:
        return lambda w, h: menu_button(w, h, m.group(2), MENU_GLYPH[m.group(1)])
    if base in ("PetTarget_Indicator", "TT_Indicator"):
        return target_arrow
    if base == "MapPieceDarkTrans":
        return lambda w, h: solid(w, h, SCRIM + (200,))
    if base == "drag_indicator":
        return drag_indicator
    # The client tints the auto-attack outline; white tints to full colour.
    if re.fullmatch(r"AttackIndicator(Top|Bottom|Left|Right)", base):
        return lambda w, h: solid(w, h, (255, 255, 255, 255))
    m = re.fullmatch(r"Achievement_WindowTitleCompleted(Left|Middle|Right)", base)
    if m:
        return lambda w, h: done_title(w, h, m.group(1))
    picture = classic_replacement(base, state)
    if picture is not None:
        return picture
    if base == "CompassStrip":
        return compass_strip
    if base == "CompassOverlay":
        return compass_overlay
    if base == "WhitePixel":
        return lambda w, h: solid(w, h, (255, 255, 255, 255))
    return None


CURSOR_SHAPE = {"DefaultCursor": cursors.ARROW, "CursorDrag": cursors.MOVE,
                "CursorResizeNS": cursors.NS, "CursorResizeEW": cursors.CURSORS["ew.cur"][0],
                "CursorResizeNWSE": cursors.CURSORS["nwse.cur"][0],
                "CursorResizeNESW": cursors.CURSORS["nesw.cur"][0]}


def classic_replacement(base, state):
    """Pictures for pieces that used the classic window_pieces art."""
    P = pieces
    if base in CURSOR_SHAPE:
        return lambda w, h: P.cursor(w, h, CURSOR_SHAPE[base])
    m = re.fullmatch(r"(\w+?)Btn(Normal|Flyby|Pressed|PressedFlyby|Disabled)", base)
    if m and m.group(1) in ("GotMail", "RedMail"):
        dot = P.ACCENT if m.group(1) == "GotMail" else P.ENEMY
        return lambda w, h: P.mail_button(w, h, m.group(2), dot)
    if m and m.group(1) in P.SELECTOR:
        return lambda w, h: menu_button(w, h, m.group(2), P.SELECTOR[m.group(1)])
    m = re.fullmatch(r"SCBtnFlashSale(Normal|Flyby|Pressed|Disabled)", base)
    if m:
        return lambda w, h: menu_button(w, h, m.group(1), "cart")
    m = re.fullmatch(r"(%s)(Normal|Flyby|Pressed)" % "|".join(sorted(P.LOOT, key=len, reverse=True)), base)
    if m:
        return lambda w, h: menu_button(w, h, m.group(2), P.LOOT[m.group(1)])
    if base == "AutoColumn":
        return lambda w, h: menu_button(w, h, "Normal", "columns")
    if base in ("NewMailIcon", "ParcelsIcon", "ParcelsOverLimitIcon"):
        c = P.ENEMY if base == "ParcelsOverLimitIcon" else P.ACCENT
        return lambda w, h: P.icon_only(w, h, "envelope", c)
    m = re.fullmatch(r"Inv(\w+)", base)
    if m and m.group(1) in P.SLOT_LABEL:
        return lambda w, h: P.slot(w, h, P.SLOT_LABEL[m.group(1)])
    if base == "SpellBookSlot":
        return lambda w, h: P.slot(w, h)
    m = re.fullmatch(r"(Platinum|Gold|Silver|Copper)Coin", base)
    if m:
        return lambda w, h: P.coin(w, h, m.group(1))
    if base == "AllCoinTypes":
        return P.all_coins
    m = re.fullmatch(r"(Radiant|Ebon)Crystal", base)
    if m:
        return lambda w, h: P.crystal(w, h, m.group(1))
    m = re.fullmatch(r"(\w+)IconBackground", base)
    if m and m.group(1) in P.BACKDROP:
        c, a = P.BACKDROP[m.group(1)]
        return lambda w, h: P.icon_backdrop(w, h, c, a)
    m = re.fullmatch(r"PWCS(\w+)", base)
    if m and m.group(1) in P.STATUS:
        g, c = P.STATUS[m.group(1)]
        return lambda w, h: P.icon_only(w, h, g, c)
    if base.startswith("TargetBox") or base == "SmallBlank":
        return lambda w, h: Canvas(w, h)       # invisible in live too
    return None
