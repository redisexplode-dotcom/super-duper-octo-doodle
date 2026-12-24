"""Scan 5: robust angular lattice fit, residual histogram, bearing-gap analysis."""
import json, os, math
import numpy as np

ROOT = r"C:\Users\CCX\AppData\Local\Temp\opencode\phy-ci"
cells = json.load(open(os.path.join(ROOT, "data", "cells256.json"), encoding="utf-8"))
CX = CY = 1024.0
for c in cells:
    c["bear"] = math.degrees(math.atan2(c["cx"] - CX, CY - c["cy"])) % 360.0

bypair = {}
for c in cells:
    bypair.setdefault(c["pair_n"], {})[c["side"]] = c
pns = sorted(bypair)

def dstep(prev, cur):
    return (cur - prev + 180) % 360 - 180

# ---- robust A-arm fit: median step, cumulative ----
def arm_fit(side):
    seq = [(pn, bypair[pn][side]["bear"], bypair[pn][side]) for pn in pns]
    steps = [dstep(seq[i][1], seq[i + 1][1]) for i in range(len(seq) - 1)]
    med = float(np.median(steps))
    print(f"\n{side}-arm: steps n={len(steps)} median {med:.4f} mean {np.mean(steps):.4f} std {np.std(steps):.4f}")
    # cumulative prediction from first
    pred = [seq[0][1]]
    for s in steps:
        pred.append((pred[-1] + med) % 360)
    res = [dstep(p, seq[i][1]) for i, (_, p, _) in enumerate(seq)]  # measured - predicted... careful
    res = [ (seq[i][1] - pred[i] + 180) % 360 - 180 for i in range(len(seq)) ]
    res = np.array(res)
    # also per-step deviation from median
    dev = np.array([dstep(s, med) for s in steps])
    print(f"  residual std {res.std():.2f} max|.| {np.abs(res).max():.2f}")
    print("  steps deviating >3deg from median:")
    for i, d in enumerate(dev):
        if abs(d) > 3:
            pn0, b0, c0 = seq[i]
            pn1, b1, c1 = seq[i + 1]
            print(f"    pair {pn0:3d}->{pn1:3d}: step {steps[i]:+8.2f} (dev {d:+7.2f})  {c0['name'][:28]!r} -> {c1['name'][:28]!r}")
    return seq, pred, res, med

seqA, predA, resA, medA = arm_fit("A")
seqB, predB, resB, medB = arm_fit("B")
print("\nmedian steps: A %.5f  B %.5f  (model 49.73946)" % (medA, medB))

# residual histograms
print("\nA residual histogram (5-deg bins):")
h, e = np.histogram(resA, bins=np.arange(-185, 190, 10))
for c_, e0 in zip(h, e[:-1]):
    if c_:
        print(f"  [{e0:+4d},{e0+10:+4d}): {c_}")
print("B residual histogram:")
h, e = np.histogram(resB, bins=np.arange(-185, 190, 10))
for c_, e0 in zip(h, e[:-1]):
    if c_:
        print(f"  [{e0:+4d},{e0+10:+4d}): {c_}")

print("\nA cells with |resid|>8:")
for i in np.argsort(-np.abs(resA)):
    if abs(resA[i]) > 8:
        pn, b, c = seqA[i]
        print(f"  pos {c['pos']:3d} pair {pn:3d} resid {resA[i]:+8.2f}  {c['name'][:45]}")
print("B cells with |resid|>8:")
for i in np.argsort(-np.abs(resB)):
    if abs(resB[i]) > 8:
        pn, b, c = seqB[i]
        print(f"  pos {c['pos']:3d} pair {pn:3d} resid {resB[i]:+8.2f}  {c['name'][:45]}")

# ---- sorted-bearing gap analysis (all 256) ----
print("\n== SORTED BEARING GAPS ==")
srt = sorted(cells, key=lambda c: c["bear"])
gaps = []
for i in range(255):
    gaps.append((srt[i + 1]["bear"] - srt[i]["bear"], srt[i], srt[i + 1]))
gaps.append((srt[0]["bear"] + 360 - srt[255]["bear"], srt[255], srt[0]))
gaps.sort(key=lambda t: -t[0])
print("largest gaps (deg, between):")
for g, c0, c1 in gaps[:10]:
    print(f"  {g:6.2f}  pos {c0['pos']:3d}({c0['name'][:22]}) -> pos {c1['pos']:3d}({c1['name'][:22]})")
gs = np.array([g for g, _, _ in gaps])
print("gap stats: mean %.2f std %.2f max %.2f" % (gs.mean(), gs.std(), gs.max()))

# ---- pos vs radius monotonic? ----
rs = np.array([c["radius"] for c in cells])
poss = np.arange(1, 257)
from scipy.stats import spearmanr
print("\nSpearman(pos, radius):", round(spearmanr(poss, rs).statistic, 4))
# violations of in-out: count pos increases where radius decreases by >20
viol = [(poss[i], rs[i], rs[i + 1]) for i in range(255) if rs[i + 1] < rs[i] - 20]
print("radius drops >20px along draw order:", len(viol))
for v in viol[:15]:
    print("   pos %3d r %.1f -> %.1f" % v)
