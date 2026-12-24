"""Fresh angle 4: precise coin geometry (gold vs cream separation, circle fits)
+ independent spiral fit from cell centroids."""
import json
import math
import numpy as np
from PIL import Image

im = Image.open(r"C:\Users\CCX\AppData\Local\Temp\opencode\phy_orig_check.png").convert("RGBA")
a = np.array(im).astype(np.int32)
R, G, B, A = a[..., 0], a[..., 1], a[..., 2], a[..., 3]
op = A > 128

col = op & ((R != G) | (G != B))
ys, xs = np.nonzero(col)
rgb = a[col]
Rc, Gc, Bc = rgb[:, 0], rgb[:, 1], rgb[:, 2]

# classify: cream/white (all channels high, low spread) vs gold (R>B with spread)
spread = rgb.max(axis=1) - rgb.min(axis=1)
mint = rgb.min(axis=1)
cream = (mint > 170) & (spread < 60)
gold = ~cream
print("colored px: total=%d cream=%d gold=%d" % (len(xs), cream.sum(), gold.sum()))
for name, m in (("cream", cream), ("gold", gold), ("all", np.ones(len(xs), bool))):
    print("%-6s centroid=(%.3f, %.3f)  bbox x[%d,%d] y[%d,%d]" %
          (name, xs[m].mean(), ys[m].mean(), xs[m].min(), xs[m].max(), ys[m].min(), ys[m].max()))

# circle fit (algebraic Kasa) on gold boundary pixels: gold px adjacent to non-gold
goldmask = np.zeros(a.shape[:2], bool)
goldmask[ys[gold], xs[gold]] = True
# boundary = gold px with a non-gold 4-neighbour
nb = np.zeros_like(goldmask)
nb[1:, :] |= goldmask[:-1, :]
nb[:-1, :] |= goldmask[1:, :]
nb[:, 1:] |= goldmask[:, :-1]
nb[:, :-1] |= goldmask[:, 1:]
bnd = goldmask & ~nb
by, bx = np.nonzero(bnd)
print("gold boundary px:", len(bx))
# Kasa fit: x^2+y^2 + D x + E y + F = 0
Mx = np.column_stack([bx, by, np.ones(len(bx))])
bvec = -(bx.astype(float) ** 2 + by.astype(float) ** 2)
sol, *_ = np.linalg.lstsq(Mx, bvec, rcond=None)
D, E, F = sol
cx = -D / 2
cy = -E / 2
rad = math.sqrt(cx * cx + cy * cy - F)
print("gold disk circle fit: center=(%.3f, %.3f) radius=%.3f  (n=%d)" % (cx, cy, rad, len(bx)))
resid = np.hypot(bx - cx, by - cy) - rad
print("  radius resid: mean=%.3f std=%.3f min=%.3f max=%.3f" % (resid.mean(), resid.std(), resid.min(), resid.max()))

# same for all-colored boundary
colmask = np.zeros(a.shape[:2], bool)
colmask[ys, xs] = True
nb2 = np.zeros_like(colmask)
nb2[1:, :] |= colmask[:-1, :]
nb2[:-1, :] |= colmask[1:, :]
nb2[:, 1:] |= colmask[:, :-1]
nb2[:, :-1] |= colmask[:, 1:]
bnd2 = colmask & ~nb2
by2, bx2 = np.nonzero(bnd2)
M2 = np.column_stack([bx2, by2, np.ones(len(bx2))])
b2 = -(bx2.astype(float) ** 2 + by2.astype(float) ** 2)
sol2, *_ = np.linalg.lstsq(M2, b2, rcond=None)
D2, E2, F2 = sol2
print("all-colored circle fit: center=(%.3f, %.3f) radius=%.3f (n=%d)" %
      (-D2 / 2, -E2 / 2, math.sqrt((-D2 / 2) ** 2 + (-E2 / 2) ** 2 - F2), len(bx2)))

# cream (b-symbol?) geometry: centroid + bbox already above; also its own circle fit
cm = np.zeros(a.shape[:2], bool)
cm[ys[cream], xs[cream]] = True
print("cream centroid=(%.3f,%.3f)" % (xs[cream].mean(), ys[cream].mean()))

# ASCII render of coin: G=gold, C=cream, o=other-opaque, space=transparent
x0, y0 = 930, 940
print("coin ASCII (x 930..1120 step2, y 940..1130 step3):")
for yy in range(y0, 1130, 3):
    line = ""
    for xx in range(x0, 1120, 2):
        if colmask[yy, xx]:
            line += "C" if cm[yy, xx] else "G"
        elif op[yy, xx]:
            line += "o"
        else:
            line += " "
    print(line)

# ---- radial edge profile of ALL colored pixels (incl. semi-transparent) ----
col2 = (A > 0) & ((R != G) | (G != B))
ys2, xs2 = np.nonzero(col2)
cx0, cy0 = 1023.5, 1029.0
rr2 = np.hypot(xs2 - cx0, ys2 - cy0)
th2 = (np.degrees(np.arctan2(xs2 - cx0, -(ys2 - cy0)))) % 360  # clockwise from north
print("\nradial edge profile (max radius per 10-deg sector, all colored px):")
edge = []
for a0 in range(0, 360, 10):
    m = (th2 >= a0) & (th2 < a0 + 10)
    if m.any():
        edge.append((a0, float(rr2[m].max())))
print(edge)
rv = np.array([e[1] for e in edge])
print("edge radius: mean=%.2f std=%.2f min=%.2f max=%.2f" % (rv.mean(), rv.std(), rv.min(), rv.max()))

# ---- clean cream-mask render (coin interior only, y<1100) ----
print("\ncream mask render (x 990..1050, y 980..1100, 1px):")
for yy in range(980, 1100, 2):
    line = ""
    for xx in range(990, 1050):
        line += "C" if (cm[yy, xx]) else ("." if colmask[yy, xx] else " ")
    print("%4d %s" % (yy, line))

# ---- independent spiral fit from centroids ----
cells = json.load(open(r"C:\Users\CCX\AppData\Local\Temp\opencode\phy-ci\data\cells256.json"))
P = np.array([[c["cx"], c["cy"]] for c in cells])
kk = np.array([(c["pos"] - 1) // 2 for c in cells], float)
def loss(t0, inc, B0, C0, CX, CY):
    th = np.radians(t0 + inc * kk)
    rr = B0 + C0 * np.sqrt(kk + 0.5)
    px = CX + rr * np.sin(th)
    py = CY - rr * np.cos(th)
    return float(np.mean((px - P[:, 0]) ** 2 + (py - P[:, 1]) ** 2))
cur = [90.0501, 49.73946, 50.6057, 75.4179, 1023.90, 1017.96]
best = loss(*cur)
steps = [0.5, 0.5, 2.0, 2.0, 2.0, 2.0]
for it in range(2000):
    improved = False
    for i in range(6):
        for sgn in (1, -1):
            cand = list(cur)
            cand[i] += sgn * steps[i]
            l = loss(*cand)
            if l < best - 1e-12:
                best, cur, improved = l, cand, True
    if not improved:
        steps = [s / 2 for s in steps]
        if max(steps) < 1e-5:
            break
print("\nspiral fit from centroids: t0=%.4f inc=%.6f B0=%.4f C0=%.4f CX=%.3f CY=%.3f  mse=%.4f" %
      (cur[0], cur[1], cur[2], cur[3], cur[4], cur[5], best))
print("  per-axis rms: %.3f px" % math.sqrt(best))
