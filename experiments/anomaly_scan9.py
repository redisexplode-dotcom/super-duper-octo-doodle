"""Scan 9: full cracking face, gray-tone structure, exact site permutation, nine-selected."""
import json, os, math
import numpy as np
from PIL import Image

ROOT = r"C:\Users\CCX\AppData\Local\Temp\opencode\phy-ci"
IMG = r"C:\Users\CCX\AppData\Local\Temp\opencode\phy_orig_check.png"
cells = json.load(open(os.path.join(ROOT, "data", "cells256.json"), encoding="utf-8"))
a = np.array(Image.open(IMG)).astype(np.int32)
L = 0.299 * a[..., 0] + 0.587 * a[..., 1] + 0.114 * a[..., 2]
Vis = a[..., 3] > 0
TONES = {"1F3FB": 1, "1F3FC": 2, "1F3FD": 3, "1F3FE": 4, "1F3FF": 5}

# ---- full cracking face ----
c = cells[231]
cx, cy = int(c["cx"]), int(c["cy"])
print("== POS 232 '%s' U+%s full glyph ==" % (c["name"], c["unicode"]))
for y in range(cy - 45, cy + 46, 1):
    row = []
    for x in range(cx - 45, cx + 46, 1):
        if not Vis[y, x]:
            row.append(" ")
        else:
            v = L[y, x]
            row.append("#" if v < 70 else ("*" if v < 140 else ("+" if v < 200 else ".")))
    print("".join(row))

# ---- gray vs tone ----
print("\n== MEAN_GRAY BY TONE ==")
from collections import defaultdict
byt = defaultdict(list)
for cc in cells:
    ps = cc["unicode"].split("-")
    ts = [TONES[p] for p in ps if p in TONES]
    key = tuple(sorted(ts)) if ts else (0,)
    byt[key].append(cc["mean_gray"])
for k in sorted(byt):
    v = np.array(byt[k])
    print(f"  tone {k}: n={len(v):3d} mean {v.mean():6.1f} std {v.std():5.1f} min {v.min():6.1f} max {v.max():6.1f}")
# single-tone only
print("\n  single-tone mean_gray sorted:")
for t in (1, 2, 3, 4, 5):
    v = sorted(byt[(t,)])
    print(f"   tone {t}: " + " ".join(f"{x:.0f}" for x in v))

# ---- exact site permutation of disturbed region ----
print("\n== SITE PERMUTATION (A-arm), pairs 96..113 ==")
STEP = 49.73946
bypair = {}
for cc in cells:
    bypair.setdefault(cc["pair_n"], {})[cc["side"]] = cc
CX = CY = 1024.0
for cc in cells:
    cc["bear"] = math.degrees(math.atan2(cc["cx"] - CX, CY - cc["cy"])) % 360.0
def dstep(p, c):
    return (c - p + 180) % 360 - 180
# unwrap A
pns = sorted(bypair)
seqA = [(pn, bypair[pn]["A"]["bear"]) for pn in pns]
un = [seqA[0][1]]
for i in range(1, len(seqA)):
    un.append(un[-1] + dstep(seqA[i-1][1], seqA[i][1]))
b0 = seqA[0][1]
print("pair  proper_site  actual_site  delta_sites  name")
for i, pn in enumerate(pns):
    if 96 <= pn <= 113:
        proper = pn - 8
        actual = (b0 - un[i]) / STEP
        nm = bypair[pn]["A"]["name"][:34]
        flag = "  <<<" if abs(actual - proper) > 0.15 else ""
        print(f"{pn:4d}  {proper:6d}       {actual:8.2f}     {actual-proper:+8.2f}    {nm}{flag}")

# ---- nine selected detail ----
print("\n== NINE S-SELECTED ==")
sel = [11, 41, 43, 91, 137, 161, 171, 177, 217]
S_BYTES = [0x5B, 0x89, 0x0B, 0x29, 0x2B, 0xA1, 0xAB, 0xD9, 0xB1]
for p in sel:
    cc = cells[p-1]
    ps = cc["unicode"].split("-")
    cps = [int(x, 16) for x in ps]
    low = "".join(f"{cp & 0xFF:02x}" for cp in cps)
    print(f"  pos {p:3d} pair {cc['pair_n']:3d}{cc['side']} aid {cc['aid']:3d} gray {cc['mean_gray']:6.1f} lowbytes {low:12s}  {cc['name'][:40]}")
