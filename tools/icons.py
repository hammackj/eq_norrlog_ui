"""Pictures the skin draws itself: the main-menu buttons, small indicators,
and a few flat pieces. Line glyphs in Norrlog's text colours: dim at rest,
white on hover, cyan when pressed.
"""

import math
import re

from kit import (Canvas, rrect, polyline, polygon, SCRIM, YOU, BUTTON, GLYPH, DIM)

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


def extra_art(base, state):
    """Drawing function for a piece classify() has no family rule for."""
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
    if base == "WhitePixel":
        return lambda w, h: solid(w, h, (255, 255, 255, 255))
    return None
