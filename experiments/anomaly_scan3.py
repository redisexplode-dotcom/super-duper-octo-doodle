"""Scan 3: angular lattice fit (bearing convention), per-cell ink coverage,
coin connected-component topology, overlap/z-order, alpha edge behavior."""
import json, os, math
import numpy as np
from PIL import Image
from scipy import ndimage

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
IMG = r"C:\Users\CCX\AppData\Local\Temp\opencode\phy_orig_check.png"

cells = json.load(open(os.path.join(ROOT, "data", "cells256.json"), encoding="utf-8"))
a = np.array(Image.open(IMG)).astype(np.int32)
R, G, B, A = a[..., 0], a[..., 1], a[..., 2], a[..., 3]
L = 0.299 * R + 0.587 * G + 0.114 * B
Vis = A > 0
sat = a[..., :3].max(axis=2) - a[..., :3].min(axis=2)

# ---------- angular lattice ----------
print("== ANGULAR LATTICE (bearing 0=up, CW, center 1024,1024) ==")
CX = CY = 1024.0
for c in cells:
    c["bear"] = math.degrees(math.atan2(c["cx"] - CX, CY - c["cy"])) % 360.0
# verify stored angle == bear
err = max(abs((c["angle_deg"] - c["bear"] + 180) % 360 - 180) for c in cells)
print("max |stored-bearing|:", round(err, 3))

# fit A cells: bear = c0 + s*(pair_n-8)
A = [c for c in cells if c["side"] == "A"]
Bc = [c for c in cells if c["side"] == "B"]
def fit(line, label):
    x = np.array([c["pair_n"] - 8 for c in line], float)
    y = np.array([c["bear"] for c in line])
    # circular-aware: iterate with unwrapping
    resid = None
    for _ in range(3):
        # solve least squares on unwrapped y relative to current model
        pred = (resid if resid is not None else np.zeros_like(y))
        # unwrap y around model
        yu = np.array([ (yy - p + 180) % 360 - 180 for yy, p in zip(y, pred) ]) + (pred if resid is not None else 0)
        if resid is None:
            yu = np.array([ (yy + 180) % 360 - 180 for yy in y ])
        M = np.vstack([np.ones_like(x), x]).T
        coef, *_ = np.linalg.lstsq(M, yu, rcond=None)
        pred = coef[0] + coef[1] * x
        resid = np.array([ (yy - p + 180) % 360 - 180 for yy, p in zip(y, pred) ])
    print(f"{label}: intercept {coef[0]:.3f} slope {coef[1]:.5f} resid std {resid.std():.2f} max {np.abs(resid).max():.2f}")
    return coef, resid
coefA, resA = fit(A, "A cells")
coefB, resB = fit(Bc, "B cells")
print("slope difference A-B:", round(coefA[1] - coefB[1], 5))
print("intercept difference (B-A):", round((coefB[0] - coefA[0] + 180) % 360 - 180, 3))

# worst angular residuals
allc = cells
resmap = {}
for c, r in zip(A, resA):
    resmap[c["pos"]] = r
for c, r in zip(Bc, resB):
    resmap[c["pos"]] = r
worst = sorted(resmap.items(), key=lambda kv: -abs(kv[1]))[:15]
print("worst angular residuals:")
for p, r in worst:
    c = cells[p - 1]
    print(f"  pos {p:3d} pair {c['pair_n']:3d}{c['side']} resid {r:+7.2f} deg  r={c['radius']:7.1f}  {c['name'][:40]}")

# per-pair B-A offset
print("\nper-pair B-A bearing offsets (circular):")
offs = []
bypair = {}
for c in cells:
    bypair.setdefault(c["pair_n"], {})[c["side"]] = c
for pn, d in sorted(bypair.items()):
    off = (d["B"]["bear"] - d["A"]["bear"] + 180) % 360 - 180
    offs.append((pn, off))
o = np.array([x[1] for x in offs])
print("  mean %.2f std %.2f min %.2f max %.2f" % (o.mean(), o.std(), o.min(), o.max()))
ext = sorted(offs, key=lambda t: -abs(t[1] - np.median(o)))[:10]
print("  extreme offsets:", [(pn, round(x, 1)) for pn, x in ext])

# ---------- per-cell ink coverage ----------
print("\n== PER-CELL INK COVERAGE (visible px in disk r=48 around centroid) ==")
yy, xx = np.mgrid[0:2048, 0:2048]
counts = []
for c in cells:
    cx, cy = c["cx"], c["cy"]
    x0, x1 = int(cx - 52), int(cx + 52)
    y0, y1 = int(cy - 52), int(cy + 52)
    sub = Vis[max(0,y0):y1, max(0,x0):x1]
    counts.append(sub.sum())
counts = np.array(counts)
print("ink px: min %d max %d mean %.0f median %.0f" % (counts.min(), counts.max(), counts.mean(), np.median(counts)))
order = np.argsort(counts)
print("lowest 12:")
for i in order[:12]:
    c = cells[i]
    print(f"  pos {c['pos']:3d} ink {counts[i]:6d}  {c['name'][:45]}")
print("highest 8:")
for i in order[-8:]:
    c = cells[i]
    print(f"  pos {c['pos']:3d} ink {counts[i]:6d}  {c['name'][:45]}")

# ---------- coin topology ----------
print("\n== COIN TOPOLOGY ==")
# connected component of Vis containing center
lab, n = ndimage.label(Vis)
cl = lab[1024, 1024]
print("component at center: label", cl, "of", n, "components")
mask = lab == cl
ys, xs = np.nonzero(mask)
print("component bbox x:", xs.min(), xs.max(), " y:", ys.min(), ys.max(), " size:", mask.sum())
# radial extent from (1024,1024) and from gold centroid
for (cx0, cy0, tag) in ((1023.5, 1023.5, "img center"), (1023.47, 1030.1, "gold centroid")):
    rr = np.hypot(xs - cx0, ys - cy0)
    print(f"  dist from {tag}: p50 {np.percentile(rr,50):.1f} p95 {np.percentile(rr,95):.1f} p99 {np.percentile(rr,99):.1f} max {rr.max():.1f}")
# per-row extent of component (to see shape)
rows = {}
for y, x in zip(ys, xs):
    rows.setdefault(y, []).append(x)
yr = sorted(rows)
print("  component top rows:", [(y, min(rows[y]), max(rows[y])) for y in yr[:3]])
print("  component bottom rows:", [(y, min(rows[y]), max(rows[y])) for y in yr[-3:]])
print("  component mid rows:", [(y, min(rows[y]), max(rows[y])) for y in yr[len(yr)//2-1:len(yr)//2+2]])
# gold per-row extent
gold = (sat >= 30) & (R > B)
grows = {}
gys, gxs = np.nonzero(gold)
for y, x in zip(gys, gxs):
    grows.setdefault(y, []).append(x)
gyr = sorted(grows)
print("  gold rows: top", [(y, min(grows[y]), max(grows[y])) for y in gyr[:3]])
print("  gold rows: mid", [(y, min(grows[y]), max(grows[y])) for y in gyr[len(gyr)//2-1:len(gyr)//2+2]])
print("  gold rows: bottom", [(y, min(grows[y]), max(grows[y])) for y in gyr[-3:]])
# greyscale (low-sat) visible pixels INSIDE coin component: overlap evidence
inside = mask & Vis & (sat < 10)
print("  low-sat visible px inside coin component:", inside.sum())
if inside.sum():
    iy, ix = np.nonzero(inside)
    print("    their bbox x:", ix.min(), ix.max(), " y:", iy.min(), iy.max())
    # cluster them
    lab2, n2 = ndimage.label(inside)
    print("    clusters:", n2)
    for k in range(1, n2 + 1):
        m = lab2 == k
        kys, kxs = np.nonzero(m)
        if m.sum() > 20:
            print(f"      cluster {k}: size {m.sum()} bbox x[{kxs.min()},{kxs.max()}] y[{kys.min()},{kys.max()}]")

# alpha edges of coin: compare left/right/top/bottom alpha==255 vs alpha>0
print("\n== COIN ALPHA EDGES ==")
for name, sl in (("left", (slice(950, 1110), slice(920, 960))),
                 ("right", (slice(950, 1110), slice(1090, 1130))),
                 ("top", (slice(930, 970), slice(960, 1090))),
                 ("bottom", (slice(1075, 1115), slice(960, 1090)))):
    sub_a = A[sl]; sub_v = Vis[sl]
    print(f"  {name}: alpha>0 {sub_v.sum():5d}  alpha==255 {(sub_a==255).sum():5d}  alpha in 1..254 {((sub_a>0)&(sub_a<255)).sum():5d}")
