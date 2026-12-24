"""Recon: image mode/channels + cells256.json structure summary."""
import json, os, math
from collections import Counter
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
IMG = r"C:\Users\CCX\AppData\Local\Temp\opencode\phy_orig_check.png"

im = Image.open(IMG)
print("mode:", im.mode, "size:", im.size, "info keys:", list(im.info.keys()))
a = np.array(im)
print("array shape/dtype:", a.shape, a.dtype)
if a.ndim == 3:
    print("R==G:", bool((a[...,0]==a[...,1]).all()), "G==B:", bool((a[...,1]==a[...,2]).all()))
    if a.shape[2] == 4:
        al = a[...,3]
        print("alpha min/max/uniq(first5):", al.min(), al.max(), np.unique(al)[:5])

cells = json.load(open(os.path.join(ROOT, "data", "cells256.json"), encoding="utf-8"))
print("n cells:", len(cells))
print("pair_n range:", cells[0]["pair_n"], "..", cells[-1]["pair_n"])
print("sides:", Counter(c["side"] for c in cells))
print("mean_gray_src:", Counter(c.get("mean_gray_src", "<missing>") for c in cells))
print("cells missing mean_gray_src:", [c["pos"] for c in cells if "mean_gray_src" not in c][:20])
print("med_gray null count:", sum(1 for c in cells if c["med_gray"] is None))

g = np.array([c["mean_gray"] for c in cells])
print("mean_gray: min %.2f max %.2f mean %.2f std %.2f" % (g.min(), g.max(), g.mean(), g.std()))
# histogram of mean_gray, coarse
hist, edges = np.histogram(g, bins=32, range=(0,256))
for h, e0, e1 in zip(hist, edges[:-1], edges[1:]):
    print(f"  {e0:6.1f}-{e1:6.1f}: {'#'*h} {h}")

# duplicate mean_gray values?
cnt = Counter(round(c["mean_gray"], 6) for c in cells)
dups = {k: v for k, v in cnt.items() if v > 1}
print("duplicate mean_gray values:", len(dups))
for k, v in sorted(dups.items())[:20]:
    poss = [c["pos"] for c in cells if round(c["mean_gray"], 6) == k]
    print("   ", k, "x", v, "at pos", poss)

# tone modifier distribution
TONES = {"1F3FB":1,"1F3FC":2,"1F3FD":3,"1F3FE":4,"1F3FF":5}
tc = Counter()
for c in cells:
    ps = c["unicode"].split("-")
    ts = tuple(sorted(TONES[p] for p in ps if p in TONES))
    tc[ts] += 1
print("tone combos:", dict(sorted(tc.items())))

# the nine s-selected
sel = [11,41,43,91,137,161,171,177,217]
print("\nNine selected cells:")
for p in sel:
    c = cells[p-1]
    print(f"  pos {p:3d} pair {c['pair_n']:3d} {c['side']} aid {c['aid']:3d} "
          f"gray {c['mean_gray']:7.3f} med {c['med_gray']}  {c['name'][:50]}")

# pos 230-234
print("\npos 228..236:")
for p in range(228, 237):
    c = cells[p-1]
    print(f"  pos {p:3d} pair {c['pair_n']:3d} {c['side']} aid {c['aid']:3d} "
          f"cx {c['cx']:7.1f} cy {c['cy']:7.1f} ang {c['angle_deg']:7.2f} r {c['radius']:7.2f} "
          f"gray {c['mean_gray']:7.3f} med {c['med_gray']}  {c['name'][:45]}")
