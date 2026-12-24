"""Scan 8: high-res coin, cracking-face neighborhood, displaced-glyph pixel check, overlap census."""
import json, os, math
import numpy as np
from PIL import Image

ROOT = r"C:\Users\CCX\AppData\Local\Temp\opencode\phy-ci"
IMG = r"C:\Users\CCX\AppData\Local\Temp\opencode\phy_orig_check.png"
cells = json.load(open(os.path.join(ROOT, "data", "cells256.json"), encoding="utf-8"))
a = np.array(Image.open(IMG)).astype(np.int32)
R, G, B, A = a[..., 0], a[..., 1], a[..., 2], a[..., 3]
L = 0.299 * R + 0.587 * G + 0.114 * B
Vis = A > 0
sat = a[..., :3].max(axis=2) - a[..., :3].min(axis=2)

def ascii_crop(cx, cy, half, step, label, usegold=False):
    x0, x1 = int(cx - half), int(cx + half)
    y0, y1 = int(cy - half), int(cy + half)
    print(f"--- {label} ({cx:.0f},{cy:.0f}) step={step} ---")
    for y in range(y0, y1, step):
        row = []
        for x in range(x0, x1, step):
            if usegold:
                row.append("G" if gold[y, x] else ("#" if (Vis[y, x] and L[y, x] < 90) else ("." if Vis[y, x] else " ")))
            else:
                if not Vis[y, x]:
                    row.append(" ")
                else:
                    v = L[y, x]
                    row.append("#" if v < 70 else ("*" if v < 140 else "+"))
        print(f"{y:5d} " + "".join(row))
    print()

gold = (sat >= 30) & (R > B)

# ---- COIN high res ----
print("== COIN (gold=G, dark#=L<90, +=light) center ~(1024,1030) ==")
ascii_crop(1024, 1030, 95, 2, "COIN gold-map", usegold=True)

# ---- cracking face pos 232 + spatial neighbors ----
c232 = cells[231]
print("== pos 232 cracking face:", c232["name"], c232["unicode"], "at", c232["cx"], c232["cy"], "==")
# spatial nearest neighbors
d2 = [((c["cx"]-c232["cx"])**2 + (c["cy"]-c232["cy"])**2, c["pos"], c["name"][:30]) for c in cells if c["pos"] != 232]
d2.sort()
print("spatial nearest neighbors of pos232:")
for dist, p, nm in d2[:8]:
    print(f"   pos {p:3d} dist {math.sqrt(dist):6.1f}  {nm}")
ascii_crop(c232["cx"], c232["cy"], 60, 1, "pos232 cracking face (step1)")

# ---- displaced glyphs: verify they are really off-lattice & check overlap ----
print("\n== DISPLACED GLYPH PIXEL CHECK ==")
bypair = {}
for c in cells:
    bypair.setdefault(c["pair_n"], {})[c["side"]] = c
STEP = 49.73946
CX = CY = 1024.0
for pn in (100, 101, 102, 108, 109):
    for side in ("A", "B"):
        c = bypair[pn][side]
        # lattice-predicted position
        bear_model = (0.258 - STEP * (pn - 8)) % 360 if side == "A" else (177.384 - STEP * (pn - 8)) % 360
        r = c["radius"]
        lpx = CX + r * math.sin(math.radians(bear_model))
        lpy = CY - r * math.cos(math.radians(bear_model))
        print(f"pair {pn} {side} pos {c['pos']:3d}: actual ({c['cx']:.0f},{c['cy']:.0f})  lattice ({lpx:.0f},{lpy:.0f})  dist {math.hypot(c['cx']-lpx, c['cy']-lpy):.0f}px  {c['name'][:30]}")

# ---- overlap census: count visible-px collisions between glyph disks ----
print("\n== OVERLAP CENSUS (ink px shared between cell disks r=45) ==")
yy, xx = np.mgrid[0:2048, 0:2048]
# precompute each cell's ink mask (disk r=45 around centroid, visible, not coin)
dc = np.hypot(xx - 1024, yy - 1028)
notcoin = dc >= 95
masks = []
for c in cells:
    x0, x1 = int(c["cx"] - 46), int(c["cx"] + 46)
    y0, y1 = int(c["cy"] - 46), int(c["cy"] + 46)
    m = np.zeros((2048, 2048), bool)
    m[max(0,y0):y1, max(0,x0):x1] = Vis[max(0,y0):y1, max(0,x0):x1] & notcoin[max(0,y0):y1, max(0,x0):x1]
    masks.append(m)
# only check pairs whose centroids are within 120px (potential overlap)
coll = []
for i in range(256):
    for j in range(i + 1, 256):
        ci, cj = cells[i], cells[j]
        if math.hypot(ci["cx"]-cj["cx"], ci["cy"]-cj["cy"]) < 110:
            ov = (masks[i] & masks[j]).sum()
            if ov > 30:
                coll.append((ov, ci["pos"], cj["pos"]))
coll.sort(reverse=True)
print("overlapping cell pairs (>30 shared px):", len(coll))
for ov, pi, pj in coll[:20]:
    print(f"   pos {pi:3d} & {pj:3d}: {ov} px  ({cells[pi-1]['name'][:22]} / {cells[pj-1]['name'][:22]})")
