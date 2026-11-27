#!/usr/bin/env python3
"""Lay out the group window as WoW-style unit frames, one row per member.

  python3 tools/group_rows.py [row height]      (default 40)

Rewrites src/EQUI_GroupWindow.xml in place; safe to re-run with a new height.
Row 0 is you (bound to the same data as the player window), rows 1-5 the
other members. Each row is a health bar with the name and HP number inside,
then mana, endurance and pet bars underneath.

EQ positions controls by fixed offsets from a window edge, so rows can't grow
with the window's height; pick the height here instead. Width does stretch.
"""

import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PATH = os.path.join(ROOT, "src", "EQUI_GroupWindow.xml")

HP = (204, 20, 28)             # same red as the player window
MANA = (34, 211, 238)
STAM = (245, 214, 48)
PET = (177, 149, 224)
TEXT = (240, 240, 240)

GAP, POWER, THIN = 3, 4, 3     # space under a row; mana bar; endurance/pet bars
TITLE, BUTTONS, BORDERS = 18, 24, 6


def geometry(row):
    bar = row - GAP - (1 + POWER) - 2 * (1 + THIN)
    if bar < 14:
        sys.exit(f"row height {row} is too small (minimum {row - bar + 14})")
    return bar


def setv(body, tag, val):
    if re.search(r"<%s>[^<]*</%s>" % (tag, tag), body):
        return re.sub(r"<%s>[^<]*</%s>" % (tag, tag), "<%s>%s</%s>" % (tag, val, tag), body, count=1)
    return re.sub(r"(\s*)(</\w+>)\s*$", lambda m: "%s\t<%s>%s</%s>%s%s" % (
        m.group(1), tag, val, tag, m.group(1), m.group(2)), body, count=1)


def anchors(body, top, bottom, left=None, right=None):
    body = setv(body, "TopAnchorOffset", top)
    body = setv(body, "BottomAnchorOffset", bottom)
    if left is not None:
        body = setv(body, "LeftAnchorOffset", left)
    if right is not None:
        body = setv(body, "RightAnchorOffset", right)
    return body


def tint(body, c):
    return re.sub(r"<FillTint>.*?</FillTint>",
                  "<FillTint>\n\t\t\t<R>%d</R>\n\t\t\t<G>%d</G>\n\t\t\t<B>%d</B>\n\t\t</FillTint>" % c,
                  body, count=1, flags=re.S)


def template(body, fill, back):
    inner = "\n\t\t\t<Fill>%s</Fill>" % fill + ("\n\t\t\t<Background>%s</Background>" % back if back else "")
    return re.sub(r"<GaugeDrawTemplate>.*?</GaugeDrawTemplate>",
                  "<GaugeDrawTemplate>%s\n\t\t</GaugeDrawTemplate>" % inner, body, count=1, flags=re.S)


def gauge(item, eqtype, color, fill, back, top, bottom, text=None):
    """A gauge block; text=(x, y) shows the gauge's own text (members' names)."""
    tx, ty = text if text else (0, -50)
    return "\n".join([
        '\t<Gauge item="%s">' % item,
        "\t\t<ScreenID>%s</ScreenID>" % item[3:],
        "\t\t<RelativePosition>true</RelativePosition>",
        "\t\t<TextColor>\n\t\t\t<R>%d</R>\n\t\t\t<G>%d</G>\n\t\t\t<B>%d</B>\n\t\t</TextColor>" % TEXT,
        "\t\t<FillTint>\n\t\t\t<R>%d</R>\n\t\t\t<G>%d</G>\n\t\t\t<B>%d</B>\n\t\t</FillTint>" % color,
        "\t\t<EQType>%d</EQType>" % eqtype,
        "\t\t<GaugeDrawTemplate>\n\t\t\t<Fill>%s</Fill>%s\n\t\t</GaugeDrawTemplate>" % (
            fill, "\n\t\t\t<Background>%s</Background>" % back if back else ""),
        "\t\t<GaugeOffsetY>0</GaugeOffsetY>",
        "\t\t<TextOffsetX>%d</TextOffsetX>" % tx,
        "\t\t<TextOffsetY>%d</TextOffsetY>" % ty,
        "\t\t<AutoStretch>true</AutoStretch>",
        "\t\t<TopAnchorOffset>%d</TopAnchorOffset>" % top,
        "\t\t<BottomAnchorOffset>%d</BottomAnchorOffset>" % bottom,
        "\t\t<LeftAnchorOffset>1</LeftAnchorOffset>",
        "\t\t<RightAnchorOffset>1</RightAnchorOffset>",
        "\t\t<RightAnchorToLeft>false</RightAnchorToLeft>",
        "\t</Gauge>"])


def label(item, eqtype, top, bottom, left, right, align_right=False, font=2):
    return "\n".join([
        '\t<Label item="%s">' % item,
        "\t\t<ScreenID>%s</ScreenID>" % item[3:],
        "\t\t<RelativePosition>true</RelativePosition>",
        "\t\t<Font>%d</Font>" % font,
        "\t\t<TextColor>\n\t\t\t<R>%d</R>\n\t\t\t<G>%d</G>\n\t\t\t<B>%d</B>\n\t\t</TextColor>" % TEXT,
        "\t\t<EQType>%d</EQType>" % eqtype,
        "\t\t<NoWrap>true</NoWrap>",
        "\t\t<AlignRight>%s</AlignRight>" % ("true" if align_right else "false"),
        "\t\t<AutoStretch>true</AutoStretch>",
        "\t\t<TopAnchorOffset>%d</TopAnchorOffset>" % top,
        "\t\t<BottomAnchorOffset>%d</BottomAnchorOffset>" % bottom,
        "\t\t<LeftAnchorOffset>%d</LeftAnchorOffset>" % left,
        "\t\t<RightAnchorOffset>%d</RightAnchorOffset>" % right,
        "\t\t<RightAnchorToLeft>false</RightAnchorToLeft>",
        "\t\t<Style_Tooltip>false</Style_Tooltip>",
        "\t</Label>"])


def anim(name, w, h):
    return "\n".join(['\t<Ui2DAnimation item="%s">' % name, "\t\t<Cycle>true</Cycle>", "\t\t<Frames>",
                      "\t\t\t<Texture>NL_DRAW</Texture>", "\t\t\t<Location>", "\t\t\t\t<X>0</X>",
                      "\t\t\t\t<Y>0</Y>", "\t\t\t</Location>", "\t\t\t<Size>",
                      "\t\t\t\t<CX>%d</CX>" % w, "\t\t\t\t<CY>%d</CY>" % h, "\t\t\t</Size>",
                      "\t\t</Frames>", "\t</Ui2DAnimation>"])


def main(row):
    bar = geometry(row)
    t = open(PATH, encoding="utf-8", newline="").read()
    crlf = "\r\n" in t
    t = t.replace("\r\n", "\n")

    def edit(item, fn):
        nonlocal t
        pat = r'<(\w+) item="%s">.*?</\1>' % re.escape(item)
        if not re.search(pat, t, re.S):
            sys.exit("missing " + item)
        t = re.sub(pat, lambda m: fn(m.group(0)), t, count=1, flags=re.S)

    name_y = (bar - 12) // 2          # font 2 is ~12px tall
    icon_y = (bar - 15) // 2

    def rows(y):
        mana = y + bar + 1
        sta = mana + POWER + 1
        pet = sta + THIN + 1
        return mana, sta, pet

    # Bar art, sized to the bars.
    art = "\n".join(anim(*a) for a in [
        ("A_NLUnitBack", 100, bar), ("A_NLUnitFill", 100, bar), ("A_NLPowerBack", 100, POWER),
        ("A_NLPowerFill", 100, POWER), ("A_NLThinBack", 100, THIN), ("A_NLThinFill", 100, THIN)])
    head = "<!-- WoW-style unit frames (tools/group_rows.py) -->\n"
    t = re.sub(r"<!-- WoW-style unit frames[^>]*-->\n(?:\t<Ui2DAnimation item=\"A_NL\w+\">.*?</Ui2DAnimation>\n?)+",
               "", t, flags=re.S)
    i = t.index("\n", t.index("<Schema")) + 1
    t = t[:i] + head + art + "\n" + t[i:]

    # You: row 0, on the player window's own data.
    mana, sta, pet = rows(0)
    you = "\n".join([
        "<!-- \tYou (tools/group_rows.py) -->",
        gauge("GW_SelfHP", 1, HP, "A_NLUnitFill", "A_NLUnitBack", 0, bar),
        label("GW_SelfName", 1, name_y, name_y + 14, 6, 34),
        label("GW_SelfHPLabel", 19, name_y, name_y + 14, 20, 5, align_right=True),
        gauge("GW_SelfMana", 2, MANA, "A_NLPowerFill", "A_NLPowerBack", mana, mana + POWER),
        gauge("GW_SelfSTA", 3, STAM, "A_NLThinFill", "A_NLThinBack", sta, sta + THIN),
        gauge("GW_SelfPet", 16, PET, "A_NLThinFill", None, pet, pet + THIN),
        "<!-- \tEnd of you -->", ""])
    t = re.sub(r"<!-- \tYou \(tools/group_rows.py\) -->.*?<!-- \tEnd of you -->\n\n?", "", t, flags=re.S)
    i = t.index("<!-- \tGroup Member 1 -->")
    t = t[:i] + you + t[i:]

    # Members 1-5: rows 1-5.
    for n in range(1, 6):
        y = row * n
        mana, sta, pet = rows(y)

        def hp(b, y=y):
            b = anchors(b, y, y + bar, 1, 1)
            b = setv(setv(setv(b, "GaugeOffsetY", 0), "TextOffsetX", 22), "TextOffsetY", name_y)
            return template(tint(b, HP), "A_NLUnitFill", "A_NLUnitBack")
        edit("GW_Gauge%d" % n, hp)
        edit("GW_HPLabel%d" % n, lambda b, y=y: anchors(b, y + name_y, y + name_y + 14, 20, 5))
        edit("GW_ManaGauge%d" % n, lambda b, m=mana: template(
            setv(anchors(b, m, m + POWER, 1, 1), "GaugeOffsetY", 0), "A_NLPowerFill", "A_NLPowerBack"))
        edit("GW_STAGauge%d" % n, lambda b, s=sta: template(
            setv(anchors(b, s, s + THIN, 1, 1), "GaugeOffsetY", 0), "A_NLThinFill", "A_NLThinBack"))
        edit("GW_PetGauge%d" % n, lambda b, p=pet: tint(template(
            setv(anchors(b, p, p + THIN, 1, 1), "GaugeOffsetY", 0), "A_NLThinFill", None), PET))
        for item, l, r in (("GW_GroupRoleMarkNPC", 77, 62), ("GW_GroupRoleTank", 61, 46),
                           ("GW_GroupRoleAssist", 45, 30)):
            edit("%s%d" % (item, n), lambda b, y=y, l=l, r=r: anchors(b, y + icon_y, y + icon_y + 15, l, r))
        edit("GW_AggroPctPlayer%d" % n, lambda b, y=y: anchors(b, y + name_y + 1, y + name_y + 13, 4, 4))

    # The window: six rows, the buttons, and the self row's pieces.
    height = TITLE + 6 * row + BUTTONS + BORDERS

    def window(b):
        b = re.sub(r"<Size>\s*<CX>(\d+)</CX>\s*<CY>\d+</CY>",
                   lambda m: "<Size>\n\t\t\t<CX>%s</CX>\n\t\t\t<CY>%d</CY>" % (m.group(1), height), b, count=1)
        b = re.sub(r"\s*<Pieces>GW_Self\w+</Pieces>", "", b)
        pieces = "".join("\n\t\t<Pieces>%s</Pieces>" % p for p in
                         ("GW_SelfHP", "GW_SelfName", "GW_SelfHPLabel", "GW_SelfMana", "GW_SelfSTA",
                          "GW_SelfPet"))
        return b.replace("\n\t\t<Pieces>", pieces + "\n\t\t<Pieces>", 1)
    edit("GroupWindow", window)

    if crlf:
        t = t.replace("\n", "\r\n")
    open(PATH, "w", encoding="utf-8", newline="").write(t)
    print(f"group window: 6 rows of {row}px (health bar {bar}px), window {height}px tall")


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 40)
