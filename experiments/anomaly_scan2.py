"""Scan 2: aid/unicode permutations, stray color pixels, coin geometry, angle convention."""
import json, os, math
from collections import Counter
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
IMG = r"C:\Users\CCX\AppData\Local\Temp\opencode\phy_orig_check.png"

cells = json.load(open(os.path.join(ROOT, "data", "cells256.json"), encoding="utf-8"))
a = np.array(Image.open(IMG)).astype(np.int32)
R, G, B, A = a[..., 0], a[..., 1], a[..., 2], a[..., 3]
mx = a[..., :3].max(axis=2); mn = a[..., :3].min(axis=2)
sat = mx - mn

print("== AID ==")
aids = [c["aid"] for c in cells]
print("aid min/max:", min(aids), max(aids), "unique:", len(set(aids)))
ca = Counter(aids)
print("aids appearing >1:", {k: v for k, v in ca.items() if v > 1})
missing = sorted(set(range(0, 257)) - set(aids))
print("missing in 0..256:", missing)
print("aid=256 at pos:", [c["pos"] for c in cells if c["aid"] == 256])

print("\n== UNICODE duplicates ==")
uc = Counter(c["unicode"] for c in cells)
for k, v in uc.items():
    if v > 1:
        poss = [(c["pos"], c["name"][:40]) for c in cells if c["unicode"] == k]
        print(f"  {k} x{v}: {poss}")

print("\n== stray colored pixels (sat 1..9) ==")
ys, xs = np.nonzero((sat >= 1) & (sat < 10))
print("count:", len(xs))
if len(xs):
    # distance from coin center
    d = np.hypot(xs - 1023.5, ys - 1023.5)
    print("  dist from center: min %.0f max %.0f, frac<200: %.3f" % (d.min(), d.max(), (d < 200).mean()))
    far = d >= 200
    print("  far px count:", far.sum())
    if far.sum():
        grid = Counter(((y // 256) * 8 + (x // 256)) for y, x in zip(ys[far], xs[far]))
        print("  far coarse grid:", dict(sorted(grid.items())))

print("\n== COIN geometry ==")
# coin = gold pixels; also check alpha==255 disk vs gold disk
gold = (sat >= 30) & (R > B)
ys, xs = np.nonzero(gold)
cx0, cy0 = xs.mean(), ys.mean()
print("gold centroid:", round(cx0, 2), round(cy0, 2), "n=", len(xs))
rr = np.hypot(xs - cx0, ys - cy0)
print("gold radius: mean %.1f  p5 %.1f p50 %.1f p95 %.1f max %.1f" % (rr.mean(), *np.percentile(rr, [5, 50, 95]), rr.max()))
# alpha disk near center
yy, xx = np.mgrid[0:2048, 0:2048]
dc = np.hypot(xx - 1023.5, yy - 1023.5)
for rad in (80, 84, 86, 88, 90, 95):
    ring = (dc >= rad - 1) & (dc < rad + 1)
    print(f"  ring r={rad}: alpha>0 {(A[ring]>0).sum():4d} alpha==255 {(A[ring]==255).sum():4d} gold {(gold[ring]).sum():4d}")
# left vs right edge of coin along horizontal through centroid
row = int(round(cy0))
line = A[row, 900:1150]
nz = np.nonzero(line > 0)[0]
print("row", row, "alpha>0 x-range:", 900 + nz.min(), 900 + nz.max())
gl = np.nonzero(gold[row, 900:1150])[0]
print("row gold x-range:", 900 + gl.min(), 900 + gl.max())
col = int(round(cx0))
lineA = A[900:1160, col]
nz = np.nonzero(lineA > 0)[0]
print("col", col, "alpha>0 y-range:", 900 + nz.min(), 900 + nz.max())
gl = np.nonzero(gold[900:1160, col])[0]
print("col gold y-range:", 900 + gl.min(), 900 + gl.max())
# alpha profile: does alpha==255 region differ from alpha>0 region on right edge?
print("alpha==255 bbox x:", np.nonzero((A == 255).any(axis=0))[0].min(), np.nonzero((A == 255).any(axis=0))[0].max())
sub = (A == 255)[900:1160, 900:1160]
xs255 = np.nonzero(sub.any(axis=0))[0]
ys255 = np.nonzero(sub.any(axis=1))[0]
print("central alpha255 bbox x:", 900 + xs255.min(), 900 + xs255.max(), " y:", 900 + ys255.min(), 900 + ys255.max())
sub2 = (A > 0)[900:1160, 900:1160]
xsA = np.nonzero(sub2.any(axis=0))[0]
ysA = np.nonzero(sub2.any(axis=1))[0]
print("central alpha>0  bbox x:", 900 + xsA.min(), 900 + xsA.max(), " y:", 900 + ysA.min(), 900 + ysA.max())

print("\n== ANGLE convention ==")
# stored angle vs atan2 variants, several center candidates
for cx_c, cy_c in ((1023.5, 1023.5), (1024, 1024), (1023.5, 1032.5)):
    errs = []
    for c in cells[:20]:
        ang = math.degrees(math.atan2(cy_c - c["cy"], c["cx"] - cx_c)) % 360  # y-up, CCW
        e = (c["angle_deg"] - ang + 180) % 360 - 180
        errs.append(e)
    print(f"center ({cx_c},{cy_c}) y-up CCW: mean err {np.mean(errs):+.2f} std {np.std(errs):.2f}")
# maybe angle measured from -90 (up)? pos1 angle 0.26 with cy above center -> up = 0
for cx_c, cy_c in ((1023.5, 1023.5), (1024, 1024)):
    errs = []
    for c in cells[:40]:
        ang = math.degrees(math.atan2(c["cx"] - cx_c, cy_c - c["cy"])) % 360  # 0=up, CW
        e = (c["angle_deg"] - ang + 180) % 360 - 180
        errs.append(e)
    print(f"center ({cx_c},{cy_c}) 0=up CW: mean err {np.mean(errs):+.2f} std {np.std(errs):.2f}")
