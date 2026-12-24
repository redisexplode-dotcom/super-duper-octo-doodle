"""ASCII crops: pos 232 (cracking face) + neighbors + coin. Thresholds: <70 '#', <140 '*', <200 '+'."""
import json, os, math
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
IMG = r"C:\Users\CCX\AppData\Local\Temp\opencode\phy_orig_check.png"

cells = json.load(open(os.path.join(ROOT, "data", "cells256.json"), encoding="utf-8"))
a = np.array(Image.open(IMG)).astype(np.int32)
L = (0.299 * a[..., 0] + 0.587 * a[..., 1] + 0.114 * a[..., 2])
A = a[..., 3]
Vis = A > 0  # visible pixel


def ascii_crop(cx, cy, half=60, step=2, label=""):
    x0, x1 = int(cx - half), int(cx + half)
    y0, y1 = int(cy - half), int(cy + half)
    print(f"--- {label} center=({cx},{cy}) window x[{x0},{x1}) y[{y0},{y1}) step={step} ---")
    hdr = "     " + "".join(str((x // 10) % 10) for x in range(x0, x1, step))
    print(hdr)
    for y in range(y0, y1, step):
        row = []
        for x in range(x0, x1, step):
            # sample block max darkness (min L) among visible px
            blk = L[y:y + step, x:x + step]
            vis = Vis[y:y + step, x:x + step]
            if not vis.any():
                row.append(" ")
            else:
                v = blk[vis].min()
                row.append("#" if v < 70 else ("*" if v < 140 else "+"))
        print(f"{y:5d} " + "".join(row))
    print()


c232 = cells[231]
print("pos 232 record:", json.dumps(c232))
print("pos 231:", json.dumps(cells[230]))
print("pos 233:", json.dumps(cells[232]))

ascii_crop(c232["cx"], c232["cy"], half=70, step=2, label="pos232 cracking face")
ascii_crop(1023.5, 1023.5, half=110, step=3, label="CENTRAL COIN")

# a couple of comparison cells
for p in (231, 233, 1):
    c = cells[p - 1]
    ascii_crop(c["cx"], c["cy"], half=55, step=2, label=f"pos{p} {c['name'][:30]}")
