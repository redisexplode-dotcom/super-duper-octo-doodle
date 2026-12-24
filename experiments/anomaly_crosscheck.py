"""Cross-check displacement vs EXACT given model + raw-pixel spot verification."""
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

# ---- EXACT given model: theta_A(k)=90.05+49.73946k (math CCW) -> bearing=(90-theta)%360 ----
# k = pair_n - 8. B arm = A + 180 (offset fitted below as phi).
STEP = 49.73946
def bear_model_A(k):
    return (90.0 - (90.05 + STEP * k)) % 360.0

# fit B offset phi by minimizing circular std over on-lattice pairs
bypair = {}
for c in cells:
    bypair.setdefault(c["pair_n"], {})[c["side"]] = c
pns = sorted(bypair)
best = None
for phi in np.arange(170, 190, 0.05):
    res = []
    for pn in pns:
        k = pn - 8
        bm = (bear_model_A(k) + phi) % 360
        res.append((bypair[pn]["B"]["bear"] - bm + 180) % 360 - 180)
    s = np.std(res)
    if best is None or s < best[1]:
        best = (phi, s)
phi = best[0]
print("B-arm offset phi = %.2f deg (std %.2f)" % (phi, best[1]))

print("\n== EXACT-MODEL ANGULAR RESIDUALS (all 256), |resid|>5 deg ==")
out = []
for c in cells:
    k = c["pair_n"] - 8
    bm = bear_model_A(k) + (0 if c["side"] == "A" else phi)
    r = (c["bear"] - bm + 180) % 360 - 180
    if abs(r) > 5:
        out.append((abs(r), c["pos"], c["pair_n"], c["side"], r, c["name"][:38]))
out.sort(reverse=True)
for _, pos, pn, side, r, nm in out:
    print(f"  pos {pos:3d} pair {pn:3d}{side} resid {r:+8.2f} deg  {nm}")
print("total |resid|>5deg:", len(out))

# residual distribution summary
res_all = []
for c in cells:
    k = c["pair_n"] - 8
    bm = bear_model_A(k) + (0 if c["side"] == "A" else phi)
    res_all.append((c["bear"] - bm + 180) % 360 - 180)
res_all = np.array(res_all)
inlier = res_all[np.abs(res_all) <= 5]
print("inliers (|resid|<=5): n=%d std=%.3f max|.|=%.3f" % (len(inlier), inlier.std(), np.abs(inlier).max()))

# ---- RAW-PIXEL spot verification ----
print("\n== RAW-PIXEL SPOT CHECK ==")
def ink_at(cx, cy, rad=40):
    x0, x1 = int(cx-rad), int(cx+rad); y0, y1 = int(cy-rad), int(cy+rad)
    return Vis[max(0,y0):y1, max(0,x0):x1].sum()

for pn, side in ((100, "A"), (109, "A"), (108, "A"), (101, "A")):
    c = bypair[pn][side]
    k = pn - 8
    bm = bear_model_A(k) + (0 if side == "A" else phi)
    r = c["radius"]
    lpx = CX + r * math.sin(math.radians(bm)); lpy = CY - r * math.cos(math.radians(bm))
    ink_actual = ink_at(c["cx"], c["cy"])
    ink_lattice = ink_at(lpx, lpy)
    print(f"  pair {pn} {side} ({c['name'][:26]}):")
    print(f"     claimed centroid ({c['cx']:.0f},{c['cy']:.0f}) ink={ink_actual}")
    print(f"     lattice site  ({lpx:.0f},{lpy:.0f}) ink={ink_lattice}  (bear_model {bm:.1f} vs actual {c['bear']:.1f})")

# What glyph IS at the lattice site of pair 100 A? (nearest centroid within 60px)
c = bypair[100]["A"]
k = 100 - 8
bm = bear_model_A(k)
lpx = CX + c["radius"] * math.sin(math.radians(bm)); lpy = CY - c["radius"] * math.cos(math.radians(bm))
near = sorted(cells, key=lambda g: (g["cx"]-lpx)**2 + (g["cy"]-lpy)**2)[:3]
print("\n  glyphs nearest pair-100-A lattice site (%.0f,%.0f):" % (lpx, lpy))
for g in near:
    print(f"     pos {g['pos']:3d} pair {g['pair_n']}{g['side']} ({g['cx']:.0f},{g['cy']:.0f}) dist {math.hypot(g['cx']-lpx,g['cy']-lpy):.0f}px  {g['name'][:30]}")
