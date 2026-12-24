"""Scan 6: lattice-site occupancy, disturbed-region dump + ASCII, whole-image view."""
import json, os, math
import numpy as np
from PIL import Image

ROOT = r"C:\Users\CCX\AppData\Local\Temp\opencode\phy-ci"
IMG = r"C:\Users\CCX\AppData\Local\Temp\opencode\phy_orig_check.png"
cells = json.load(open(os.path.join(ROOT, "data", "cells256.json"), encoding="utf-8"))
a = np.array(Image.open(IMG)).astype(np.int32)
L = 0.299 * a[..., 0] + 0.587 * a[..., 1] + 0.114 * a[..., 2]
Vis = a[..., 3] > 0
CX = CY = 1024.0
for c in cells:
    c["bear"] = math.degrees(math.atan2(c["cx"] - CX, CY - c["cy"])) % 360.0

bypair = {}
for c in cells:
    bypair.setdefault(c["pair_n"], {})[c["side"]] = c
pns = sorted(bypair)
STEP = 49.73946

# ---- lattice site assignment ----
# A-arm: site index s such that bearing ~= bA0 - STEP*s (mod 360). Fit bA0 from pair 8.
bA0 = bypair[8]["A"]["bear"]
def site_of(bear, b0):
    # s = round((b0 - bear)/STEP) mod 128 ; residual
    s = (b0 - bear) / STEP
    sr = round(s)
    resid = (bear - (b0 - STEP * sr) + 180) % 360 - 180
    return sr % 128, resid, s - sr

print("== A-ARM SITE OCCUPANCY ==")
occA = {}
for pn in pns:
    c = bypair[pn]["A"]
    s, resid, frac = site_of(c["bear"], bA0)
    occA.setdefault(s, []).append((pn, resid, frac))
allS = set(range(128))
emptyA = sorted(allS - set(occA))
dupA = {s: v for s, v in occA.items() if len(v) > 1}
print("empty A sites:", emptyA)
print("doubled A sites:", {s: [(pn, round(r,1)) for pn,r,f in v] for s, v in dupA.items()})
bigA = [(s, v) for s, v in occA.items() for (pn, r, f) in v if abs(r) > 6]
print("A cells with |resid|>6 (site, pair, resid):")
for s, v in sorted(bigA):
    for (pn, r, f) in v:
        print(f"   site {s:3d} pair {pn:3d} pos {bypair[pn]['A']['pos']:3d} resid {r:+7.2f} frac {f:+.2f}  {bypair[pn]['A']['name'][:35]}")

bB0 = bypair[8]["B"]["bear"]
print("\n== B-ARM SITE OCCUPANCY ==")
occB = {}
for pn in pns:
    c = bypair[pn]["B"]
    s, resid, frac = site_of(c["bear"], bB0)
    occB.setdefault(s, []).append((pn, resid, frac))
emptyB = sorted(allS - set(occB))
dupB = {s: v for s, v in occB.items() if len(v) > 1}
print("empty B sites:", emptyB)
print("doubled B sites:", {s: [(pn, round(r,1)) for pn,r,f in v] for s, v in dupB.items()})
print("B cells with |resid|>6:")
for s, v in sorted(occB.items()):
    for (pn, r, f) in v:
        if abs(r) > 6:
            print(f"   site {s:3d} pair {pn:3d} pos {bypair[pn]['B']['pos']:3d} resid {r:+7.2f} frac {f:+.2f}  {bypair[pn]['B']['name'][:35]}")

# ---- disturbed region dump ----
print("\n== PAIRS 98..111 DUMP ==")
for pn in range(98, 112):
    d = bypair[pn]
    for side in ("A", "B"):
        c = d[side]
        print(f"  pair {pn:3d} {side} pos {c['pos']:3d} bear {c['bear']:7.2f} r {c['radius']:6.1f} cx {c['cx']:7.1f} cy {c['cy']:7.1f}  {c['name'][:40]}")

# ---- whole-image coarse ASCII ----
print("\n== WHOLE IMAGE (64x32 blocks of 32px, '#'=dark vis, '.'=empty) ==")
bs = 32
for by in range(0, 2048, 64):
    row = []
    for bx in range(0, 2048, 64):
        blk_v = Vis[by:by+64, bx:bx+64]
        blk_l = L[by:by+64, bx:bx+64]
        frac = blk_v.mean()
        if frac < 0.05:
            row.append(" ")
        else:
            m = blk_l[blk_v].mean()
            row.append("#" if m < 90 else ("*" if m < 160 else "+"))
    print("".join(row))
