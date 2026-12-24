"""Fresh angle 10: correct EMT-vs-cells256 base-glyph adjudication + ASCII of disputed cells."""
import json
import io
import math
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
import numpy as np
from PIL import Image

emt = json.load(open(r"C:\Users\CCX\AppData\Local\Temp\opencode\emt_project.json", encoding="utf-8"))
boxes = [b for b in emt["boxes"] if b["id"] != 258]
cells = json.load(open(r"C:\Users\CCX\AppData\Local\Temp\opencode\phy-ci\data\cells256.json"))
bypos = {c["pos"]: c for c in cells}

TONE = {"1F3FB", "1F3FC", "1F3FD", "1F3FE", "1F3FF"}


def base(cps):
    out = []
    for p in cps.split("-"):
        if p in TONE or p == "FE0F":
            continue
        out.append(p)
    return "-".join(out)


def tone_of(cps):
    t = [p for p in cps.split("-") if p in TONE]
    return t[0] if t else None


# match box <-> cell by center
pairs = []
for b in boxes:
    bx, by = b["x"] + b["w"] / 2, b["y"] + b["h"] / 2
    best, bd = None, 1e9
    for c in cells:
        dd = math.hypot(c["cx"] - bx, c["cy"] - by)
        if dd < bd:
            best, bd = c, dd
    assert bd < 30, (b["id"], bd)
    pairs.append((b, best))

base_diffs = []
tone_diffs = []
for b, c in pairs:
    eb, cb = base(b["unified"]), base(c["unicode"])
    if eb != cb:
        base_diffs.append((c["pos"], b["id"], b["unified"], b["name"], c["unicode"], c["name"]))
    elif tone_of(b["unified"]) != tone_of(c["unicode"]):
        tone_diffs.append((c["pos"], b["id"], b["unified"], tone_of(b["unified"]), c["unicode"], tone_of(c["unicode"])))
    # also ZWJ-sequence granularity (bunny ears etc): base equal after removing ZWJ? skip

print("BASE-GLYPH diffs (real disagreements):", len(base_diffs))
for t in base_diffs:
    print("   pos=%3d box=%3d | EMT %-34s %-26s | cells %-40s %s" % t)
print("\nTONE-ONLY diffs:", len(tone_diffs))
for t in tone_diffs[:50]:
    print("   pos=%3d box=%3d EMT tone=%s cells tone=%s | %s / %s" % (t[0], t[1], t[3], t[5], t[2], t[4]))

# ZWJ-granularity rows (bunny ears): base(EMT 1F46F) vs base(cells 1F9D1-1F430-1F9D1) differ
# -> they were in base_diffs; fine.

# ASCII render disputed cells
im = Image.open(r"C:\Users\CCX\AppData\Local\Temp\opencode\phy_orig_check.png").convert("RGBA")
a = np.array(im).astype(np.int32)
chars = " .:-=+*#%@"
disputed = sorted(set([t[0] for t in base_diffs]))
print("\n=== disputed cell renders ===")
for p in disputed:
    c = bypos[p]
    x0, y0 = int(c["cx"]), int(c["cy"])
    crop = a[y0 - 34:y0 + 34, x0 - 34:x0 + 34]
    lu = (crop[:, :, 0] * 299 + crop[:, :, 1] * 587 + crop[:, :, 2] * 114) // 1000
    al = crop[:, :, 3]
    print("--- pos=%d  EMT-vs-cells dispute (cells says: %s) ---" % (p, c["name"]))
    for row, rowa in zip(lu[::2, ::2], al[::2, ::2]):
        print("".join((" " if av < 128 else chars[min(9, int(v) * 10 // 256)]) for v, av in zip(row, rowa)))
