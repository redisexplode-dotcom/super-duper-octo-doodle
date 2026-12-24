"""Corrected PHYSICAL geometry for all 256 cells.

Idea: the phyllotaxis lattice is a set of 256 slots (pair_n 8..135 x side A/B).
Each slot has a canonical (bearing, radius). We fit the lattice model ROBUSTLY
from the pixels (excluding displaced glyphs), predict every slot's canonical
(x,y), then assign each glyph to its NEAREST slot. The result is the PHYSICAL
lattice-site assignment, which we compare against the CLAIMED (pair_n, side).

Model (fitted, not assumed):
    bear_side(kk) = b0_side - step_side * kk        (kk = pair_n - 8)
    rad_side(kk)  = B0_side + C0_side * sqrt(kk+0.5)
Center fixed at (1024,1024); bear = degrees(atan2(dx,-dy)) mod 360 (0=N, cw).
"""
import json, math, os
import numpy as np

ROOT = r"C:\Users\CCX\AppData\Local\Temp\opencode\phy-ci"
cells = json.load(open(os.path.join(ROOT, "data", "cells256.json"), encoding="utf-8"))
assert len(cells) == 256
CX = CY = 1024.0

for c in cells:
    c["dx"] = c["cx"] - CX
    c["dy"] = c["cy"] - CY
    c["bear"] = math.degrees(math.atan2(c["dx"], -c["dy"])) % 360.0
    c["rad"] = math.hypot(c["dx"], c["dy"])
    c["kk"] = c["pair_n"] - 8

# Glyphs we SUSPECT are displaced (from prior pixel-verified crack). Excluded
# from the initial fit; the robust loop re-identifies outliers anyway.
CRACK_POS = set(range(185, 191)) | set(range(201, 205))


def circ_mean(angles):
    a = np.radians(np.asarray(angles))
    return math.degrees(math.atan2(np.sin(a).mean(), np.cos(a).mean())) % 360.0


def circ_std(angles):
    a = np.radians(np.asarray(angles))
    r = math.hypot(np.sin(a).mean(), np.cos(a).mean())
    return math.degrees(math.sqrt(-2.0 * math.log(max(r, 1e-12))))


def fit_angle(side, pts):
    """bear = b0 - step*kk  ->  bear + step*kk = b0 (mod 360). Grid-search step."""
    kk = np.array([p["kk"] for p in pts], float)
    bear = np.array([p["bear"] for p in pts], float)
    best = None
    for step in np.arange(48.0, 51.5, 0.0005):
        u = (bear + step * kk) % 360.0
        b0 = circ_mean(u)
        # circular residual of u vs b0
        res = (u - b0 + 180) % 360 - 180
        s = np.std(res)
        if best is None or s < best[0]:
            best = (s, step, b0)
    s, step, b0 = best
    return b0, step, s


def fit_radius(side, pts):
    """rad = B0 + C0*sqrt(kk+0.5): linear lstsq, robust via outlier trim."""
    kk = np.array([p["kk"] for p in pts], float)
    rad = np.array([p["rad"] for p in pts], float)
    x = np.sqrt(kk + 0.5)
    M = np.column_stack([np.ones_like(x), x])
    keep = np.ones(len(x), bool)
    for _ in range(6):
        sol, *_ = np.linalg.lstsq(M[keep], rad[keep], rcond=None)
        resid = rad - M @ sol
        sd = resid[keep].std()
        newkeep = np.abs(resid) < max(3.0 * sd, 2.0)
        if (newkeep == keep).all():
            break
        keep = newkeep
    B0, C0 = sol
    resid = rad - (B0 + C0 * x)
    return B0, C0, float(np.std(resid[keep])), keep


def build_model(exclude_pos):
    model = {}
    info = {}
    for side in ("A", "B"):
        pts = [c for c in cells if c["side"] == side and c["pos"] not in exclude_pos]
        b0, step, astd = fit_angle(side, pts)
        B0, C0, rstd, keep = fit_radius(side, pts)
        model[side] = (b0, step, B0, C0)
        info[side] = dict(b0=b0, step=step, astd=astd, B0=B0, C0=C0, rstd=rstd, n=len(pts))
    return model, info


def slot_xy(side, kk, model):
    b0, step, B0, C0 = model[side]
    bear = (b0 - step * kk) % 360.0
    rad = B0 + C0 * math.sqrt(kk + 0.5)
    x = CX + rad * math.sin(math.radians(bear))
    y = CY - rad * math.cos(math.radians(bear))
    return x, y, bear, rad


def predict_slots(model):
    """Return dict (pair_n, side) -> (x,y,bear,rad)."""
    slots = {}
    for pn in range(8, 136):
        kk = pn - 8
        for side in ("A", "B"):
            slots[(pn, side)] = slot_xy(side, kk, model)
    return slots


def assign(slots):
    """Assign each cell to nearest slot (Euclidean in x,y)."""
    out = {}
    for c in cells:
        best = None
        for key, (sx, sy, _, _) in slots.items():
            d = math.hypot(c["cx"] - sx, c["cy"] - sy)
            if best is None or d < best[0]:
                best = (d, key)
        out[c["pos"]] = best
    return out


# ---- robust fit: iterate, re-identify outliers ------------------------------
exclude = set(CRACK_POS)
for it in range(8):
    model, info = build_model(exclude)
    slots = predict_slots(model)
    asg = assign(slots)
    # residual of each cell to its CLAIMED slot (clean cells should be tiny)
    resid = {}
    for c in cells:
        sx, sy, _, _ = slots[(c["pair_n"], c["side"])]
        resid[c["pos"]] = math.hypot(c["cx"] - sx, c["cy"] - sy)
    vals = np.array([resid[c["pos"]] for c in cells])
    med = np.median(vals)
    mad = np.median(np.abs(vals - med)) * 1.4826 + 1e-9
    z = (vals - med) / mad
    outliers = {cells[i]["pos"] for i in range(256) if z[i] > 6}
    new_exclude = outliers | set()
    print(f"iter {it}: n_excl={len(exclude)} outliers_detected={len(outliers)} "
          f"resid_med={med:.2f} mad={mad:.2f} max_z={z.max():.1f}")
    if new_exclude == exclude:
        break
    exclude = new_exclude

print("\n== FITTED MODEL ==")
for side in ("A", "B"):
    i = info[side]
    print(f" arm {side}: b0={i['b0']:.4f} step={i['step']:.5f} (astd={i['astd']:.3f}deg) "
          f"B0={i['B0']:.4f} C0={i['C0']:.4f} (rstd={i['rstd']:.3f}px) n={i['n']}")

slots = predict_slots(model)
asg = assign(slots)

# ---- validate: clean cells must map to their own claimed slot ---------------
print("\n== VALIDATION: nearest-slot vs claimed (all 256) ==")
mismatch = []
for c in cells:
    d, key = asg[c["pos"]]
    claimed = (c["pair_n"], c["side"])
    if key != claimed:
        mismatch.append((c["pos"], claimed, key, d, c["name"][:34]))
print(f" cells whose nearest slot != claimed slot: {len(mismatch)}")
for pos, cl, ph, d, nm in sorted(mismatch):
    print(f"   pos {pos:3d} claimed {cl[0]}{cl[1]} -> physical {ph[0]}{ph[1]}  dist {d:6.1f}px  {nm}")

# ---- residual table for the crack region ------------------------------------
print("\n== CRACK-REGION residuals to claimed slot ==")
for pos in sorted(CRACK_POS):
    c = cells[pos - 1]
    sx, sy, sb, sr = slots[(c["pair_n"], c["side"])]
    d = math.hypot(c["cx"] - sx, c["cy"] - sy)
    dph, key = asg[pos]
    print(f"   pos {pos:3d} pair {c['pair_n']}{c['side']} claimed-slot dist {d:6.1f}px | "
          f"physical->{key[0]}{key[1]} dist {dph:6.1f}px | {c['name'][:30]}")

json.dump({
    "model": {s: dict(b0=info[s]["b0"], step=info[s]["step"], B0=info[s]["B0"], C0=info[s]["C0"]) for s in "AB"},
    "center": [CX, CY],
}, open(os.path.join(ROOT, "results", "lattice_model.json"), "w"), indent=2)
print("\nsaved results/lattice_model.json")