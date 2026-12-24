"""Fresh angle 23: spatial structure of the far faint-alpha pixels."""
import io
import sys
import math

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
import numpy as np
from PIL import Image
from scipy import ndimage

im = Image.open(r"C:\Users\CCX\AppData\Local\Temp\opencode\phy_orig_check.png").convert("RGBA")
a = np.array(im).astype(np.int32)
A = a[..., 3]
ink = A > 128
faint = (A > 0) & (A <= 128)
dist = ndimage.distance_transform_edt(~ink)
far = faint & (dist > 6)
ys, xs = np.nonzero(far)
print("far faint px:", len(xs))

# density map 32x32 blocks of 64px
H, W = A.shape
grid = np.zeros((32, 32), int)
for y, x in zip(ys, xs):
    grid[y // 64, x // 64] += 1
print("density map (64px blocks, values = count):")
for r in range(32):
    print("".join("%4d" % v if v else "   ." for v in grid[r]))

# radial distribution from center
rr = np.hypot(xs - 1024, ys - 1024)
print("\nradial hist (100px bins):")
hist = np.bincount((rr // 100).astype(int), minlength=20)
for i, v in enumerate(hist):
    if v:
        print("  r[%4d,%4d): %d" % (i * 100, i * 100 + 100, v))

# angular distribution
th = (np.degrees(np.arctan2(xs - 1024, -(ys - 1024)))) % 360
print("\nangular hist (30-deg bins):")
hist2 = np.bincount((th // 30).astype(int), minlength=12)
for i, v in enumerate(hist2):
    print("  [%3d,%3d): %d" % (i * 30, i * 30 + 30, v))

# alpha-value spatial correlation: do alpha-1 pixels sit closer to ink than alpha-12?
for lo, hi in ((1, 2), (3, 6), (7, 12), (13, 128)):
    m = far & (A >= lo) & (A <= hi)
    if m.sum():
        d = dist[m]
        print("alpha[%2d,%3d]: n=%6d dist-to-ink mean=%.1f max=%.1f" % (lo, hi, m.sum(), d.mean(), d.max()))

# nearest faint pixel to a few random far locations -- is it a coherent blob?
lab, n = ndimage.label(far, structure=np.ones((3, 3)))
sizes = ndimage.sum(far, lab, range(1, n + 1))
print("\nfar-faint connected components:", n, "largest:", int(sizes.max()), "median:", int(np.median(sizes)))
big = np.argsort(sizes)[::-1][:8]
for i in big:
    m = lab == i + 1
    yy, xx = np.nonzero(m)
    print("   comp %d: n=%d centroid=(%.0f,%.0f) bbox x[%d,%d] y[%d,%d]" %
          (i + 1, m.sum(), xx.mean(), yy.mean(), xx.min(), xx.max(), yy.min(), yy.max()))
