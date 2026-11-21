#!/usr/bin/env bash
# Link (or copy) the built skin into an EverQuest uifiles folder.
#
#   ./install.sh <path to EverQuest/uifiles>          symlink dist/norrlog as "norrlog"
#   COPY=1 ./install.sh <path to EverQuest/uifiles>   copy it instead
#
# EQ_UIFILES can stand in for the argument. In game:  /loadskin norrlog
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
UIFILES="${1:-${EQ_UIFILES:-}}"
SRC="$ROOT/dist/norrlog"
DST="$UIFILES/${SKIN_NAME:-norrlog}"

[ -n "$UIFILES" ] || { echo "usage: $0 <path to EverQuest/uifiles>" >&2; exit 1; }
[ -d "$UIFILES/default" ] || { echo "not an EQ uifiles folder (no default/): $UIFILES" >&2; exit 1; }
[ -d "$SRC" ] || { echo "no build at $SRC -- run: python3 tools/build.py" >&2; exit 1; }

if [ -L "$DST" ]; then
    rm "$DST"
elif [ -e "$DST" ]; then
    echo "ERROR: $DST exists and is not a symlink; move it aside first." >&2
    exit 1
fi

if [ "${COPY:-0}" = "1" ]; then
    cp -r "$SRC" "$DST"
    echo "copied $SRC -> $DST"
else
    ln -s "$SRC" "$DST"
    echo "linked $DST -> $SRC"
fi
echo "in game: /loadskin ${SKIN_NAME:-norrlog}"
