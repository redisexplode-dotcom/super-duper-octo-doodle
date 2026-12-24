"""Fresh angle 5: the structure south of the coin + connected components of colored px."""
import collections
import numpy as np
from PIL import Image

im = Image.open(r"C:\Users\CCX\AppData\Local\Temp\opencode\phy_orig_check.png").convert("RGBA")
a = np.array(im).astype(np.int32)
R, G, B, A = a[..., 0], a[..., 1], a[..., 2], a[..., 3]

col = (A > 0) & ((R != G) | (G != B))
print("total colored:", col.sum())

# connected components (8-connectivity) via simple BFS on downsample? do scipy-free label
try:
    from scipy import ndimage
    lab, n = ndimage.label(col, structure=np.ones((3, 3)))
    print("components:", n)
    sizes = ndimage.sum(col, lab, range(1, n + 1))
    order = np.argsort(sizes)[::-1]
    for i in order[:10]:
        comp = (lab == i + 1)
        ys, xs = np.nonzero(comp)
        print("  comp %d: n=%d centroid=(%.1f,%.1f) bbox x[%d,%d] y[%d,%d]" %
              (i + 1, int(sizes[i]), xs.mean(), ys.mean(), xs.min(), xs.max(), ys.min(), ys.max()))
except ImportError:
    print("no scipy; manual")
    lab = None

# palette of colored pixels per component-ish region: coin (y<1085) vs south (y>=1085)
ys, xs = np.nonzero(col)
rgb = a[col]
north = ys < 1085
south = ~north
def palette_summary(mask, name):
    sub = rgb[mask]
    if len(sub) == 0:
        print(name, "empty")
        return
    # hue-ish bucket: R>B gold vs other
    goldish = (sub[:, 0].astype(int) - sub[:, 2]) > 15
    print("%s: n=%d goldish=%d (%.1f%%) meanRGB=%s" %
          (name, len(sub), goldish.sum(), 100 * goldish.mean(), sub.mean(axis=0).round(1).tolist()))
    # top colors
    cnt = collections.Counter(map(tuple, sub.tolist()))
    print("   top colors:", cnt.most_common(8))
palette_summary(north, "north(coin)")
palette_summary(south, "south(<1085 excluded? no: y>=1085)")

# 1:1 render x 940..1110, y 1040..1180 : G=gold-ish colored, C=cream, g=gray opaque, .=semi, ' '=transp
print("\nrender x940..1110 y1040..1180 (G=gold-col, C=cream, g=gray-op, ,=semi-col, '=semi-gray, space=transp)")
for yy in range(1040, 1180, 2):
    line = ""
    for xx in range(940, 1110):
        r, g, b, al = a[yy, xx]
        isc = (r != g) or (g != b)
        if al == 0:
            line += " "
        elif al < 128:
            line += "," if isc else "'"
        else:
            if isc and (int(r) - int(b)) > 15:
                line += "G"
            elif isc and min(r, g, b) > 170:
                line += "C"
            elif isc:
                line += "g"  # colored but not gold/cream
            else:
                line += "g" if al > 128 else ","
    print("%4d|%s" % (yy, line))

# what gray emojis are near the south structure? cell centroids within r<160 of (1024,1024)
import json, math
cells = json.load(open(r"C:\Users\CCX\AppData\Local\Temp\opencode\phy-ci\data\cells256.json"))
near = [(c["pos"], c["name"], c["cx"], c["cy"], c["radius"], c["angle_deg"]) for c in cells
        if math.hypot(c["cx"] - 1024, c["cy"] - 1024) < 170]
print("\ncells within 170px of center:")
for t in sorted(near, key=lambda t: t[4]):
    print("   pos=%3d r=%6.1f ang=%6.2f (%.1f,%.1f) %s" % (t[0], t[4], t[5], t[2], t[3], t[1]))
