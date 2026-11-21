"""Norrlog's look as drawing primitives for the skin's chrome.

The palette and proportions come from Norrlog's overlay stylesheet
(crates/norrlogd/assets/overlay.css in the eqlparser repo): a near-black scrim
behind every panel, a faint 1px border, 6px corners on panels and 3-4px on
chips, cyan for "you", gold accent, red/purple/green for enemy/pet/heal, and
bars that fill behind the text with a gradient that fades toward the right.

Everything is drawn here from shapes, so the skin carries no third-party art.
"""

import os

import tga


def rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


# --- palette (overlay.css :root) ------------------------------------------
SCRIM = (14, 16, 20)            # --scrim-rgb
WASH = (232, 234, 240)          # --wash-rgb
TEXT = rgb("e8eaf0")
DIM = rgb("aeb5c2")
ACCENT = rgb("e0ad46")
YOU = rgb("22d3ee")
ENEMY = rgb("dd7076")
PET = rgb("b195e0")
HEAL = rgb("86cc74")

PANEL_ALPHA = 219               # --bg-panel: scrim at 0.86


def mix(a, b, t):
    """a blended toward b by t (0..1), opaque."""
    return tuple(round(x + (y - x) * t) for x, y in zip(a, b))


def wash(t, base=SCRIM):
    """The overlay's rgb(wash / t) laid over the scrim."""
    return mix(base, WASH, t)


BORDER = wash(0.12)             # --border is wash/0.10; a touch more at 1px
ROW = wash(0.05)                # --bg-row
TITLE = wash(0.09)              # title strip: lifted above the panel


class Canvas:
    """RGBA canvas with coverage-based (anti-aliased) shape drawing."""

    def __init__(self, w, h, fill=(0, 0, 0, 0)):
        self.w, self.h = w, h
        self.px = [fill] * (w * h)

    def get(self, x, y):
        return self.px[y * self.w + x]

    def put(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[y * self.w + x] = c if len(c) == 4 else c + (255,)

    def blend(self, x, y, c, a):
        """Source-over composite colour c at alpha a (0..1)."""
        if not (0 <= x < self.w and 0 <= y < self.h) or a <= 0:
            return
        if len(c) == 4:
            a *= c[3] / 255
            c = c[:3]
        r, g, b, da = self.get(x, y)
        da /= 255
        oa = a + da * (1 - a)
        if oa <= 0:
            return
        out = tuple(round((s * a + d * da * (1 - a)) / oa) for s, d in zip(c, (r, g, b)))
        self.px[y * self.w + x] = out + (round(oa * 255),)

    def blit(self, other, x, y):
        for yy in range(other.h):
            for xx in range(other.w):
                c = other.get(xx, yy)
                if c[3]:
                    self.blend(x + xx, y + yy, c[:3], c[3] / 255)

    def crop(self, x, y, w, h):
        out = Canvas(w, h)
        for yy in range(h):
            for xx in range(w):
                if 0 <= x + xx < self.w and 0 <= y + yy < self.h:
                    out.px[yy * w + xx] = self.get(x + xx, y + yy)
        return out

    def save(self, path):
        tga.write(path, self.w, self.h, self.px)


SS = 4  # supersampling per axis for coverage


def _rr_cover(px, py, x0, y0, x1, y1, r):
    """Fraction of pixel (px,py) inside the rounded rect [x0,x1)x[y0,y1)."""
    hit = 0
    for sy in range(SS):
        for sx in range(SS):
            fx = px + (sx + 0.5) / SS
            fy = py + (sy + 0.5) / SS
            if not (x0 <= fx < x1 and y0 <= fy < y1):
                continue
            cx = min(max(fx, x0 + r), x1 - r)
            cy = min(max(fy, y0 + r), y1 - r)
            if (fx - cx) ** 2 + (fy - cy) ** 2 <= r * r:
                hit += 1
    return hit / (SS * SS)


def rrect(cv, x, y, w, h, r, fill=None, border=None, bw=1, alpha=255):
    """Rounded rectangle with optional 1px (bw) border, anti-aliased."""
    r = max(0, min(r, w / 2, h / 2))
    ri = max(0, r - bw)
    for py in range(int(y), int(y + h)):
        for px in range(int(x), int(x + w)):
            outer = _rr_cover(px, py, x, y, x + w, y + h, r)
            if outer <= 0:
                continue
            inner = _rr_cover(px, py, x + bw, y + bw, x + w - bw, y + h - bw, ri) if border else outer
            if fill is not None:
                cv.blend(px, py, fill, inner * alpha / 255)
            if border is not None and outer - inner > 0:
                cv.blend(px, py, border, (outer - inner))


def hline(cv, x, y, w, c, a=1.0):
    for xx in range(x, x + w):
        cv.blend(xx, y, c, a)


def vline(cv, x, y, h, c, a=1.0):
    for yy in range(y, y + h):
        cv.blend(x, yy, c, a)


def gradient_h(cv, x, y, w, h, c, a0, a1, r=0):
    """Horizontal alpha gradient a0 -> a1 in colour c, clipped to radius r."""
    for py in range(y, y + h):
        for px in range(x, x + w):
            t = (px - x) / max(1, w - 1)
            cov = _rr_cover(px, py, x, y, x + w, y + h, r) if r else 1
            cv.blend(px, py, c, (a0 + (a1 - a0) * t) * cov)


def chevron(cv, cx, cy, size, direction, c, thick=1.6):
    """Open chevron (like Norrlog's ▸ toggles), anti-aliased by sampling."""
    s = size / 2
    pts = {"up": [(-s, s / 2), (0, -s / 2), (s, s / 2)],
           "down": [(-s, -s / 2), (0, s / 2), (s, -s / 2)],
           "left": [(s / 2, -s), (-s / 2, 0), (s / 2, s)],
           "right": [(-s / 2, -s), (s / 2, 0), (-s / 2, s)]}[direction]
    segs = [(pts[0], pts[1]), (pts[1], pts[2])]
    _stroke(cv, cx, cy, segs, c, thick, size)


def cross(cv, cx, cy, size, c, thick=1.6):
    s = size / 2
    _stroke(cv, cx, cy, [((-s, -s), (s, s)), ((-s, s), (s, -s))], c, thick, size)


def plus(cv, cx, cy, size, c, thick=1.6, vertical=True):
    s = size / 2
    segs = [((-s, 0), (s, 0))] + ([((0, -s), (0, s))] if vertical else [])
    _stroke(cv, cx, cy, segs, c, thick, size)


def polyline(cv, cx, cy, pts, c, thick=1.6, size=16):
    _stroke(cv, cx, cy, list(zip(pts, pts[1:])), c, thick, size)


def _stroke(cv, cx, cy, segs, c, thick, size):
    half = thick / 2
    ext = int(size / 2 + thick + 2)
    for py in range(int(cy) - ext, int(cy) + ext + 1):
        for px in range(int(cx) - ext, int(cx) + ext + 1):
            hit = 0
            for sy in range(SS):
                for sx in range(SS):
                    fx = px + (sx + 0.5) / SS - cx
                    fy = py + (sy + 0.5) / SS - cy
                    if any(_dist_seg(fx, fy, a, b) <= half for a, b in segs):
                        hit += 1
            if hit:
                cv.blend(px, py, c, hit / (SS * SS))


def _dist_seg(px, py, a, b):
    ax, ay = a
    bx, by = b
    dx, dy = bx - ax, by - ay
    L = dx * dx + dy * dy
    t = 0 if L == 0 else max(0, min(1, ((px - ax) * dx + (py - ay) * dy) / L))
    qx, qy = ax + t * dx, ay + t * dy
    return ((px - qx) ** 2 + (py - qy) ** 2) ** 0.5


# --- component looks ------------------------------------------------------
# Button states, as Norrlog's chips and tab pills: a faint wash at rest, a
# brighter one on hover, and cyan when pressed/active.
BUTTON = {
    "Normal":       dict(fill=wash(0.10), border=wash(0.22)),
    "Flyby":        dict(fill=wash(0.16), border=wash(0.34)),
    "Pressed":      dict(fill=mix(SCRIM, YOU, 0.20), border=mix(SCRIM, YOU, 0.65)),
    "PressedFlyby": dict(fill=mix(SCRIM, YOU, 0.28), border=mix(SCRIM, YOU, 0.85)),
    "Disabled":     dict(fill=wash(0.03), border=wash(0.08)),
}
GLYPH = {"Normal": DIM, "Flyby": TEXT, "Pressed": YOU, "PressedFlyby": YOU,
         "Disabled": wash(0.25)}


def button(w, h, state="Normal", r=4):
    cv = Canvas(w, h)
    st = BUTTON[state]
    rrect(cv, 0, 0, w, h, r, fill=st["fill"], border=st["border"])
    return cv


def save_all(out_dir, items):
    os.makedirs(out_dir, exist_ok=True)
    for name, cv in items:
        cv.save(os.path.join(out_dir, name))


def polygon(cv, pts, fill=None, outline=None, thick=1.5, ox=0.0, oy=0.0):
    """Filled, anti-aliased polygon with an optional outline stroked around it.
    pts are (x, y) in canvas pixels; the outline is centred on the edge."""
    pts = [(x + ox, y + oy) for x, y in pts]
    segs = list(zip(pts, pts[1:] + pts[:1]))
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    pad = thick + 1
    x0, x1 = int(min(xs) - pad), int(max(xs) + pad) + 1
    y0, y1 = int(min(ys) - pad), int(max(ys) + pad) + 1
    half = thick / 2

    def inside(fx, fy):
        c = False
        for (ax, ay), (bx, by) in segs:
            if (ay > fy) != (by > fy) and fx < ax + (fy - ay) * (bx - ax) / (by - ay):
                c = not c
        return c

    for py in range(y0, y1):
        for px in range(x0, x1):
            fin = edge = 0
            for sy in range(SS):
                for sx in range(SS):
                    fx, fy = px + (sx + 0.5) / SS, py + (sy + 0.5) / SS
                    if outline is not None and any(_dist_seg(fx, fy, a, b) <= half for a, b in segs):
                        edge += 1
                    elif inside(fx, fy):
                        fin += 1
            n = SS * SS
            if fill is not None and fin:
                cv.blend(px, py, fill, fin / n)
            if outline is not None and edge:
                cv.blend(px, py, outline, edge / n)
