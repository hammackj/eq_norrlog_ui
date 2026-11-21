"""Minimal TGA reader/writer: 24/32-bit truecolor, raw (type 2) or RLE (type 10).

Pixels are handled as a flat list of (r, g, b, a) tuples, row-major, top row
first, whatever the file's own origin bit says.
"""

import struct


def read(path):
    with open(path, "rb") as fh:
        b = fh.read()
    idlen, cmtype, itype = b[0], b[1], b[2]
    w, h = struct.unpack_from("<HH", b, 12)
    bpp, desc = b[16], b[17]
    if cmtype or itype not in (2, 10) or bpp not in (24, 32):
        raise ValueError(f"{path}: unsupported TGA (type {itype}, {bpp}bpp)")
    n, step = w * h, bpp // 8
    pos = 18 + idlen

    def px(o):
        bl, g, r = b[o], b[o + 1], b[o + 2]
        return (r, g, bl, b[o + 3] if step == 4 else 255)

    out = []
    if itype == 2:
        for i in range(n):
            out.append(px(pos + i * step))
    else:
        while len(out) < n:
            hdr = b[pos]
            pos += 1
            cnt = (hdr & 0x7F) + 1
            if hdr & 0x80:
                out.extend([px(pos)] * cnt)
                pos += step
            else:
                for _ in range(cnt):
                    out.append(px(pos))
                    pos += step
    if not desc & 0x20:                       # bottom-left origin: flip
        out = [p for y in range(h - 1, -1, -1) for p in out[y * w:(y + 1) * w]]
    return w, h, out


def write(path, w, h, pixels, rle=True):
    """32-bit BGRA, bottom-left origin -- the layout EQ's own files use."""
    rows = [pixels[y * w:(y + 1) * w] for y in range(h - 1, -1, -1)]
    data = bytearray(struct.pack("<BBBHHBHHHHBB", 0, 0, 10 if rle else 2,
                                 0, 0, 0, 0, 0, w, h, 32, 0x08))

    def enc(p):
        return bytes((p[2], p[1], p[0], p[3]))

    for row in rows:                           # RLE packets never span rows
        if not rle:
            for p in row:
                data += enc(p)
            continue
        i = 0
        while i < w:
            j = i
            while j + 1 < w and j - i < 127 and row[j + 1] == row[i]:
                j += 1
            if j > i:
                data.append(0x80 | (j - i))
                data += enc(row[i])
                i = j + 1
                continue
            j = i
            while j + 1 < w and j - i < 127 and row[j + 1] != row[j]:
                j += 1
            if j + 1 < w and row[j + 1] == row[j] and j > i:
                j -= 1                         # leave the run's head for a run packet
            data.append(j - i)
            for p in row[i:j + 1]:
                data += enc(p)
            i = j + 1
    with open(path, "wb") as fh:
        fh.write(bytes(data))
