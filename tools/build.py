#!/usr/bin/env python3
"""Build the Norrlog skin from src/ into dist/norrlog/.

  python3 tools/build.py [out dir]

src/ holds the window layouts. Animations whose frames say
<Texture>NL_DRAW</Texture> are drawn here (see draw.py / icons.py), packed
into nl_chromeNN.tga atlases, and the frames repointed at their cells. The
window backgrounds, scrollbar gutters and cursors are drawn too. Everything
else in the skin draws from textures the live client already ships in
uifiles/default, which the game falls back to on its own -- so the output
contains only XML and art this repo generates.
"""

import os
import re
import shutil
import sys

import cursors
import tga
from draw import (ANIM_RE, FRAME_RE, TEXTURE_RE, BORDER_SIZES, classify, template_cuts,
                  PANEL)
from kit import Canvas, hline, vline, wash, SCRIM

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MARK = "NL_DRAW"
PAGE = 512


def read(p):
    return open(p, encoding="utf-8", errors="replace", newline="").read()


def write(p, t):
    open(p, "w", encoding="utf-8", newline="").write(t)


def flats():
    """File name -> Canvas for the flat textures the templates name."""
    vg, hg = Canvas(16, 16), Canvas(16, 16)
    for x in range(6, 10):
        vline(vg, x, 0, 16, wash(0.10), 0.8)
    for y in range(6, 10):
        hline(hg, 0, y, 16, wash(0.10), 0.8)
    return {
        "nl_panel.tga": Canvas(256, 256, PANEL),
        "nl_inner.tga": Canvas(256, 256, SCRIM + (235,)),
        "nl_shade.tga": Canvas(256, 256, (0, 0, 0, 163)),
        # Completed achievement rows: green where live's are deep blue.
        "nl_done.tga": Canvas(32, 32, (20, 72, 36, 255)),
        # notes and books: the client draws their text black, so give it paper
        "nl_paper.tga": Canvas(32, 32, (226, 222, 210, 255)),
        # behind the map: map files are coloured for a black background
        "nl_black.tga": Canvas(32, 32, (0, 0, 0, 255)),
        "nl_vgutter.tga": vg,
        "nl_hgutter.tga": hg,
    }


def marked_anims(out):
    """name -> (file, [(w, h) per frame]) for every animation to draw, plus
    the first-frame size of every animation (template layout needs both)."""
    todo, sizes = {}, {}
    for f in sorted(os.listdir(out)):
        if not f.lower().endswith(".xml"):
            continue
        t = re.sub(r"<!--.*?-->", "", read(os.path.join(out, f)), flags=re.S)
        for name, body in ANIM_RE.findall(t):
            frames = FRAME_RE.findall(body)
            if frames:
                sizes.setdefault(name, (int(frames[0][3]), int(frames[0][4])))
            if any(tx == MARK for tx, *_ in frames):
                todo.setdefault(name, (f, [(int(w), int(h)) for _, _, _, w, h in frames]))
    return todo, sizes


def declare(text, files):
    """Add a <TextureInfo> for each generated texture (the client cuts frames
    by the declared size, and refuses an undeclared texture outright)."""
    nl = "\r\n" if "\r\n" in text else "\n"
    blocks = []
    for name, (w, h) in sorted(files.items()):
        blocks.append(nl.join(['\t<TextureInfo item="%s">' % name, "\t\t<Size>",
                               "\t\t\t<CX>%d</CX>" % w, "\t\t\t<CY>%d</CY>" % h,
                               "\t\t</Size>", "\t</TextureInfo>"]))
    i = text.index("<TextureInfo") if "<TextureInfo" in text else text.index("<Ui2DAnimation")
    i = text.rfind(nl, 0, i) + len(nl)
    return text[:i] + nl.join(blocks) + nl + text[i:]


def main(out):
    src = os.path.join(ROOT, "src")
    shutil.rmtree(out, ignore_errors=True)
    os.makedirs(out)
    for f in os.listdir(src):
        if f.lower().endswith(".xml"):
            shutil.copyfile(os.path.join(src, f), os.path.join(out, f))

    # 1. Draw every marked animation.
    todo, sizes = marked_anims(out)
    cuts = template_cuts(read(os.path.join(out, "EQUI_Templates.xml")), sizes)
    pieces, missing = {}, []
    for name, (fn, frames) in sorted(todo.items()):
        base = name[2:] if name.startswith("A_") else name
        # Completed-achievement titles have their own (green) picture rather
        # than the generic cut from the title template.
        if name in cuts and not base.startswith("Achievement_WindowTitleCompleted"):
            how = lambda w, h, c=cuts[name]: c
        else:
            how = classify(base)
        if not any(w and h for w, h in frames):
            how = lambda w, h: None
        if how is None or how == "keep":
            missing.append(name)
            continue
        pieces[name] = (fn, [how(w, h) if w and h else None for w, h in frames])
    if missing:
        sys.exit("no drawing for: " + ", ".join(missing))

    # 2. Pack the distinct pieces into atlases.
    uniq, where = {}, {}
    for _, cvs in pieces.values():
        for cv in cvs:
            if cv is not None:
                uniq.setdefault((cv.w, cv.h, tuple(cv.px)), cv)
    # Each piece sits in a slot one pixel bigger all round, the border copied
    # from the piece's own edge. The client filters when it stretches a piece
    # (a 1px-wide title middle across a whole row), and without the copy it
    # blends in whatever piece happens to be packed next door.
    pages, cur, x, y, shelf = [], None, 0, 0, 0
    for key, cv in sorted(uniq.items(), key=lambda kv: (-kv[1].h, -kv[1].w, kv[0][2])):
        sw, sh = cv.w + 2, cv.h + 2
        if cur is None or x + sw > PAGE:
            x, y, shelf = 0, y + shelf if cur is not None else 0, 0
        if cur is None or y + sh > PAGE:
            cur = Canvas(PAGE, PAGE)
            pages.append(cur)
            x, y, shelf = 0, 0, 0
        for yy in range(sh):
            for xx in range(sw):
                sx = min(max(xx - 1, 0), cv.w - 1)
                sy = min(max(yy - 1, 0), cv.h - 1)
                cur.put(x + xx, y + yy, cv.get(sx, sy))
        where[key] = ("nl_chrome%02d.tga" % len(pages), x + 1, y + 1)
        x += sw
        shelf = max(shelf, sh)
    generated = {}
    for i, pg in enumerate(pages, 1):
        nm = "nl_chrome%02d.tga" % i
        pg.save(os.path.join(out, nm))
        generated[nm] = (PAGE, PAGE)
    blank = ("nl_chrome01.tga", 0, 0)     # 0x0 frames: draw nothing

    # 3. Repoint the frames.
    by_file = {}
    for name, (fn, cvs) in pieces.items():
        by_file.setdefault(fn, []).append(name)
    for fn, names in by_file.items():
        p = os.path.join(out, fn)
        txt = read(p)
        for name in names:
            cvs = pieces[name][1]

            def reframe(m, cvs=cvs):
                it = iter(cvs)

                def one(fm):
                    cv = next(it)
                    tex, fx, fy = where[(cv.w, cv.h, tuple(cv.px))] if cv else blank
                    f = TEXTURE_RE.sub(lambda q: q.group(1) + tex + q.group(3), fm.group(0), count=1)
                    return re.sub(r"<X>-?\d+</X>(\s*)<Y>-?\d+</Y>",
                                  lambda q: "<X>%d</X>%s<Y>%d</Y>" % (fx, q.group(1), fy), f, count=1)
                return FRAME_RE.sub(one, m.group(0))
            txt = re.sub(r'<Ui2DAnimation\s+item\s*=\s*"%s"\s*>.*?</Ui2DAnimation>' % re.escape(name),
                         reframe, txt, count=1, flags=re.S)
        write(p, txt)

    # 4. Flats, cursors, declarations.
    for nm, cv in flats().items():
        cv.save(os.path.join(out, nm))
        generated[nm] = (cv.w, cv.h)
    curs = cursors.build(out)
    p = os.path.join(out, "EQUI_Animations.xml")
    write(p, declare(read(p), generated))

    print(f"norrlog: drew {sum(len([c for c in v[1] if c]) for v in pieces.values())} frames "
          f"({len(uniq)} distinct, {len(cuts)} cut from window templates) into "
          f"{len(pages)} atlas(es); {len(generated) - len(pages)} flats; {len(curs)} cursors -> {out}")


if __name__ == "__main__":
    main(os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "dist", "norrlog")))
