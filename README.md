# Norrlog UI for EverQuest

A dark, flat EverQuest UI skin in the look of the Norrlog parser overlay: a
near-black translucent panel, thin rounded borders, cyan for "you", gold
accents, and bars that fill with a soft gradient.

Every piece of art in the skin is drawn by the build from code: window frames,
title bars, buttons, tabs, gauges, sliders, scrollbars, the main-menu icons and
the mouse cursors. Item, spell and other game icons come from the EverQuest
client's own `uifiles/default`, which the game loads automatically. The skin
ships no image files except the ones this repo generates.

## Install

Download `eq_norrlog_ui-<version>.zip` from
[Releases](../../releases), unzip it into your EverQuest `uifiles` folder (so
you have `uifiles/norrlog/`), then in game:

```
/loadskin norrlog
```

## Build from source

Python 3.9+ with no extra packages.

```
python3 tools/build.py      # -> dist/norrlog/
python3 tools/check.py      # offline sanity checks
./install.sh "/path/to/EverQuest/uifiles"   # symlinks dist/norrlog as uifiles/norrlog
```

## Layout

| Path | What |
|---|---|
| `src/` | Window layout XML: the source of truth. Animations whose frames say `<Texture>NL_DRAW</Texture>` are drawn by the build. |
| `tools/kit.py` | Palette and anti-aliased drawing primitives. |
| `tools/draw.py` | Window chrome: frames, buttons, gauges, sliders, and template-assembled borders. |
| `tools/icons.py` | Main-menu icons, indicators, and other drawn pictures. |
| `tools/cursors.py` | The mouse cursors (black, cyan outline). |
| `tools/build.py` | `src/` → `dist/norrlog/`: draws, packs atlases, repoints frames. |
| `tools/check.py` | Validates a build without an EverQuest install. |
| `data/live_*.txt` | Names (only) of the textures and definitions the live client provides, for `check.py`. |

To change how something looks, edit its drawer in `tools/`. To change where
something sits, edit the XML in `src/`. To add a new drawn piece, set its
frame's texture to `NL_DRAW` with the size you want and give it a drawer in
`icons.py`; the build fails if anything marked `NL_DRAW` has no drawer.

## Releases

GitHub Actions builds and checks every push. Pushing a version tag publishes
a release with the zipped skin. Add the version's section to `CHANGELOG.md`
first; the release notes are taken from it.

```
git tag v1.0.2
git push origin v1.0.2
```

## Based on the EverQuest Legends modern UI

The window layouts come from the "modern" UI that ships with EverQuest
Legends, ported to the live EverQuest client. That covers where things sit
and how windows are put together: the compact player, target, group and pet
windows, the hotbars, the spell gem bar, the buff windows, the chat window, the
inventory and the other window arrangements, along with their sizes, anchors
and which controls each window shows. On top of that the port strips the
Legends-only XML the live client can't parse, restores controls live expects,
and adds a few layout changes of its own (taller exp/AA bars, a thicker
auto-attack outline, thinner borders, and so on).

None of the Legends art is used. Everything you see is either drawn by this
repo's build or comes from the live client's own UI files.

## Built with Claude

Much of this project was written with Claude, Anthropic's AI coding
assistant: the build tools, the drawing code, the layout port and the checks.

## Credits

EverQuest and EverQuest Legends are trademarks of Daybreak Game Company LLC.
The window layout XML is adapted from their UI files. This project is not
affiliated with or endorsed by Daybreak.
