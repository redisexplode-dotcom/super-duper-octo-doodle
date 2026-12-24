"""Scan 7: unwrapped-arm deltas vs exact model, disturbed region pixels, whole-image view."""
import json, os, math
import numpy as np
from PIL import Image

ROOT = r"C:\Users\CCX\AppData\Local\Temp\opencode\phy-ci"
IMG = r"C:\Users\CCX\AppData\Local\Temp\opencode\phy_orig_check.png"
cells = json.load(open(os.path.join(ROOT, "data", "cells256.json"), encoding="utf-8"))
a = np.array(Image.open(IMG)).astype(np.int32)
L = 0.299 * a[..., 0] + 0.587 * a[..., 1] + 0.114 * a[..., 2]
Vis = a[..., 3] > 0
CX = CY = 1024.0
for c in cells:
    c["bear"] = math.degrees(math.atan2(c["cx"] - CX, CY - c["cy"])) % 360.0
bypair = {}
for c in cells:
    bypair.setdefault(c["pair_n"], {})[c["side"]] = c
pns = sorted(bypair)
STEP = 49.73946

def dstep(prev, cur):
    return (cur - prev + 180) % 360 - 180

def unwrap(side):
    seq = [(pn, bypair[pn][side]["bear"], bypair[pn][side]) for pn in pns]
    un = [seq[0][1]]
    for i in range(1, len(seq)):
        un.append(un[-1] + dstep(seq[i - 1][1], seq[i][1]))
    return seq, un

for side in ("A", "B"):
    seq, un = unwrap(side)
    b0 = seq[0][1]
    print(f"\n== {side}-ARM unwrapped vs exact model (b0={b0:.3f}) ==")
    print("pair  pos  unwrapped   model        delta    site_delta")
    rows = []
    for i, (pn, b, c) in enumerate(seq):
        model = b0 - STEP * (pn - 8)
        delta = (un[i] - model + 180) % 360 - 180  # not quite; use unwrapped directly
        # unwrapped delta (no mod):
        du = un[i] - model
        site_delta = du / STEP
        rows.append((pn, c["pos"], un[i], model, du, site_delta))
    # print all with |site_delta|>0.15 or pair in 95..115
    for pn, pos, u, m, du, sd in rows:
        if abs(sd) > 0.15 or 95 <= pn <= 115:
            mark = "  <<<" if abs(sd) > 0.15 else ""
            print(f"{pn:4d} {pos:4d} {u:10.2f} {m:10.2f} {du:+8.2f} {sd:+7.3f}{mark}")
    sds = np.array([r[5] for r in rows])
    print(f"  site_delta: std {sds.std():.3f} max|.| {np.abs(sds).max():.3f}; #|sd|>0.15: {(np.abs(sds)>0.15).sum()}")

# ---- disturbed region pixel view ----
def ascii_crop(cx, cy, half, step, label):
    x0, x1 = int(cx - half), int(cx + half)
    y0, y1 = int(cy - half), int(cy + half)
    print(f"--- {label} ({cx:.0f},{cy:.0f}) ---")
    for y in range(y0, y1, step):
        row = []
        for x in range(x0, x1, step):
            blk = L[y:y+step, x:x+step]; vis = Vis[y:y+step, x:x+step]
            if not vis.any():
                row.append(" ")
            else:
                v = blk[vis].min()
                row.append("#" if v < 70 else ("*" if v < 140 else "+"))
        print(f"{y:5d} " + "".join(row))

print("\n== DISTURBED CELLS positions ==")
for pn in (99, 100, 101, 102, 103, 107, 108, 109, 110):
    for side in ("A", "B"):
        c = bypair[pn][side]
        print(f"  pair {pn} {side} pos {c['pos']:3d} ({c['cx']:.0f},{c['cy']:.0f}) r {c['radius']:.0f} bear {c['bear']:.1f}  {c['name'][:38]}")

# whole-image coarse view
print("\n== WHOLE IMAGE 32x32 blocks (each block 64px) ==")
for by in range(0, 2048, 64):
    row = []
    for bx in range(0, 2048, 64):
        bv = Vis[by:by+64, bx:bx+64]
        if bv.mean() < 0.04:
            row.append(" ")
        else:
            m = L[by:by+64, bx:bx+64][bv].mean()
            row.append("#" if m < 90 else ("*" if m < 160 else "+"))
    print("".join(row))
