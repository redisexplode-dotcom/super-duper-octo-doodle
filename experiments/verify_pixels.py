"""Independent pixel verification of the crack.

Two checks:
 1. Re-segment all glyph ink from phy_orig_check.png (connected components of
    alpha>0, coin excluded) and re-measure centroids WITHOUT using cells256.json
    cx/cy. Match each segmented blob to the nearest claimed glyph; report how
    well independent centroids agree with the transcription's cx/cy.
 2. For each of the 10 crack slots, measure ink around the CANONICAL slot
    position and report which glyph blob (if any) sits there, plus ink at the
    claimed-slot position, to show the glyph physically occupies the other slot.
"""
import json, math, os
import numpy as np
from PIL import Image
from scipy import ndimage

ROOT = r"C:\Users\CCX\AppData\Local\Temp\opencode\phy-ci"
IMG = r"C:\Users\CCX\AppData\Local\Temp\opencode\phy_orig_check.png"
cells = json.load(open(os.path.join(ROOT, "data", "cells256.json"), encoding="utf-8"))
phys = json.load(open(os.path.join(ROOT, "data", "cells256_physical.json"), encoding="utf-8"))
a = np.array(Image.open(IMG)).astype(np.int32)
A = a[..., 3]
ink = A > 0
print("ink px total:", int(ink.sum()))

# ---- coin exclusion: flood the big central blob ------------------------------
# label all ink components
lab, n = ndimage.label(ink)
print("connected components:", n)
sizes = ndimage.sum(ink, lab, range(1, n + 1))
cents = ndimage.center_of_mass(ink, lab, range(1, n + 1))  # (y,x)
# coin = component whose centroid is nearest image center AND large
cy0, cx0 = 1024.0, 1024.0
d_center = [math.hypot(c[1] - cx0, c[0] - cy0) for c in cents]
order = np.argsort(d_center)
print("largest components near center:")
for i in order[:6]:
    print(f"   comp {i+1}: size={int(sizes[i]):7d} centroid=({cents[i][1]:.0f},{cents[i][0]:.0f}) d_center={d_center[i]:.0f}")

# Build a "not coin" mask: exclude components that are large and central (the coin)
coin_labels = set()
for i in range(n):
    if sizes[i] > 20000 and d_center[i] < 160:
        coin_labels.add(i + 1)
print("coin component labels excluded:", coin_labels, "sizes:", [int(sizes[l-1]) for l in coin_labels])
glyph_ink = ink & ~np.isin(lab, list(coin_labels)) if coin_labels else ink
lab2, n2 = ndimage.label(glyph_ink)
sizes2 = ndimage.sum(glyph_ink, lab2, range(1, n2 + 1))
cents2 = ndimage.center_of_mass(glyph_ink, lab2, range(1, n2 + 1))
print("glyph components after coin removal:", n2)

# blob list (area, centroid x,y)
blobs = [(int(sizes2[i]), cents2[i][1], cents2[i][0]) for i in range(n2) if sizes2[i] >= 40]
print("blobs with area>=40:", len(blobs))

# ---- match each claimed glyph to nearest blob --------------------------------
print("\n== INDEPENDENT CENTROID vs cells256 cx/cy ==")
dists = []
worst = []
for c in cells:
    best = min(blobs, key=lambda b: (b[1] - c["cx"]) ** 2 + (b[2] - c["cy"]) ** 2)
    d = math.hypot(best[1] - c["cx"], best[2] - c["cy"])
    dists.append(d)
    worst.append((d, c["pos"], c["name"][:30], best[0]))
dists = np.array(dists)
print(f"  match dist: median={np.median(dists):.2f}px mean={dists.mean():.2f}px "
      f"p90={np.percentile(dists,90):.2f} max={dists.max():.2f}")
worst.sort(reverse=True)
print("  worst 12 matches (glyph may be merged/split by segmentation):")
for d, p, nm, ar in worst[:12]:
    print(f"    pos {p:3d} dist {d:6.1f}px blob_area={ar:6d}  {nm}")

# ---- crack slot ink census ----------------------------------------------------
# reuse fitted model from make_physical (recompute quickly)
CX = CY = 1024.0
model = json.load(open(os.path.join(ROOT, "results", "lattice_model.json")))["model"]
def slot_xy(pn, side):
    m = model[side]; kk = pn - 8
    bear = (m["b0"] - m["step"] * kk) % 360.0
    rad = m["B0"] + m["C0"] * math.sqrt(kk + 0.5)
    return CX + rad * math.sin(math.radians(bear)), CY - rad * math.cos(math.radians(bear)), bear, rad

def ink_window(x, y, r=34):
    x0, x1 = int(x - r), int(x + r); y0, y1 = int(y - r), int(y + r)
    w = glyph_ink[max(0,y0):y1, max(0,x0):x1]
    return int(w.sum())

CRACK = [(100,"A"),(100,"B"),(101,"A"),(101,"B"),(102,"A"),(102,"B"),
         (108,"A"),(108,"B"),(109,"A"),(109,"B")]
by_phys = {(c["pair_n"], c["side"]): c for c in phys}
by_claim = {(c["pair_n"], c["side"]): c for c in cells}
print("\n== CRACK SLOT INK CENSUS (ink in r=34 window at canonical slot pos) ==")
for pn, side in CRACK:
    sx, sy, bear, rad = slot_xy(pn, side)
    ink_here = ink_window(sx, sy)
    # which glyph blob is nearest this slot?
    nb = min(blobs, key=lambda b: (b[1]-sx)**2 + (b[2]-sy)**2)
    nd = math.hypot(nb[1]-sx, nb[2]-sy)
    # find which claimed pos that blob is nearest to
    claimed_glyph = min(cells, key=lambda c: (c["cx"]-nb[1])**2 + (c["cy"]-nb[2])**2)
    phys_glyph = by_phys.get((pn, side))
    print(f"  slot {pn}{side} ({sx:.0f},{sy:.0f}) r={rad:.0f}: ink={ink_here:5d} | "
          f"nearest blob dist={nd:5.1f}px ~pos{claimed_glyph['pos']:3d}({claimed_glyph['name'][:20]}) | "
          f"physical-occupant=pos{phys_glyph['pos'] if phys_glyph else '?'}")