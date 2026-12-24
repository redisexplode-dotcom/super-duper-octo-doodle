"""Produce data/cells256_physical.json + the complete crack permutation.

For every glyph: measure its PHYSICAL lattice slot (nearest canonical slot of a
robustly-fitted phyllotaxis lattice), compare to the CLAIMED (pair_n, side),
and emit the corrected table + cycle decomposition + assignment margins.
"""
import json, math, os
import numpy as np

ROOT = r"C:\Users\CCX\AppData\Local\Temp\opencode\phy-ci"
cells = json.load(open(os.path.join(ROOT, "data", "cells256.json"), encoding="utf-8"))
CX = CY = 1024.0
for c in cells:
    c["dx"] = c["cx"] - CX
    c["dy"] = c["cy"] - CY
    c["bear"] = math.degrees(math.atan2(c["dx"], -c["dy"])) % 360.0
    c["rad"] = math.hypot(c["dx"], c["dy"])
    c["kk"] = c["pair_n"] - 8

CRACK_POS = set(range(185, 191)) | set(range(201, 205))


def circ_mean(a):
    a = np.radians(np.asarray(a))
    return math.degrees(math.atan2(np.sin(a).mean(), np.cos(a).mean())) % 360.0


def fit_angle(side, pts):
    kk = np.array([p["kk"] for p in pts], float)
    bear = np.array([p["bear"] for p in pts], float)
    best = None
    for step in np.arange(48.0, 51.5, 0.0005):
        u = (bear + step * kk) % 360.0
        b0 = circ_mean(u)
        res = (u - b0 + 180) % 360 - 180
        s = np.std(res)
        if best is None or s < best[0]:
            best = (s, step, b0)
    return best[2], best[1], best[0]


def fit_radius(side, pts):
    kk = np.array([p["kk"] for p in pts], float)
    rad = np.array([p["rad"] for p in pts], float)
    x = np.sqrt(kk + 0.5)
    M = np.column_stack([np.ones_like(x), x])
    keep = np.ones(len(x), bool)
    sol = None
    for _ in range(8):
        sol, *_ = np.linalg.lstsq(M[keep], rad[keep], rcond=None)
        resid = rad - M @ sol
        sd = resid[keep].std()
        nk = np.abs(resid) < max(3.0 * sd, 2.0)
        if (nk == keep).all():
            break
        keep = nk
    return sol[0], sol[1]


exclude = set(CRACK_POS)
for _ in range(8):
    model = {}
    for side in ("A", "B"):
        pts = [c for c in cells if c["side"] == side and c["pos"] not in exclude]
        b0, step, _ = fit_angle(side, pts)
        B0, C0 = fit_radius(side, pts)
        model[side] = (b0, step, B0, C0)
    # slot canonical positions
    slots = {}
    for pn in range(8, 136):
        kk = pn - 8
        for side in ("A", "B"):
            b0, step, B0, C0 = model[side]
            bear = (b0 - step * kk) % 360.0
            rad = B0 + C0 * math.sqrt(kk + 0.5)
            slots[(pn, side)] = (CX + rad * math.sin(math.radians(bear)),
                                 CY - rad * math.cos(math.radians(bear)), bear, rad)
    # nearest-slot assignment with margin
    asg = {}
    for c in cells:
        ds = sorted(((math.hypot(c["cx"] - sx, c["cy"] - sy), key) for key, (sx, sy, _, _) in slots.items()))
        asg[c["pos"]] = ds  # sorted list of (dist, slot)
    # outliers = nearest != claimed
    out = {c["pos"] for c in cells if asg[c["pos"]][0][1] != (c["pair_n"], c["side"])}
    if out == exclude:
        break
    exclude = out

print("== MODEL ==")
for s in "AB":
    print(f"  {s}: b0={model[s][0]:.4f} step={model[s][1]:.5f} B0={model[s][2]:.4f} C0={model[s][3]:.4f}")

# ---- permutation ----
phys = {c["pos"]: asg[c["pos"]][0][1] for c in cells}
# permutation on slots: pi(slot)=slot where the glyph CLAIMED for `slot` now sits
claim_of = {(c["pair_n"], c["side"]): c["pos"] for c in cells}
pi = {}
for slot, pos in claim_of.items():
    pi[slot] = phys[pos]
# cycle decomposition
seen = set()
cycles = []
for s in pi:
    if s in seen:
        continue
    cyc = [s]
    seen.add(s)
    nx = pi[s]
    while nx != s:
        cyc.append(nx)
        seen.add(nx)
        nx = pi[nx]
    cycles.append(cyc)
print("\n== PERMUTATION (slot -> slot holding the glyph claimed for it) ==")
for cyc in sorted(cycles, key=lambda x: -len(x)):
    if len(cyc) > 1:
        parity = (len(cyc) - 1) % 2
        print(f"  {len(cyc)}-cycle {'(ODD)' if parity else '(EVEN)'}: " + " -> ".join(f"{p}{sd}" for p, sd in cyc) + f" -> {cyc[0][0]}{cyc[0][1]}")
total_trans = sum(len(c) - 1 for c in cycles if len(c) > 1)
print(f"  total transpositions={total_trans}  overall parity={'ODD' if total_trans%2 else 'EVEN'}")

# ---- margins + displacement for crack ----
print("\n== CRACK ASSIGNMENT MARGINS & DISPLACEMENT ==")
rows = []
for pos in sorted(CRACK_POS):
    c = cells[pos - 1]
    d0, s0 = asg[pos][0]
    d1, s1 = asg[pos][1]
    claimed = (c["pair_n"], c["side"])
    csx, csy, _, _ = slots[claimed]
    disp = math.hypot(c["cx"] - csx, c["cy"] - csy)
    # angular displacement claimed->physical
    cb = c["bear"]
    pb = slots[s0][2]
    dang = (pb - cb + 180) % 360 - 180
    rows.append(dict(pos=pos, name=c["name"], unicode=c["unicode"],
                     claimed=f"{claimed[0]}{claimed[1]}", physical=f"{s0[0]}{s0[1]}",
                     claimed_xy=[round(csx,1), round(csy,1)],
                     physical_xy=[round(slots[s0][0],1), round(slots[s0][1],1)],
                     disp_px=round(disp,1), margin_px=round(d1-d0,1),
                     dang_deg=round(dang,2),
                     nearest2=f"{s1[0]}{s1[1]}@{d1:.0f}px"))
    print(f"  pos {pos:3d} {c['name'][:26]:26s} claimed {claimed[0]}{claimed[1]} -> phys {s0[0]}{s0[1]}  "
          f"disp {disp:6.1f}px  margin {d1-d0:6.1f}px  dang {dang:+7.2f}  2nd={s1[0]}{s1[1]}@{d1:.0f}")

# ---- sel9 confirmation ----
SEL9 = [11, 41, 43, 91, 137, 161, 171, 177, 217]
print("\n== SEL9 CHECK ==")
overlap = set(SEL9) & CRACK_POS
print("  sel9 INTERSECT crack =", overlap or "EMPTY")
for p in SEL9:
    c = cells[p - 1]
    ph = phys[p]
    cl = (c["pair_n"], c["side"])
    tag = "OK(=claimed)" if ph == cl else f"MOVED->{ph}"
    print(f"    pos {p:3d} claimed {cl[0]}{cl[1]} physical {ph[0]}{ph[1]}  {tag}  arm={'B' if ph[1]=='B' else 'A'}")

# ---- write cells256_physical.json (same schema; pair_n/side = PHYSICAL) ----
out_cells = []
for c in cells:
    ph = phys[c["pos"]]
    d = next(r for r in rows if r["pos"] == c["pos"]) if c["pos"] in CRACK_POS else None
    oc = dict(c)  # copy all original fields
    oc["claimed_pair_n"] = c["pair_n"]
    oc["claimed_side"] = c["side"]
    oc["pair_n"] = ph[0]
    oc["side"] = ph[1]
    oc["physical"] = True if d else False
    if d:
        oc["disp_px"] = d["disp_px"]
        oc["disp_deg"] = d["dang_deg"]
    out_cells.append(oc)
json.dump(out_cells, open(os.path.join(ROOT, "data", "cells256_physical.json"), "w", encoding="utf-8"), indent=1)
print("\nwrote data/cells256_physical.json")

json.dump({"permutation_cycles": [[f"{p}{s}" for p, s in cyc] for cyc in cycles if len(cyc) > 1],
           "crack_rows": rows,
           "model": {s: dict(b0=model[s][0], step=model[s][1], B0=model[s][2], C0=model[s][3]) for s in "AB"}},
          open(os.path.join(ROOT, "results", "crack_permutation.json"), "w"), indent=2)
print("wrote results/crack_permutation.json")