"""Refresh data/live_defs.txt from the live client's uifiles/default.

Run after a client patch so check.py knows the names the patch added:

    python3 tools/refresh_live.py "<EverQuest>/uifiles/default"

It also reports any texture in data/live_textures.txt that live no longer
has. Only names are written; none of EverQuest's files are copied.
"""

import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def main(live):
    files = {f.lower() for f in os.listdir(live)}
    defs = set()
    for f in os.listdir(live):
        if f.lower().endswith(".xml"):
            with open(os.path.join(live, f), encoding="latin-1") as fh:
                t = re.sub(r"<!--.*?-->", "", fh.read(), flags=re.S)
            defs |= {n for _, n in re.findall(r'<(\w+)\s+item\s*=\s*"([^"]+)"', t)}

    path = os.path.join(ROOT, "data", "live_defs.txt")
    with open(path) as fh:
        old = {l.strip() for l in fh if l.strip() and not l.startswith("#")}
    with open(path, "w") as fh:
        fh.write("# Names defined by the live client's default XML (for offline reference checks).\n")
        fh.writelines(x + "\n" for x in sorted(defs))
    print(f"live_defs: {len(defs)} names, {len(defs - old)} added, {len(old - defs)} removed")
    for n in sorted(defs - old):
        print("  +", n)
    for n in sorted(old - defs):
        print("  -", n)

    with open(os.path.join(ROOT, "data", "live_textures.txt")) as fh:
        tex = [l.strip() for l in fh if l.strip() and not l.startswith("#")]
    gone = [t for t in tex if t.lower() not in files]
    print(f"live_textures: {len(tex)} used, {len(gone)} missing from live")
    for t in gone:
        print("  missing:", t)
    return 1 if gone else 0


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    sys.exit(main(sys.argv[1]))
