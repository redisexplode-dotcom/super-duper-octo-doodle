"""Fresh angle 3: alpha structure, coin fit, per-cell grey-level anatomy, cell 232."""
import json
import collections
import numpy as np
from PIL import Image

IMG = r"C:\Users\CCX\AppData\Local\Temp\opencode\phy_orig_check.png"
im = Image.open(IMG)
a = np.array(im.convert("RGBA")).astype(np.int32)
H, W = a.shape[:2]
R, G, B, A = a[..., 0], a[..., 1], a[..., 2], a[..., 3]

print("== alpha ==")
au, ac = np.unique(A, return_counts=True)
print("alpha values:", list(zip(au.tolist()[:20], ac.tolist()[:20])))
print("alpha==0 frac:", (A == 0).mean(), "alpha==255 frac:", (A == 255).mean())
opaque = A == 255
print("opaque gray frac:", ((R == G) & (G == B) & opaque).sum() / opaque.sum())

print("== background ==")
# what is under alpha=0? corner
print("corner RGBA:", a[0, 0].tolist(), a[100, 10].tolist())
# distribution of RGB where alpha==255
op = a[opaque]
lum = (op[:, 0] * 299 + op[:, 1] * 587 + op[:, 2] * 114) // 1000
hl = np.bincount(lum, minlength=256)
top = np.argsort(hl)[::-1][:12]
print("top opaque luma:", [(int(v), int(hl[v])) for v in top])

print("== coin ==")
# coin = colored region; fit circle from colored pixels
col = (R != G) | (G != B)
ys, xs = np.nonzero(col)
cx, cy = xs.mean(), ys.mean()
rad = np.hypot(xs - cx, ys - cy)
print("coin colored centroid: (%.2f, %.2f) r_mean=%.2f r_min=%.2f r_max=%.2f n=%d"
      % (cx, cy, rad.mean(), rad.min(), rad.max(), len(xs)))
# radial profile of colored pixels: are they a ring or a disk?
hist_r = np.bincount((rad // 4).astype(int))
print("colored radial hist (r//4:count) nonzero:", [(int(i * 4), int(v)) for i, v in enumerate(hist_r) if v][:30])
# full coin disk: non-(background) near center within r<120
# background = transparent or black; define ink = alpha>0 and (luma varies)
cxi, cyi = int(round(cx)), int(round(cy))
sub = a[cyi - 130:cyi + 130, cxi - 130:cxi + 130]
rr = np.hypot(np.arange(-130, 130)[None, :], np.arange(-130, 130)[:, None])
# ring analysis: mean luma per radius band
luma = (sub[:, :, 0] * 299 + sub[:, :, 1] * 587 + sub[:, :, 2] * 114) // 1000
alpha_s = sub[:, :, 3]
for r0 in range(0, 130, 10):
    m = (rr >= r0) & (rr < r0 + 10) & (alpha_s > 128)
    if m.any():
        print("  band r[%3d,%3d): n=%5d meanLuma=%.1f medLuma=%.1f" %
              (r0, r0 + 10, m.sum(), luma[m].mean(), np.median(luma[m])))
# angular completeness of the colored disk: is any sector missing (emoji overlap)?
colsub = col[cyi - 130:cyi + 130, cxi - 130:cxi + 130]
rrs = np.hypot(np.arange(-130, 130)[None, :], np.arange(-130, 130)[:, None])
disk = (rrs < 80)
ang = (np.degrees(np.arctan2(np.arange(-130, 130)[None, :], -np.arange(-130, 130)[:, None]))) % 360
print("colored fraction per 30-deg sector (disk r<80):")
for a0 in range(0, 360, 30):
    m = disk & (ang >= a0) & (ang < a0 + 30)
    print("   [%3d,%3d): %.3f" % (a0, a0 + 30, colsub[m].mean()))
# ASCII art of coin (downsample 4x)
chars = " .:-=+*#%@"
lu_c = luma
print("coin ASCII (alpha>128, 4x downsample, center r<130):")
vis = np.where(alpha_s > 128, lu_c, -1)
for yy in range(0, 260, 5):
    line = ""
    for xx in range(0, 260, 3):
        v = vis[yy, xx]
        line += " " if v < 0 else chars[min(9, int(v) * 10 // 256)]
    print(line)

print("== cell 232 (distorted face) ==")
cells = json.load(open(r"C:\Users\CCX\AppData\Local\Temp\opencode\phy-ci\data\cells256.json"))
by = {c["pos"]: c for c in cells}
c232 = by[232]
print("cell232:", c232)
x0, y0 = int(c232["cx"]), int(c232["cy"])
crop = a[y0 - 32:y0 + 32, x0 - 32:x0 + 32]
# ASCII art of luma
lu = (crop[:, :, 0] * 299 + crop[:, :, 1] * 587 + crop[:, :, 2] * 114) // 1000
chars = " .:-=+*#%@"
for row in lu[::2, ::2]:
    print("".join(chars[min(9, int(v) * 10 // 256)] for v in row))

print("== per-cell grey anatomy (tone candidates) ==")
# For each cell: 60x60 crop, opaque pixels, distinct luma levels, top flat levels
rows = []
for c in cells:
    x0, y0 = int(c["cx"]), int(c["cy"])
    cr = a[y0 - 30:y0 + 30, x0 - 30:x0 + 30]
    al = cr[:, :, 3] > 128
    if al.sum() < 50:
        rows.append((c["pos"], c["name"], None))
        continue
    lu = (cr[:, :, 0] * 299 + cr[:, :, 1] * 587 + cr[:, :, 2] * 114) // 1000
    vals = lu[al]
    cnt = collections.Counter(vals.tolist())
    # top levels with counts
    top3 = cnt.most_common(3)
    rows.append((c["pos"], c["name"], top3, int(cnt.most_common(1)[0][1]) / max(1, al.sum())))
# show tone vs non-tone contrast
import statistics
tone_rows = [r for r in rows if r[2] and "skin tone" in (r[1] or "")]
nt_rows = [r for r in rows if r[2] and "skin tone" not in (r[1] or "")]
print("tone cells: n=%d; top-level value distribution:" % len(tone_rows))
tl = collections.Counter(r[2][0][0] for r in tone_rows)
print(sorted(tl.items())[:40])
print("non-tone cells top-level distribution (first 40):")
nl = collections.Counter(r[2][0][0] for r in nt_rows)
print(sorted(nl.items())[:40])
