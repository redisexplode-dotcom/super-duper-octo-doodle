"""Anomaly scan (a) gray outliers, (c) coin, (d) geometry residuals, (e) nine-selected.
Also: color/alpha forensics on the RGBA original.
"""
import json, os, math
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
IMG = r"C:\Users\CCX\AppData\Local\Temp\opencode\phy_orig_check.png"

cells = json.load(open(os.path.join(ROOT, "data", "cells256.json"), encoding="utf-8"))
im = Image.open(IMG)
a = np.array(im).astype(np.int32)  # H,W,4 RGBA

# ---------- color / alpha forensics ----------
R, G, B, A = a[..., 0], a[..., 1], a[..., 2], a[..., 3]
print("== COLOR/ALPHA ==")
mx = a[..., :3].max(axis=2); mn = a[..., :3].min(axis=2)
sat = mx - mn
print("saturation (max-min) distribution over pixels with alpha>0:")
nz = A > 0
for t in (0, 1, 2, 5, 10, 20, 50, 100):
    print(f"  sat>={t:3d}: {(sat[nz] >= t).sum():8d} px")
ys, xs = np.nonzero(sat >= 10)
if len(xs):
    print("  sat>=10 bbox: x", xs.min(), xs.max(), " y", ys.min(), ys.max(), " count", len(xs))
    # cluster: histogram of sat>=10 pixel locations (coarse 8x8 grid)
    grid = {}
    for y, x in zip(ys[::37], xs[::37]):
        grid[(y // 256, x // 256)] = grid.get((y // 256, x // 256), 0) + 1
    print("  sat>=10 coarse grid hits (row,col):count", dict(sorted(grid.items())))
# alpha low values
lowa = (A > 0) & (A < 255)
print("alpha in (0,255):", lowa.sum(), "px; alpha==0:", (A == 0).sum())
vals, counts = np.unique(A[lowa], return_counts=True)
print("  alpha value counts (top 12):", list(zip(vals[:12], counts[:12])))

# luminance (Rec601 like PIL 'L' conversion)
L = (0.299 * R + 0.587 * G + 0.114 * B)

# ---------- (c) central coin ----------
print("\n== COIN ==")
# find big saturated (gold) blob near center
gold = (sat >= 30) & (R > B)
ys, xs = np.nonzero(gold)
print("gold-ish px:", len(xs))
if len(xs):
    print("  bbox x:", xs.min(), xs.max(), " y:", ys.min(), ys.max())
    cx0, cy0 = (xs.min() + xs.max()) / 2, (ys.min() + ys.max()) / 2
    print("  center:", cx0, cy0, " w:", xs.max() - xs.min() + 1, " h:", ys.max() - ys.min() + 1)
# central region occupancy: any nonzero pixel within radius 200 of image center?
yy, xx = np.mgrid[0:2048, 0:2048]
rr = np.hypot(xx - 1023.5, yy - 1023.5)
for rad in (50, 100, 150, 200, 250):
    m = rr < rad
    print(f"  r<{rad}: alpha>0 {(A[m]>0).sum():6d} px, alpha==255 {(A[m]==255).sum():6d}, L mean {L[m][A[m]>0].mean() if (A[m]>0).any() else -1:.1f}")

# ---------- (a) gray outliers ----------
print("\n== GRAY OUTLIERS (z on mean_gray) ==")
g = np.array([c["mean_gray"] for c in cells])
z = (g - g.mean()) / g.std()
order = np.argsort(-np.abs(z))
for i in order[:15]:
    c = cells[i]
    print(f"  pos {c['pos']:3d} z={z[i]:+.2f} gray={g[i]:7.2f} med={c['med_gray']} "
          f"pair {c['pair_n']:3d}{c['side']} aid {c['aid']:3d}  {c['name'][:48]}")

print("\n== GRAY OUTLIERS (z on med_gray, where present) ==")
mg = np.array([c["med_gray"] if c["med_gray"] is not None else np.nan for c in cells])
ok = ~np.isnan(mg)
zm = (mg[ok] - np.nanmean(mg)) / np.nanstd(mg)
idx = np.nonzero(ok)[0]
order = np.argsort(-np.abs(zm))
for i in order[:15]:
    c = cells[idx[i]]
    print(f"  pos {c['pos']:3d} z={zm[i]:+.2f} med={mg[idx[i]]:6.1f} gray={c['mean_gray']:7.2f} "
          f"pair {c['pair_n']:3d}{c['side']}  {c['name'][:48]}")

print("\n== cells with med_gray null / bbox_rgba src ==")
for c in cells:
    if c["med_gray"] is None or c.get("mean_gray_src") == "bbox_rgba":
        print(f"  pos {c['pos']:3d} med={c['med_gray']} src={c.get('mean_gray_src')} gray={c['mean_gray']:.2f}  {c['name'][:48]}")

# ---------- (d) geometry residuals ----------
print("\n== GEOMETRY: phyllotaxis fit ==")
# model: theta_A(k)=90.05+49.73946k ; r=50.6057+75.4179*sqrt(k+0.5)
# Determine k mapping empirically: try k = (pos-1)//2 offset by pair structure.
# pos 1,2 -> pair 8. Guess pair_n = 8 + (pos-1)//2? check:
bad = 0
for i, c in enumerate(cells):
    if c["pair_n"] != 8 + i // 2:
        bad += 1
print("pair_n == 8+(pos-1)//2 for all?", bad == 0, f"(mismatches: {bad})")
# angle model check for A cells: theta = 90.05 + 49.73946*k (k = pair index? pos?)
# find best k offset by least squares on A cells vs (pos-1)/2
apos = [i for i, c in enumerate(cells) if c["side"] == "A"]
# measured angle convention: angle_deg vs cx,cy? verify: atan2(cy-1023.5, cx-1023.5)
c0 = cells[0]
print("check angle convention pos1: cx,cy=", c0["cx"], c0["cy"], "stored angle", c0["angle_deg"])
ang_math = math.degrees(math.atan2(c0["cy"] - 1023.5, c0["cx"] - 1023.5)) % 360
ang_cw = math.degrees(math.atan2(1023.5 - c0["cy"], c0["cx"] - 1023.5)) % 360
print("  atan2(y-down) =", round(ang_math, 2), " atan2(y-up) =", round(ang_cw, 2))

# residual of radius vs sqrt model, scanning k over pair index
# r_model = 50.6057+75.4179*sqrt(k+0.5); try k = pair_n-8 + phase
best = None
for phase in np.arange(0, 2, 0.05):
    resid = []
    for c in cells:
        k = (c["pair_n"] - 8) + phase
        rm = 50.6057 + 75.4179 * math.sqrt(k + 0.5)
        resid.append(c["radius"] - rm)
    s = np.std(resid)
    if best is None or s < best[1]:
        best = (phase, s)
print("best radius phase:", best)
phase = best[0]
resid = []
for c in cells:
    k = (c["pair_n"] - 8) + phase
    rm = 50.6057 + 75.4179 * math.sqrt(k + 0.5)
    resid.append(c["radius"] - rm)
resid = np.array(resid)
print("radius residual: std %.2f  min %.2f max %.2f" % (resid.std(), resid.min(), resid.max()))
order = np.argsort(-np.abs(resid))
print("top radius residuals:")
for i in order[:12]:
    c = cells[i]
    print(f"  pos {c['pos']:3d} pair {c['pair_n']:3d}{c['side']} r={c['radius']:7.2f} resid={resid[i]:+7.2f}  {c['name'][:40]}")

# angle residuals: A cells theta_A(k)=90.05+49.73946*k, k=(pair_n-8)+phase? try phases
print("\nangle model scan (A cells):")
bestA = None
for phase in np.arange(0, 1.05, 0.05):
    d = []
    for c in cells:
        if c["side"] != "A":
            continue
        k = (c["pair_n"] - 8) + phase
        th = (90.05 + 49.73946 * k) % 360
        d.append((c["angle_deg"] - th + 180) % 360 - 180)
    s = np.std(d)
    if bestA is None or s < bestA[1]:
        bestA = (phase, s)
print("  best phase/std:", bestA)
# B cells = A + ~177? check mean offset
offs = []
for c in cells:
    if c["side"] != "B":
        continue
    # find partner A (same pair)
    pa = [x for x in cells if x["pair_n"] == c["pair_n"] and x["side"] == "A"][0]
    offs.append((c["angle_deg"] - pa["angle_deg"] + 180) % 360 - 180)
print("B-A angle offset: mean %.2f std %.2f min %.2f max %.2f" % (np.mean(offs), np.std(offs), np.min(offs), np.max(offs)))
o = np.argsort(-np.abs(np.array(offs) - np.mean(offs)))
print("  extreme B-A offsets:")
for i in o[:8]:
    cb = [c for c in cells if c["side"] == "B"][i] if False else None
print()

# ---------- (e) nine selected ----------
print("== NINE SELECTED vs REST ==")
sel = {11, 41, 43, 91, 137, 161, 171, 177, 217}
sg = np.array([c["mean_gray"] for c in cells if c["pos"] in sel])
rg = np.array([c["mean_gray"] for c in cells if c["pos"] not in sel])
print("selected mean_gray mean %.2f std %.2f | rest mean %.2f std %.2f" % (sg.mean(), sg.std(), rg.mean(), rg.std()))
print("all side A?", all(c["side"] == "A" for c in cells if c["pos"] in sel))
TONES = {"1F3FB":1,"1F3FC":2,"1F3FD":3,"1F3FE":4,"1F3FF":5}
for p in sorted(sel):
    c = cells[p-1]
    ps = c["unicode"].split("-")
    tones = [TONES[x] for x in ps if x in TONES]
    print(f"  pos {p:3d} tones={tones} aid={c['aid']} gray={c['mean_gray']:.2f} z={(c['mean_gray']-g.mean())/g.std():+.2f}  {c['name'][:45]}")
