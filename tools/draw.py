"""Every piece of the skin's art, drawn from shapes in Norrlog's look.

classify(name) maps an animation name to a drawing function f(w, h) -> Canvas;
template_cuts() draws each window template whole and cuts its border pieces
from it, so corners, edges and title bars always meet.
"""

import re

from kit import (Canvas, rrect, hline, vline, gradient_h, chevron, cross, plus,
                 polyline, polygon, mix, wash, SCRIM, TEXT, DIM, YOU, ACCENT,
                 ENEMY, PET, HEAL, BORDER, ROW, TITLE, PANEL_ALPHA, BUTTON, GLYPH,
                 _stroke)
from icons import extra_art

ANIM_RE = re.compile(r'<Ui2DAnimation\s+item\s*=\s*"([^"]+)"\s*>(.*?)</Ui2DAnimation>', re.S)
FRAME_RE = re.compile(
    r"<Texture>([^<]+)</Texture>\s*<Location>\s*<X>(-?\d+)</X>\s*<Y>(-?\d+)</Y>\s*</Location>"
    r"\s*<Size>\s*<CX>(\d+)</CX>\s*<CY>(\d+)</CY>\s*</Size>", re.S)
TEXTURE_RE = re.compile(r"(<Texture>)([^<]+)(</Texture>)")

PANEL = SCRIM + (PANEL_ALPHA,)
HP_RED = (204, 20, 28)          # Norrlog's enemy pink, and a light red, read washed out as a bar


# --- naming -----------------------------------------------------------------
STATE_RE = re.compile(r"(PressedFlyby|PressedDisabled|NormalDisabled|Normal|Flyby|"
                      r"Pressed|Disabled|Decal)")
SLOT_RE = re.compile(r"(TopLeft|TopRight|BottomLeft|BottomRight|LeftTop|LeftBottom|"
                     r"RightTop|RightBottom|Top|Bottom|Left|Right|Middle)$")


def state_of(base):
    m = re.fullmatch(r"Chat(Close|Min|Max)([HP]?)", base)
    if m:
        return {"": "Normal", "H": "Flyby", "P": "Pressed"}[m.group(2)]
    found = STATE_RE.findall(base)
    st = found[-1] if found else "Normal"
    return {"NormalDisabled": "Disabled", "Decal": "Normal"}.get(st, st)


def slot_of(base):
    """'RoundedFrameLeftBottomTransWithArrow' -> 'LeftBottom'."""
    core = re.sub(r"(Trans|Tooltip|WithArrow|NoArrow|Black)", "", base)
    core = core.replace("WithTitle", "")
    m = SLOT_RE.search(core)
    return m.group(1) if m else "Middle"


# --- drawing ----------------------------------------------------------------
_masters = {}


def frame_master(style, with_title=False):
    """A large drawn panel that frame pieces are cut from, so corners, edges
    and fills always meet."""
    key = (style, with_title)
    if key in _masters:
        return _masters[key]
    W = H = 160
    cv = Canvas(W, H)
    if style == "panel":
        top = -8 if with_title else 0
        rrect(cv, 0, top, W, H - top, 6, fill=PANEL, border=BORDER)
        if with_title:
            # The title strip is lifted a touch and closed with a divider.
            for y in range(0, 17):
                hline(cv, 1, y, W - 2, TITLE, 0.9)
            hline(cv, 1, 17, W - 2, BORDER)
            # Restore the outer top rim and rounded top corners.
            rim = Canvas(W, H)
            rrect(rim, 0, 0, W, H, 6, border=BORDER)
            for x in range(W):
                for y in range(0, 7):
                    c = rim.get(x, y)
                    if c[3]:
                        cv.blend(x, y, c[:3], c[3] / 255)
            # Clear outside the rounded top corners.
            mask = Canvas(W, H)
            rrect(mask, 0, 0, W, H, 6, fill=(255, 255, 255))
            for y in range(0, 7):
                for x in list(range(0, 7)) + list(range(W - 7, W)):
                    a = mask.get(x, y)[3] / 255
                    r, g, b, ca = cv.get(x, y)
                    cv.put(x, y, (r, g, b, round(ca * a)))
    elif style == "tooltip":
        rrect(cv, 0, 0, W, H, 4, fill=SCRIM + (235,), border=wash(0.16))
    elif style == "inner":
        rrect(cv, 0, 0, W, H, 3, border=BORDER)
    elif style == "tab":
        rrect(cv, 0, 0, W, H, 3, fill=SCRIM + (70,), border=BORDER)
    elif style == "highlight":
        rrect(cv, 0, 0, W, H, 2, border=mix(SCRIM, YOU, 0.85))
    _masters[key] = cv
    return cv


def cut(master, slot, w, h):
    W, H = master.w, master.h
    cx, cy = (W - w) // 2, (H - h) // 2
    x = {"TopLeft": 0, "Left": 0, "LeftTop": 0, "LeftBottom": 0, "BottomLeft": 0,
         "TopRight": W - w, "Right": W - w, "RightTop": W - w, "RightBottom": W - w,
         "BottomRight": W - w}.get(slot, cx)
    y = {"TopLeft": 0, "Top": 0, "TopRight": 0, "LeftTop": 0, "RightTop": 0,
         "BottomLeft": H - h, "Bottom": H - h, "BottomRight": H - h,
         "LeftBottom": H - h, "RightBottom": H - h}.get(slot, cy)
    return master.crop(x, y, w, h)


def title_piece(base, w, h):
    """Title strip: lifted wash with a divider along its bottom edge."""
    cv = Canvas(w, h)
    for y in range(h - 1):
        hline(cv, 0, y, w, PANEL)
        hline(cv, 0, y, w, TITLE, 0.9)
    hline(cv, 0, h - 1, w, BORDER)
    return cv


def button_bg(w, h, state, r=None, always=True):
    cv = Canvas(w, h)
    if state == "PressedDisabled":
        state = "Disabled"
    if always or state != "Normal":
        st = BUTTON[state]
        rrect(cv, 0, 0, w, h, r if r is not None else min(4, h / 3),
              fill=st["fill"], border=st["border"])
    return cv


def glyph_button(base, w, h, state, glyph, bg=True):
    cv = button_bg(w, h, state, always=bg) if bg is not None else Canvas(w, h)
    if state == "PressedDisabled":
        state = "Disabled"
    c = GLYPH[state]
    s = max(4, min(w, h) * 0.45)
    cx, cy = w / 2, h / 2
    kind, *arg = glyph
    if kind == "chevron":
        chevron(cv, cx, cy, s, arg[0], c, thick=1.5)
    elif kind == "cross":
        cross(cv, cx, cy, s * 0.8, c, thick=1.4)
    elif kind == "minus":
        plus(cv, cx, cy, s, c, thick=1.5, vertical=False)
    elif kind == "plus":
        plus(cv, cx, cy, s, c, thick=1.5)
    elif kind == "box":
        q = s * 0.45
        polyline(cv, cx, cy, [(-q, -q), (q, -q), (q, q), (-q, q), (-q, -q)], c, 1.2, s)
    elif kind == "qmark":
        q = s * 0.4
        polyline(cv, cx, cy, [(-q, -q * 0.9), (-q * 0.4, -q * 1.4), (q * 0.4, -q * 1.4),
                              (q, -q * 0.8), (q * 0.5, -q * 0.1), (0, q * 0.3), (0, q * 0.6)],
                 c, 1.3, s * 2)
        rrect(cv, cx - 0.9, cy + q * 1.05, 1.8, 1.8, 0.9, fill=c)
    elif kind == "tile":
        rrect(cv, 1, 1, w - 2, h - 2, 1, fill=c)
    return cv


def checkbox(w, h, state):
    cv = Canvas(w, h)
    on = state.startswith("Pressed")
    off = "Disabled" in state
    s = min(w, h, 14)
    x, y = (w - s) / 2, (h - s) / 2
    if on:
        rrect(cv, x, y, s, s, 3, fill=mix(SCRIM, YOU, 0.30 if not off else 0.12),
              border=mix(SCRIM, YOU, 0.9 if not off else 0.35))
        c = TEXT if not off else wash(0.35)
        polyline(cv, x + s / 2, y + s / 2,
                 [(-s * 0.26, 0), (-s * 0.06, s * 0.2), (s * 0.28, -s * 0.22)], c, 1.6, s)
    else:
        rrect(cv, x, y, s, s, 3, fill=wash(0.04 if off else 0.08),
              border=wash(0.10 if off else 0.30))
    return cv


def radio(w, h, state):
    cv = Canvas(w, h)
    on = state.startswith("Pressed")
    off = "Disabled" in state
    s = min(w, h, 14)
    x, y = (w - s) / 2, (h - s) / 2
    rrect(cv, x, y, s, s, s / 2, fill=wash(0.04 if off else 0.08),
          border=(mix(SCRIM, YOU, 0.9) if on and not off else wash(0.10 if off else 0.30)))
    if on:
        d = s * 0.45
        rrect(cv, x + (s - d) / 2, y + (s - d) / 2, d, d, d / 2,
              fill=YOU if not off else wash(0.35))
    return cv


def well(w, h, r=4, a=150):
    cv = Canvas(w, h)
    rrect(cv, 0, 0, w, h, min(r, w / 4, h / 4), fill=SCRIM + (a,), border=BORDER)
    return cv


def gem_wide(w, h, filled):
    cv = Canvas(w, h)
    if filled:
        rrect(cv, 0, 0, w, h, 4, fill=SCRIM + (150,), border=BORDER)
        rrect(cv, 1, 1, h - 2, h - 2, 3, border=wash(0.20))
        rrect(cv, h + 1, 2, w - h - 3, h - 4, 3, fill=wash(0.06))
    else:
        rrect(cv, 0, 0, w, h, 4, border=wash(0.20))
    return cv


def slider_thumb(w, h, state):
    """Knob plus the unfilled track to its right (the client draws this from
    the value onwards, over the filled background)."""
    cv = Canvas(w, h)
    t = 6
    ty = (h - t) // 2
    rrect(cv, 0, ty, w, t, 3, fill=wash(0.10))
    k = min(12, w)
    st = BUTTON.get(state, BUTTON["Normal"])
    knob = {"Normal": wash(0.55), "Flyby": TEXT, "Pressed": YOU,
            "PressedFlyby": YOU, "Disabled": wash(0.25)}.get(state, wash(0.55))
    rrect(cv, 0, 1, k, h - 2, 4, fill=knob, border=st["border"])
    return cv


def classify(base):
    """Return a drawing function f(w, h) -> Canvas for chrome, else None."""
    st = state_of(base)

    extra = extra_art(base, st)
    if extra is not None:
        return extra

    # Combat ability slots are drawn the same as hotbar slots.
    m = re.fullmatch(r"(?:Hot|Combat)Button(\d+)(Normal|Flyby|Pressed|PressedFlyby|Disabled)?", base)
    if m:
        return lambda w, h: hot_button(int(m.group(1)), w, h, st)

    # The transparent window styles (target, pet) are meant to be invisible:
    # keep their pieces' sizes, draw nothing.
    if "Trans" in base and re.search(r"Frame|Title", base):
        return lambda w, h: Canvas(w, h)

    # Title strips.
    if re.match(r"(LeftTitlePiece|MiddleTitlePiece|RightTitlePiece|StretchyTitlePiece|"
                r"WindowTitle|RoundedFrameTitle|ChatWindowTitle|Filigree\d?Title|"
                r"FiligreeFrameTitle|Achievement_WindowTitle)", base):
        return lambda w, h: title_piece(base, w, h)

    # Frames cut from a master panel.
    if re.search(r"Frame|Filigree|Filgree|HighlightThin|^Tab(Left|Right)$|^RoundedTab", base):
        if base.startswith("HighlightThin"):
            style = "highlight"
        elif base.startswith(("InnerFrame", "ChatInnerFrame")):
            style = "inner"
        elif base.startswith(("TabFrame", "Tab", "RoundedTab")):
            style = "tab"
        elif "Tooltip" in base:
            style = "tooltip"
        else:
            style = "panel"
        titled = "WithTitle" in base
        slot = slot_of(base)
        if base in ("TabLeft", "RoundedTabLeft"):
            slot = "TopLeft"
        if base in ("TabRight", "RoundedTabRight"):
            slot = "TopRight"
        return lambda w, h: cut(frame_master(style, titled), slot, w, h)

    # Glyph buttons.
    glyphs = [
        (r"(CloseBtn|ChatClose)", ("cross",), True),
        (r"(MinimizeBtn|ChatMin)", ("minus",), True),
        (r"(MaximizeBtn|ChatMax)", ("box",), True),
        (r"(QMarkBtn|ChatQMarkBtn)", ("qmark",), True),
        (r"TileBtn", ("tile",), True),
        (r"(MinusBtn|ZoomOutButton)", ("minus",), True),
        (r"(PlusBtn|ZoomInButton)", ("plus",), True),
        (r"(VSBUp|PanUpButton|RotateUpButton)", ("chevron", "up"), True),
        (r"(VSBDown|PanDownButton|RotateDownButton)", ("chevron", "down"), True),
        (r"(HSBLeft|PanLeftButton|RotateLeftButton|LeftArrowBtn|SBW_LeftSplBkBtn)",
         ("chevron", "left"), True),
        (r"(HSBRight|PanRightButton|RotateRightButton|RightArrowBtn|SBW_RightSplBkBtn)",
         ("chevron", "right"), True),
        (r"CascadeSubmenuIndicator", ("chevron", "right"), None),
    ]
    for pat, g, bg in glyphs:
        if re.match(pat, base):
            small = bg and base.startswith(("CloseBtn", "MinimizeBtn", "MaximizeBtn",
                                             "QMarkBtn", "TileBtn", "Chat"))
            if g[0] == "tile":
                return lambda w, h: glyph_button(base, w, h, st, g, bg=None)
            return lambda w, h: glyph_button(base, w, h, st, g,
                                             bg=(False if small else True) if bg else None)
    if base == "ChatBlank":
        return lambda w, h: Canvas(w, h)

    # Scrollbar thumbs: a slim pill.
    if re.match(r"(VSB|HSB)Thumb", base):
        horiz = base.startswith("HSB")
        slot = slot_of(base)

        def thumb(w, h):
            M = Canvas(12 if not horiz else 60, 60 if not horiz else 12)
            if horiz:
                rrect(M, 0, 2, 60, 8, 4, fill=wash(0.30))
            else:
                rrect(M, 2, 0, 8, 60, 4, fill=wash(0.30))
            return cut(M, slot, w, h)
        return thumb

    # Text buttons (labels come from the XML, not the art).
    if re.match(r"(Btn|BigBtn|SmallBtn|SquareBtn|BtnPersonalLoot)", base):
        return lambda w, h: button_bg(w, h, st)
    if base.startswith("ListHeader"):
        def header(w, h):
            cv = Canvas(w, h)
            for y in range(h - 1):
                hline(cv, 0, y, w, wash({"Flyby": 0.10, "Pressed": 0.14}.get(st, 0.06)))
            hline(cv, 0, h - 1, w, BORDER)
            return cv
        return header

    if base.startswith("CheckBox"):
        return lambda w, h: checkbox(w, h, st)
    if base.startswith("RadioBtn"):
        return lambda w, h: radio(w, h, st)

    if base.startswith("RecessedBox"):
        return lambda w, h: well(w, h)
    if base in ("SpellGemHolder", "SpellGemHolder_small"):
        return lambda w, h: (lambda cv: (rrect(cv, 0, 0, w, h, 6, border=wash(0.22)), cv)[1])(Canvas(w, h))
    if base in ("SpellGemBackground", "SpellGemBackground_small"):
        return lambda w, h: well(w, h, r=6, a=170)
    if base.startswith("SpellGemHolder_wide"):
        return lambda w, h: gem_wide(w, h, False)
    if base.startswith("SpellGemBackground_wide"):
        return lambda w, h: gem_wide(w, h, base.endswith("filled"))

    if base.startswith("Divider") or base == "CascadeMenuSeparator":
        def divider(w, h):
            cv = Canvas(w, h)
            hline(cv, 0, h // 2, w, BORDER)
            return cv
        return divider

    # Gauges: dark track, a white fill that fades right (the XML tints it).
    if base.startswith("GaugeBackground"):
        return lambda w, h: bar_track(w, h, SCRIM + (190,), wash(0.08))
    if base.startswith("GaugeFill"):
        return bar_fill
    if base.startswith("GaugeLines"):
        return lambda w, h: Canvas(w, h)

    # Sliders.
    if base == "SliderBackground":
        def sbg(w, h):
            cv = Canvas(w, h)
            t = 6
            gradient_h(cv, 0, (h - t) // 2, w, t, YOU, 0.85, 0.45, r=3)
            return cv
        return sbg
    if base.startswith("SliderThumb"):
        return lambda w, h: slider_thumb(w, h, st)
    if base.startswith("SliderEndCapRight"):
        def cap(w, h):
            cv = Canvas(w, h)
            rrect(cv, -6, (h - 6) // 2, w + 6, 6, 3, fill=wash(0.10))
            return cv
        return cap

    return None



# --- window templates ---------------------------------------------------------
# Frame pieces only look right if each is cut from where it really sits in an
# assembled window: LeftTop sits under TopLeft, the title bar starts inside the
# left border, and so on. So lay every template out as one virtual window,
# using its real piece sizes, draw that window whole, and cut each piece from
# its own position.
TEMPLATE_ORDER = ["WDT_Rounded", "WDT_RoundedNoTitle", "WDT_Def", "WDT_Inner",
                  "WDT_InnerSolid", "FT_DefTabBorder", "FT_DefPageBorder"]

# Thinner window borders: 3px bands with matching 3px corners (the client
# takes each border's thickness from its pieces, so corners can't be taller
# than the edge beside them without leaving a gap).
THIN = 3
BORDER_SIZES = {}
for _n, (_w, _h) in {
        "TopLeft": (THIN, THIN), "TopRight": (THIN, THIN), "Top": (4, THIN),
        "LeftTop": (THIN, 6), "Left": (THIN, 4), "LeftBottom": (THIN, 4),
        "RightTop": (THIN, 8), "Right": (THIN, 4), "RightBottom": (THIN, 6),
        "BottomLeft": (THIN, THIN), "BottomRight": (THIN, THIN), "Bottom": (4, THIN)}.items():
    BORDER_SIZES["A_RoundedFrame" + _n] = (_w, _h)
BORDER_SIZES["A_RoundedFrameWithTitleLeftTop"] = (THIN, 16)
BORDER_SIZES["A_RoundedFrameWithTitleRightTop"] = (THIN, 16)


def template_style(name):
    if "Tooltip" in name:
        return "tooltip", 4
    if "Highlight" in name:
        return "highlight", 2
    if "Inner" in name:
        return "inner", 2
    if name.startswith("FT_") and "Rounded" not in name:
        return "tab", 3
    if name.startswith("WDT_Rounded") or name.startswith("FT_Rounded"):
        return "panel", THIN
    return "panel", 4


def master_window(W, H, style, r, top, title, bl, br):
    """The whole window, drawn once. title = (y, h, full_width) or None."""
    cv = Canvas(W, H)
    y0 = top if top <= 1 and title else 0
    if style == "panel":
        rrect(cv, 0, y0, W, H - y0, r, fill=PANEL, border=BORDER)
    elif style == "tooltip":
        rrect(cv, 0, y0, W, H - y0, r, fill=SCRIM + (235,), border=wash(0.16))
    elif style == "inner":
        rrect(cv, 0, y0, W, H - y0, r, border=BORDER)
    elif style == "tab":
        rrect(cv, 0, y0, W, H - y0, r, border=wash(0.20))
    elif style == "highlight":
        rrect(cv, 0, y0, W, H - y0, r, border=mix(SCRIM, YOU, 0.85))
    if title and style == "panel":
        ty, th, full = title
        x0, x1 = (1, W - 1) if full else (bl, W - br)
        mask = Canvas(W, H)
        rrect(mask, 1, y0 + 1, W - 2, H - y0 - 2, max(0, r - 1), fill=(255, 255, 255))
        for y in range(ty, ty + th - 1):
            for x in range(x0, x1):
                cv.blend(x, y, TITLE, 0.9 * mask.get(x, y)[3] / 255)
        for x in range(x0, x1):
            cv.blend(x, ty + th - 1, BORDER, mask.get(x, ty + th - 1)[3] / 255)
    return cv


def template_cuts(templates_xml, sizes):
    """anim name -> Canvas for every frame piece a template uses."""
    t = templates_xml
    t = re.sub(r"<!--.*?-->", "", t, flags=re.S)
    temps = []
    for n, b in re.findall(r'<WindowDrawTemplate\s+item\s*=\s*"([^"]+)"\s*>(.*?)</WindowDrawTemplate>',
                           t, re.S):
        border = re.search(r"<Border>(.*?)</Border>", b, re.S)
        title = re.search(r"<Titlebar>(.*?)</Titlebar>", b, re.S)
        temps.append((n, dict(re.findall(r"<(\w+)>(A_\w+)</\1>", border.group(1))) if border else {},
                      dict(re.findall(r"<(\w+)>(A_\w+)</\1>", title.group(1))) if title else {}))
    for n, b in re.findall(r'<FrameTemplate\s+item\s*=\s*"([^"]+)"\s*>(.*?)</FrameTemplate>', t, re.S):
        temps.append((n, dict(re.findall(r"<(\w+)>(A_\w+)</\1>", b)), {}))
    rank = {n: i for i, n in enumerate(TEMPLATE_ORDER)}
    temps.sort(key=lambda x: rank.get(x[0], len(rank)))

    cuts = {}
    W, H = 240, 200
    for name, border, titlebar in temps:
        if not border or name.startswith("Header_"):
            continue
        if any(a.startswith("A_ChatBlank") for a in border.values()):
            continue
        if "Transparent" in name or name == "FT_DefPageBorderHighlight":
            continue
        sz = {k: sizes.get(a, (0, 0)) for k, a in border.items()}
        w = lambda k: sz.get(k, (0, 0))[0]
        h = lambda k: sz.get(k, (0, 0))[1]
        pos = {
            "TopLeft": (0, 0), "Top": ((W - w("Top")) // 2, 0), "TopRight": (W - w("TopRight"), 0),
            "LeftTop": (0, h("TopLeft")), "Left": (0, (H - h("Left")) // 2),
            "LeftBottom": (0, H - h("BottomLeft") - h("LeftBottom")),
            "RightTop": (W - w("RightTop"), h("TopRight")),
            "Right": (W - w("Right"), (H - h("Right")) // 2),
            "RightBottom": (W - w("RightBottom"), H - h("BottomRight") - h("RightBottom")),
            "BottomLeft": (0, H - h("BottomLeft")), "Bottom": ((W - w("Bottom")) // 2, H - h("Bottom")),
            "BottomRight": (W - w("BottomRight"), H - h("BottomRight")),
        }
        top = h("Top") or h("TopLeft")
        bl = max(w("LeftTop"), w("Left"))
        br = max(w("RightTop"), w("Right"))
        tsz = {k: sizes.get(a, (0, 0)) for k, a in titlebar.items()}
        th = max([v[1] for v in tsz.values()] or [0])
        title = None
        if th and (name.startswith("WDT_") and "Inner" not in name and "Highlight" not in name):
            title = (top, th, h("LeftTop") == th)
        style, r = template_style(name)
        M = master_window(W, H, style, r, top, title, bl, br)
        for k, a in border.items():
            if a in cuts or k not in pos or not all(sizes.get(a, (0, 0))):
                continue
            x, y = pos[k]
            cuts[a] = M.crop(x, y, *sizes[a])
        if title:
            tpos = {"Left": (bl, top), "Middle": ((W - tsz.get("Middle", (0, 0))[0]) // 2, top),
                    "Right": (W - br - tsz.get("Right", (0, 0))[0], top)}
            for k, a in titlebar.items():
                if a in cuts or k not in tpos or not all(sizes.get(a, (0, 0))):
                    continue
                cuts[a] = M.crop(*tpos[k], *sizes[a])
    return cuts


# Hot button slot numbers: thin seven-segment strokes, dim, like Norrlog's
# secondary text.
SEGS = {"0": "abcdef", "1": "bc", "2": "abged", "3": "abgcd", "4": "fgbc", "5": "afgcd",
        "6": "afgedc", "7": "abc", "8": "abcdefg", "9": "abcdfg"}


def digits(cv, cx, cy, text, hgt, c, thick=1.4):
    w = hgt * 0.5
    gap = w * 0.5
    total = len(text) * w + (len(text) - 1) * gap
    x = cx - total / 2
    for ch in text:
        p = {"a": ((0, 0), (w, 0)), "b": ((w, 0), (w, hgt / 2)), "c": ((w, hgt / 2), (w, hgt)),
             "d": ((0, hgt), (w, hgt)), "e": ((0, hgt / 2), (0, hgt)), "f": ((0, 0), (0, hgt / 2)),
             "g": ((0, hgt / 2), (w, hgt / 2))}
        segs = [p[s] for s in SEGS[ch]]
        segs = [((ax - w / 2, ay - hgt / 2), (bx - w / 2, by - hgt / 2)) for (ax, ay), (bx, by) in segs]
        _stroke(cv, x + w / 2, cy, segs, c, thick, hgt * 1.2)
        x += w + gap


def hot_button(n, w, h, state):
    """Empty hotbar slot: a quiet well in the panel's own colours. (The
    client draws empty slots with the Pressed art, so no state may go cyan.)"""
    cv = Canvas(w, h)
    edge = {"Flyby": wash(0.30), "PressedFlyby": wash(0.30), "Disabled": wash(0.08)}.get(state, wash(0.16))
    rrect(cv, 0, 0, w, h, 5, fill=SCRIM + (120,), border=edge)
    return cv


# EQ stretches gauge art sideways to the gauge's width (several times over), so
# anything that varies across the art -- rounded ends, a side border -- smears.
# Bars are therefore uniform across apart from a smooth shade, and edged only
# on top and bottom, which are drawn at their real height.
def bar_fill(w, h):
    """Gauge fill: opaque, so the scrim never thins the tint; darkens toward
    the right, keeping Norrlog's gradient."""
    cv = Canvas(w, h, (255, 255, 255, 255))
    gradient_h(cv, 0, 0, w, h, (0, 0, 0), 0.0, 0.22)
    return cv


def bar_track(w, h, fill, edge):
    cv = Canvas(w, h, fill)
    if h >= 6:
        hline(cv, 0, 0, w, edge)
        hline(cv, 0, h - 1, w, edge)
    return cv
