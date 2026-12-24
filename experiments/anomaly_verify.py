"""Final verification: full site census, hole occupancy, pos232, coin alpha, new-emoji census."""
import json, os, math
import numpy as np
from PIL import Image

ROOT = r"C:\Users\CCX\AppData\Local\Temp\opencode\phy-ci"
IMG = r"C:\Users\CCX\AppData\Local\Temp\opencode\phy_orig_check.png"
cells = json.load(open(os.path.join(ROOT, "data", "cells256.json"), encoding="utf-8"))
a = np.array(Image.open(IMG)).astype(np.int32)
R, G, B, A = a[..., 0], a[..., 1], a[..., 2], a[..., 3]
Vis = A > 0
CX = CY = 1024.0
STEP = 49.73946
for c in cells:
    c["bear"] = math.degrees(math.atan2(c["cx"] - CX, CY - c["cy"])) % 360.0
bypair = {}
for c in cells:
    bypair.setdefault(c["pair_n"], {})[c["side"]] = c
pns = sorted(bypair)

def dstep(p, c):
    return (c - p + 180) % 360 - 180

def arm_deltas(side):
    seq = [(pn, bypair[pn][side]["bear"], bypair[pn][side]) for pn in pns]
    un = [seq[0][1]]
    for i in range(1, len(seq)):
        un.append(un[-1] + dstep(seq[i-1][1], seq[i][1]))
    b0 = seq[0][1]
    out = {}
    for i, (pn, b, c) in enumerate(seq):
        actual_site = (b0 - un[i]) / STEP
        proper = pn - 8
        out[pn] = (actual_site - proper, c)
    return out

dA = arm_deltas("A")
dB = arm_deltas("B")
print("== FULL SITE-DELTA CENSIS (|delta|>0.15) ==")
for side, d in (("A", dA), ("B", dB)):
    off = [(pn, v[0], v[1]) for pn, v in d.items() if abs(v[0]) > 0.15]
    off.sort()
    print(f" arm {side}: {len(off)} off-lattice pairs:")
    for pn, delta, c in off:
        print(f"   pair {pn:3d} pos {c['pos']:3d} delta {delta:+6.2f}  {c['name'][:40]}")

# pos 232 specifically
print("\npos 232 (cracking face): pair", bypair[123]["B"]["pair_n"], "B side")
print("  A-arm delta pair123: %+.3f   B-arm delta pair123: %+.3f" % (dA[123][0], dB[123][0]))
c232 = cells[231]
print("  pos232 cx,cy", c232["cx"], c232["cy"], "bear %.2f radius %.1f" % (c232["bear"], c232["radius"]))
# its lattice-predicted position
b_model = (177.384 - STEP * (123 - 8)) % 360
lpx = CX + c232["radius"] * math.sin(math.radians(b_model))
lpy = CY - c232["radius"] * math.cos(math.radians(b_model))
print("  lattice-predicted (%.0f,%.0f)  actual (%.0f,%.0f)  dist %.0fpx" % (lpx, lpy, c232["cx"], c232["cy"], math.hypot(c232["cx"]-lpx, c232["cy"]-lpy)))

# ---- hole occupancy: nearest glyph to each displaced pair's PROPER lattice position ----
print("\n== HOLE OCCUPANCY (nearest glyph to proper lattice site of displaced pairs) ==")
for pn in (100, 101, 102, 108, 109):
    for side in ("A", "B"):
        c = bypair[pn][side]
        b0 = 0.258 if side == "A" else 177.384
        b_model = (b0 - STEP * (pn - 8)) % 360
        r = c["radius"]
        lpx = CX + r * math.sin(math.radians(b_model))
        lpy = CY - r * math.cos(math.radians(b_model))
        # nearest glyph centroid to (lpx,lpy)
        best = min(cells, key=lambda g: (g["cx"]-lpx)**2 + (g["cy"]-lpy)**2)
        dist = math.hypot(best["cx"]-lpx, best["cy"]-lpy)
        print(f"  pair {pn} {side}: proper site pos ({lpx:.0f},{lpy:.0f}) -> nearest glyph pos {best['pos']:3d} ({best['name'][:26]}) at {dist:.0f}px")

# ---- coin alpha edges ----
print("\n== COIN ALPHA EDGES (extents of alpha==255 vs alpha>0 near coin) ==")
sub = np.zeros((2048, 2048), bool)
# coin region window
wy0, wy1, wx0, wx1 = 900, 1160, 900, 1160
a255 = (A == 255)
apos = (A > 0)
for name, mask in (("alpha==255", a255), ("alpha>0", apos)):
    w = mask[wy0:wy1, wx0:wx1]
    ys, xs = np.nonzero(w)
    # restrict to coin-ish: distance from (1024,1030) < 120
    d = np.hypot(xs + wx0 - 1024, ys + wy0 - 1030)
    sel = d < 120
    xs, ys = xs[sel] + wx0, ys[sel] + wy0
    print(f"  {name}: x[{xs.min()},{xs.max()}] y[{ys.min()},{ys.max()}]  (w={xs.max()-xs.min()+1}, h={ys.max()-ys.min()+1})")
# left/right/top/bottom radius of alpha==255 boundary from center (1024,1030)
ccx, ccy = 1024, 1030
for direction, dx, dy in (("left", -1, 0), ("right", 1, 0), ("top", 0, -1), ("bottom", 0, 1)):
    last = 0
    for rad in range(0, 130):
        x = int(ccx + dx * rad); y = int(ccy + dy * rad)
        if A[y, x] == 255:
            last = rad
    print(f"  alpha==255 extends {last}px {direction} from ({ccx},{ccy})")

# ---- new/unusual emoji census (codepoints >= 1FAF0, Emoji 16/17/18) ----
print("\n== HIGH CODEPOINTS (>= 1FAF0) ==")
for c in cells:
    cps = [int(x, 16) for x in c["unicode"].split("-")]
    mx = max(cps)
    if mx >= 0x1FAF0:
        print(f"  pos {c['pos']:3d} pair {c['pair_n']:3d}{c['side']} U+{c['unicode']}  {c['name'][:45]}")
