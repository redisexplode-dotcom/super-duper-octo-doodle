"""Scan 4: exact angular structure, model fit with phase scan, clean ink, coin profile."""
import json, os, math
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
IMG = r"C:\Users\CCX\AppData\Local\Temp\opencode\phy_orig_check.png"

cells = json.load(open(os.path.join(ROOT, "data", "cells256.json"), encoding="utf-8"))
a = np.array(Image.open(IMG)).astype(np.int32)
R, G, B, A = a[..., 0], a[..., 1], a[..., 2], a[..., 3]
Vis = A > 0
CX = CY = 1024.0
for c in cells:
    c["bear"] = math.degrees(math.atan2(c["cx"] - CX, CY - c["cy"])) % 360.0

bypair = {}
for c in cells:
    bypair.setdefault(c["pair_n"], {})[c["side"]] = c

print("== PER-PAIR TABLE (first 20 and last 10) ==")
items = sorted(bypair.items())
def show(pn):
    d = bypair[pn]
    a_, b_ = d["A"], d["B"]
    off = (b_["bear"] - a_["bear"] + 180) % 360 - 180
    print(f"  pair {pn:3d}: A bear {a_['bear']:7.2f} r {a_['radius']:6.1f} | B bear {b_['bear']:7.2f} r {b_['radius']:6.1f} | B-A {off:+8.2f} | dr {b_['radius']-a_['radius']:+6.2f}")
for pn in [p for p, _ in items[:20]]:
    show(pn)
print("  ...")
for pn in [p for p, _ in items[-10:]]:
    show(pn)

offs = np.array([ (d["B"]["bear"] - d["A"]["bear"] + 180) % 360 - 180 for _, d in items ])
drs = np.array([ d["B"]["radius"] - d["A"]["radius"] for _, d in items ])
print("\nB-A offset: mean %.3f std %.3f" % (offs.mean(), offs.std()))
print("B-A radius diff: mean %.3f std %.3f min %.2f max %.2f" % (drs.mean(), drs.std(), drs.min(), drs.max()))

# A-arm bearing steps
Abear = np.array([d["A"]["bear"] for _, d in items])
steps = np.array([ (Abear[i+1] - Abear[i] + 180) % 360 - 180 for i in range(len(Abear)-1) ])
print("\nA-arm steps: mean %.4f std %.4f min %.3f max %.3f" % (steps.mean(), steps.std(), steps.min(), steps.max()))
Bbear = np.array([d["B"]["bear"] for _, d in items])
stepsB = np.array([ (Bbear[i+1] - Bbear[i] + 180) % 360 - 180 for i in range(len(Bbear)-1) ])
print("B-arm steps: mean %.4f std %.4f min %.3f max %.3f" % (stepsB.mean(), stepsB.std(), stepsB.min(), stepsB.max()))

# consecutive draw-order steps (pos i -> i+1)
bear_all = np.array([c["bear"] for c in cells])
dsteps = np.array([ (bear_all[i+1] - bear_all[i] + 180) % 360 - 180 for i in range(255) ])
print("\ndraw-order consecutive steps: mean %.3f std %.3f" % (dsteps.mean(), dsteps.std()))
print("  first 16:", np.round(dsteps[:16], 2))
print("  unique-ish distribution (rounded to 5 deg):")
u, cnt = np.unique(np.round(dsteps / 5) * 5, return_counts=True)
for x, c_ in zip(u, cnt):
    print(f"    {x:+7.1f}: {c_}")

# ---------- model fit: theta_A(k) = 90.05 + 49.73946 k (math CCW) -> bearing = (90 - theta) % 360 ----------
print("\n== MODEL FIT theta_A(k)=90.05+49.73946k, k=(pair_n-8)+phase ==")
best = None
for phase in np.arange(-1, 1.001, 0.01):
    res = []
    for pn, d in items:
        k = (pn - 8) + phase
        bm = (90.0 - (90.05 + 49.73946 * k)) % 360.0
        res.append((d["A"]["bear"] - bm + 180) % 360 - 180)
    s = np.std(res)
    if best is None or s < best[1]:
        best = (phase, s)
print("A best phase %.2f std %.3f" % best)
phase = best[0]
resA = []
for pn, d in items:
    k = (pn - 8) + phase
    bm = (90.0 - (90.05 + 49.73946 * k)) % 360.0
    resA.append((d["A"]["bear"] - bm + 180) % 360 - 180)
resA = np.array(resA)
print("A residuals: mean %.3f std %.3f max|.| %.3f" % (resA.mean(), resA.std(), np.abs(resA).max()))
order = np.argsort(-np.abs(resA))
print("worst A residuals:")
for i in order[:12]:
    pn, d = items[i]
    print(f"  pair {pn:3d} A pos {d['A']['pos']:3d} resid {resA[i]:+7.2f}  {d['A']['name'][:40]}")

# B model: same slope, offset phi
print("\nB arm: fit bearing_B = bearing_A_model + phi")
bestB = None
for phi in np.arange(170, 190, 0.1):
    res = []
    for pn, d in items:
        k = (pn - 8) + phase
        bm = (90.0 - (90.05 + 49.73946 * k) + phi) % 360.0
        res.append((d["B"]["bear"] - bm + 180) % 360 - 180)
    s = np.std(res)
    if bestB is None or s < bestB[1]:
        bestB = (phi, s)
print("B best phi %.2f std %.3f" % bestB)
phi = bestB[0]
resB = []
for pn, d in items:
    k = (pn - 8) + phase
    bm = (90.0 - (90.05 + 49.73946 * k) + phi) % 360.0
    resB.append((d["B"]["bear"] - bm + 180) % 360 - 180)
resB = np.array(resB)
order = np.argsort(-np.abs(resB))
print("B residuals: mean %.3f std %.3f max|.| %.3f" % (resB.mean(), resB.std(), np.abs(resB).max()))
print("worst B residuals:")
for i in order[:12]:
    pn, d = items[i]
    print(f"  pair {pn:3d} B pos {d['B']['pos']:3d} resid {resB[i]:+7.2f}  {d['B']['name'][:40]}")

# ---------- clean ink coverage (exclude coin zone r<100 from (1024,1028)) ----------
print("\n== CLEAN INK (disk r=48 around centroid, excluding r<100 of (1024,1028)) ==")
yy, xx = np.mgrid[0:2048, 0:2048]
dc = np.hypot(xx - 1024, yy - 1028)
notcoin = dc >= 100
counts = []
for c in cells:
    x0, x1 = int(c["cx"] - 52), int(c["cx"] + 52)
    y0, y1 = int(c["cy"] - 52), int(c["cy"] + 52)
    sub = Vis[max(0,y0):y1, max(0,x0):x1] & notcoin[max(0,y0):y1, max(0,x0):x1]
    counts.append(sub.sum())
counts = np.array(counts)
print("ink: min %d max %d mean %.0f median %.0f std %.0f" % (counts.min(), counts.max(), counts.mean(), np.median(counts), counts.std()))
z = (counts - counts.mean()) / counts.std()
order = np.argsort(-np.abs(z))
print("extreme ink cells:")
for i in order[:16]:
    c = cells[i]
    print(f"  pos {c['pos']:3d} ink {counts[i]:6d} z={z[i]:+.2f}  {c['name'][:45]}")

# ---------- coin radial profile ----------
print("\n== COIN RADIAL PROFILE (around 1024,1028) ==")
dcoin = np.hypot(xx - 1024, yy - 1028)
gold = (a[..., :3].max(axis=2) - a[..., :3].min(axis=2) >= 30) & (R > B)
Lum = 0.299 * R + 0.587 * G + 0.114 * B
for r0 in range(0, 130, 5):
    ring = (dcoin >= r0) & (dcoin < r0 + 5)
    n = ring.sum()
    if n == 0:
        continue
    v = Vis[ring]
    g = gold[ring]
    l = Lum[ring][v]
    print(f"  r[{r0:3d},{r0+5:3d}): px {n:5d} vis {v.sum():5d} gold {g.sum():5d} meanL(vis) {l.mean() if v.any() else -1:6.1f}")
