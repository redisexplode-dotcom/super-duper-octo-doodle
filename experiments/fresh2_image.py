"""Fresh angle 2: direct image forensics.

Questions:
 1) Where are the non-gray (R!=G or G!=B) pixels? Coin? Skin-tone emojis? Scattered?
 2) What is the exact color palette of the colored pixels?
 3) Coin geometry: bbox, radius, internal structure, gray level, any marks.
 4) mean_gray distribution: quantized clusters (tone levels)?
 5) Cell 232 (distorted/cracking face) region crop stats.
"""
import json
import collections
import numpy as np
from PIL import Image

IMG = r"C:\Users\CCX\AppData\Local\Temp\opencode\phy_orig_check.png"
im = Image.open(IMG)
print("mode:", im.mode, "size:", im.size)
a = np.array(im.convert("RGBA")).astype(np.int32)
H, W = a.shape[:2]
R, G, B, A = a[..., 0], a[..., 1], a[..., 2], a[..., 3]
print("alpha uniq:", np.unique(A)[:10], "..." if len(np.unique(A)) > 10 else "")

gray = (R == G) & (G == B)
print("gray fraction:", gray.mean())
col = ~gray
ys, xs = np.nonzero(col)
print("colored px:", len(xs))
if len(xs):
    print("colored bbox: x[%d,%d] y[%d,%d]" % (xs.min(), xs.max(), ys.min(), ys.max()))
    # cluster by coarse 64x64 grid
    grid = collections.Counter(((y // 64) * 32 + (x // 64)) for y, x in zip(ys, xs))
    top = grid.most_common(20)
    print("top 64px-grid cells (gy*32+gx, count):")
    for k, v in top:
        print("   gy=%d gx=%d n=%d" % (k // 32, k % 32, v))
    # palette of colored pixels
    pal = collections.Counter(map(tuple, a[col][:, :3].tolist()))
    print("distinct colored colors:", len(pal))
    for c, n in pal.most_common(25):
        print("   RGB%s x%d" % (c, n))

# center coin: look at a 400x400 box around center
cy, cx = 1024, 1024
box = a[cy - 200:cy + 200, cx - 200:cx + 200]
# background guess: corner pixel
print("corner RGB:", a[5, 5, :3].tolist(), a[2040, 2040, :3].tolist())
# coin = pixels differing from background near center
bg = a[5, 5, :3]
d = np.abs(box[:, :, :3] - bg).sum(axis=2)
m = d > 30
ys2, xs2 = np.nonzero(m)
if len(xs2):
    print("near-center non-bg bbox: x[%d,%d] y[%d,%d] n=%d" % (xs2.min(), xs2.max(), ys2.min(), ys2.max(), len(xs2)))
    rr = np.hypot(xs2 - 200, ys2 - 200)
    print("radius percentiles:", np.percentile(rr, [10, 50, 90, 99]).tolist())
    # mean color of coin core
    core = rr < 60
    print("core(mean r<60) mean RGB:", box[:, :, :3][core].mean(axis=0).tolist() if core.any() else None)
    # gray levels inside coin bbox
    coinpx = box[m]
    gg = collections.Counter((coinpx[:, 0] // 16 * 16).tolist())
    print("coin R//16 hist top:", gg.most_common(12))

# full-image gray histogram (luma of gray px)
lum = (R[gray] * 299 + G[gray] * 587 + B[gray] * 114) // 1000
hist = np.bincount(lum, minlength=256)
peaks = np.argsort(hist)[::-1][:20]
print("top gray levels (val,count):", sorted([(int(v), int(hist[v])) for v in peaks], key=lambda t: -t[1])[:20])

# cells256: join with image
cells = json.load(open(r"C:\Users\CCX\AppData\Local\Temp\opencode\phy-ci\data\cells256.json"))
# mean_gray clustering
mg = np.array([c["mean_gray"] for c in cells if c["mean_gray"] is not None])
print("mean_gray: n=%d min=%.1f max=%.1f" % (len(mg), mg.min(), mg.max()))
hist2 = np.bincount((mg // 8 * 8).astype(int), minlength=32)
print("mean_gray //8 hist:", [(int(i * 8), int(v)) for i, v in enumerate(hist2) if v])

# per-cell colored pixel count (do colored px align with skin-tone emojis?)
sel_tone = [c for c in cells if "skin tone" in (c.get("name") or "")]
print("cells with 'skin tone' in name:", len(sel_tone))
tot_col_in = 0
for c in cells:
    x0, y0 = int(c["cx"]) - 30, int(c["cy"]) - 30
    sub = col[max(0, y0):y0 + 60, max(0, x0):x0 + 60]
    c["_col"] = int(sub.sum())
    tot_col_in += c["_col"]
print("colored px inside cell boxes (60x60):", tot_col_in)
top_col = sorted(cells, key=lambda c: -c["_col"])[:15]
for c in top_col:
    print("   pos=%d col=%d name=%s tone=%s" % (c["pos"], c["_col"], c["name"], "skin tone" in (c.get("name") or "")))
