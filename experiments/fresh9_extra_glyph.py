"""Fresh angle 9: is there a HIDDEN extra glyph in the image?

- connected components of opaque ink (alpha>128)
- ink not explained by the 256 cell boxes / coin box
- anything outside the spiral's max radius
"""
import json
import math
import collections
import numpy as np
from PIL import Image
from scipy import ndimage

im = Image.open(r"C:\Users\CCX\AppData\Local\Temp\opencode\phy_orig_check.png").convert("RGBA")
a = np.array(im).astype(np.int32)
A = a[..., 3]
ink = A > 128
print("ink px (alpha>128):", ink.sum())

lab, n = ndimage.label(ink, structure=np.ones((3, 3)))
print("connected components (8-conn):", n)
sizes = ndimage.sum(ink, lab, range(1, n + 1))
print("component size distribution: min=%d max=%d" % (sizes.min(), sizes.max()))
hist = collections.Counter()
for s in sizes:
    hist[int(s) // 100 * 100] += 1
print("size histogram (100px bins):", sorted(hist.items()))

cells = json.load(open(r"C:\Users\CCX\AppData\Local\Temp\opencode\phy-ci\data\cells256.json"))
# coin box from EMT: (962,963,123,123)
coin_box = (962, 963, 123, 123)

# for each component: centroid, bbox; is it near a cell centroid? is it the coin?
cellset = {(c["pos"]): (c["cx"], c["cy"]) for c in cells}
comps = []
for i in range(1, n + 1):
    m = lab == i
    ys, xs = np.nonzero(m)
    comps.append((i, len(xs), xs.mean(), ys.mean(), xs.min(), xs.max(), ys.min(), ys.max()))

# assign components to cells by centroid proximity (<40px)
unexplained = []
for (i, sz, cx, cy, x0, x1, y0, y1) in comps:
    # coin?
    if 962 - 20 <= cx <= 962 + 123 + 20 and 963 - 20 <= cy <= 963 + 123 + 20:
        continue
    best, bd = None, 1e9
    for p, (px, py) in cellset.items():
        dd = math.hypot(px - cx, py - cy)
        if dd < bd:
            best, bd = p, dd
    if bd > 45:
        unexplained.append((i, sz, cx, cy, x0, x1, y0, y1, best, bd))
    # also: component far from ALL cells if bd large
print("\ncomponents not within 45px of any cell centroid (and not coin):", len(unexplained))
for t in sorted(unexplained, key=lambda t: -t[1])[:20]:
    print("   comp=%d size=%d centroid=(%.1f,%.1f) bbox x[%d,%d] y[%d,%d] nearest_cell=%s d=%.1f" % t)

# ink outside spiral max radius (908 + margin) from (1024,1024)
ys, xs = np.nonzero(ink)
rr = np.hypot(xs - 1024, ys - 1024)
far = rr > 960
print("\nink px beyond r=960 from center:", far.sum())
if far.sum():
    fy, fx = ys[far], xs[far]
    print("   far ink bbox x[%d,%d] y[%d,%d]" % (fx.min(), fx.max(), fy.min(), fy.max()))
    fl, fn = ndimage.label(far, structure=np.ones((3, 3)))
    print("   far components:", fn)
    for i in range(1, fn + 1):
        m = fl == i
        yy, xx = np.nonzero(m)
        print("      far comp %d: n=%d centroid=(%.1f,%.1f)" % (i, m.sum(), xx.mean(), yy.mean()))

# also: cells whose box region has anomalously low/high ink (double glyphs?)
ink_per_cell = []
for c in cells:
    x0, y0 = int(c["cx"]) - 33, int(c["cy"]) - 33
    sub = ink[max(0, y0):y0 + 66, max(0, x0):x0 + 66]
    ink_per_cell.append((c["pos"], int(sub.sum())))
vals = sorted(v for _, v in ink_per_cell)
print("\nper-cell ink (66x66 box): min=%d p5=%d med=%d p95=%d max=%d" %
      (vals[0], vals[len(vals) // 20], vals[len(vals) // 2], vals[-len(vals) // 20], vals[-1]))
low = [t for t in ink_per_cell if t[1] < vals[len(vals) // 40]]
high = [t for t in ink_per_cell if t[1] > vals[-len(vals) // 40]]
print("lowest-ink cells:", low)
print("highest-ink cells:", high)
