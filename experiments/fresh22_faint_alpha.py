"""Fresh angle 22: faint-alpha forensics.

Are ALL alpha in (0,128) pixels adjacent to ink (anti-aliasing halos), or does a
hidden faint layer exist far from cells/coin? Also: gray vs colored in the faint
band; any structure in alpha==1..255 away from glyphs.
"""
import io
import sys
import math
import json

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
import numpy as np
from PIL import Image
from scipy import ndimage

im = Image.open(r"C:\Users\CCX\AppData\Local\Temp\opencode\phy_orig_check.png").convert("RGBA")
a = np.array(im).astype(np.int32)
A = a[..., 3]
ink = A > 128
faint = (A > 0) & (A <= 128)
print("ink px:", ink.sum(), "faint px:", faint.sum())

# distance transform: distance of each faint px to nearest ink px
dist_to_ink = ndimage.distance_transform_edt(~ink)
fd = dist_to_ink[faint]
print("faint px distance-to-ink: max=%.2f mean=%.2f p99=%.2f p999=%.2f" %
      (fd.max(), fd.mean(), np.percentile(fd, 99), np.percentile(fd, 99.9)))
far = faint & (dist_to_ink > 6)
print("faint px >6px from any ink:", far.sum())
if far.sum():
    ys, xs = np.nonzero(far)
    print("   bbox x[%d,%d] y[%d,%d]" % (xs.min(), xs.max(), ys.min(), ys.max()))
    # are they near cells?
    cells = json.load(open(r"C:\Users\CCX\AppData\Local\Temp\opencode\phy-ci\data\cells256.json"))
    far_from_cells = 0
    sample = list(zip(ys[:: max(1, len(ys) // 2000)], xs[:: max(1, len(xs) // 2000)]))
    for y, x in sample:
        dmin = min(math.hypot(c["cx"] - x, c["cy"] - y) for c in cells)
        if dmin > 45 and math.hypot(x - 1023.5, y - 1033) > 100:
            far_from_cells += 1
    print("   sampled far-from-cell AND far-from-coin: %d / %d" % (far_from_cells, len(sample)))
    # alpha values of far faint px
    av = collections = {}
    import collections as coll
    av = coll.Counter(A[far].tolist())
    print("   far faint alpha value counts:", av.most_common(12))

# alpha==255 pixels: any outside cells+coin? (solid hidden marks?)
solid = A == 255
print("\nsolid (alpha=255) px:", solid.sum())
d2 = ndimage.distance_transform_edt(~ink)  # ink includes solid
# check gray vs colored among solid
R, G, B = a[..., 0], a[..., 1], a[..., 2]
colored_solid = solid & ((R != G) | (G != B))
print("solid colored px:", colored_solid.sum(), "(coin expected ~11k)")
ys, xs = np.nonzero(colored_solid)
if len(xs):
    print("   solid colored bbox x[%d,%d] y[%d,%d]" % (xs.min(), xs.max(), ys.min(), ys.max()))

# any RGB structure among alpha==0? (RGB values under transparency)
zero = A == 0
rgb0 = a[zero]
uniq = np.unique(rgb0[:, :3], axis=0)
print("\nalpha=0 px:", zero.sum(), "distinct RGB under transparency:", len(uniq))
if len(uniq) <= 12:
    for u in uniq[:12]:
        print("   ", u.tolist(), int((rgb0[:, :3] == u).all(axis=1).sum()))
