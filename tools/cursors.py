"""The skin's mouse cursors: black shapes with a Norrlog-cyan outline, written
as standard Windows .cur files (32-bit with alpha, plus an AND mask for
anything that ignores alpha).
"""

import math
import os
import struct

from kit import Canvas, polygon, YOU

SIZE = 32
FILL = (8, 9, 11)
EDGE = YOU
THICK = 1.6


def _rotate(pts, deg, c=16.0):
    a = math.radians(deg)
    ca, sa = math.cos(a), math.sin(a)
    return [(c + (x - c) * ca - (y - c) * sa, c + (x - c) * sa + (y - c) * ca) for x, y in pts]


ARROW = [(1.5, 1.5), (1.5, 22), (6.5, 17.2), (10.2, 26), (13.6, 24.6), (10, 16), (16.5, 16)]
IBEAM = [(11, 4), (21, 4), (21, 7), (17.5, 7), (17.5, 25), (21, 25), (21, 28), (11, 28),
         (11, 25), (14.5, 25), (14.5, 7), (11, 7)]
NS = [(16, 2.5), (22.5, 10), (18.2, 10), (18.2, 22), (22.5, 22), (16, 29.5), (9.5, 22),
      (13.8, 22), (13.8, 10), (9.5, 10)]
MOVE = [(16, 2), (21, 7), (18, 7), (18, 14), (25, 14), (25, 11), (30, 16), (25, 21), (25, 18),
        (18, 18), (18, 25), (21, 25), (16, 30), (11, 25), (14, 25), (14, 18), (7, 18), (7, 21),
        (2, 16), (7, 11), (7, 14), (14, 14), (14, 7), (11, 7)]

# file name -> (outline points, hotspot)
CURSORS = {
    "arrow.cur": (ARROW, (1, 1)),
    "ibeam.cur": (IBEAM, (16, 16)),
    "move.cur": (MOVE, (16, 16)),
    "ns.cur": (NS, (16, 16)),
    "ew.cur": (_rotate(NS, 90), (16, 16)),
    "nwse.cur": (_rotate(NS, -45), (16, 16)),
    "nesw.cur": (_rotate(NS, 45), (16, 16)),
}


def draw(pts):
    cv = Canvas(SIZE, SIZE)
    polygon(cv, pts, fill=FILL, outline=EDGE, thick=THICK)
    return cv


def write_cur(path, cv, hotspot):
    w, h = cv.w, cv.h
    xor = bytearray()
    for y in range(h - 1, -1, -1):
        for x in range(w):
            r, g, b, a = cv.get(x, y)
            xor += bytes((b, g, r, a))
    stride = ((w + 31) // 32) * 4
    andm = bytearray()
    for y in range(h - 1, -1, -1):
        row = bytearray(stride)
        for x in range(w):
            if cv.get(x, y)[3] == 0:
                row[x // 8] |= 0x80 >> (x % 8)
        andm += row
    bih = struct.pack("<IiiHHIIiiII", 40, w, h * 2, 1, 32, 0, len(xor) + len(andm), 0, 0, 0, 0)
    img = bih + xor + andm
    head = struct.pack("<HHH", 0, 2, 1)
    entry = struct.pack("<BBBBHHII", w % 256, h % 256, 0, 0, hotspot[0], hotspot[1], len(img), 6 + 16)
    with open(path, "wb") as fh:
        fh.write(head + entry + img)


def build(out):
    for name, (pts, hot) in CURSORS.items():
        write_cur(os.path.join(out, name), draw(pts), hot)
    return sorted(CURSORS)
