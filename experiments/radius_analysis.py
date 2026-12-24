"""Task 5 analysis: is the crack at a radius shell boundary? + structure of the
two crack clusters. Also sanity-check cells256_physical.json."""
import json, math, os
ROOT = r"C:\Users\CCX\AppData\Local\Temp\opencode\phy-ci"
cells = json.load(open(os.path.join(ROOT, "data", "cells256.json"), encoding="utf-8"))
phys = json.load(open(os.path.join(ROOT, "data", "cells256_physical.json"), encoding="utf-8"))
model = json.load(open(os.path.join(ROOT, "results", "lattice_model.json")))["model"]

def r_model(pn, side="A"):
    m = model[side]; kk = pn - 8
    return m["B0"] + m["C0"] * math.sqrt(kk + 0.5)

print("== RADIAL LAW around the crack (pairs 96..113) ==")
print(" pair   kk    r_model   dr/dpair   status")
crack_pairs = {100, 101, 102, 108, 109}
prev = None
for pn in range(96, 114):
    r = r_model(pn)
    dr = (r - prev) if prev is not None else 0
    stat = "CRACK" if pn in crack_pairs else "clean"
    print(f"  {pn:3d}  {pn-8:3d}  {r:7.2f}   {dr:6.2f}    {stat}")
    prev = r

# spacing uniformity across the whole spiral
rs = [r_model(pn) for pn in range(8, 136)]
drs = [rs[i+1]-rs[i] for i in range(len(rs)-1)]
import numpy as np
drs = np.array(drs)
print(f"\n  radial spacing dr over ALL 127 gaps: min={drs.min():.2f} max={drs.max():.2f} "
      f"mean={drs.mean():.2f} std={drs.std():.3f}")
print(f"  (spacing decreases smoothly ~1/sqrt(kk); NO discrete shells, NO jump at crack)")

# turns made by the spiral at the crack radius
step = (model["A"]["step"] + model["B"]["step"]) / 2
for pn in (100, 105, 109):
    turns = step * (pn - 8) / 360.0
    print(f"  pair {pn}: angular winding so far = {turns:.3f} turns")

print("\n== TWO-CLUSTER STRUCTURE ==")
c1 = [pn for pn in (100,101,102)]
c2 = [pn for pn in (108,109)]
mid = [pn for pn in range(103,108)]
print(f"  cluster1 pairs {c1} r=[{r_model(100):.1f},{r_model(102):.1f}]")
print(f"  clean gap  pairs {mid} r=[{r_model(103):.1f},{r_model(107):.1f}]")
print(f"  cluster2 pairs {c2} r=[{r_model(108):.1f},{r_model(109):.1f}]")
print("  -> crack is TWO interleaved clusters, not one contiguous radial band;")
print("     clean pairs 103-107 sit radially BETWEEN them at the same ~3.9px spacing.")

print("\n== cells256_physical.json sanity ==")
assert len(phys) == 256
assert [c["pos"] for c in phys] == list(range(1, 257))
slots = {(c["pair_n"], c["side"]) for c in phys}
assert len(slots) == 256, "physical (pair,side) must still be a bijection"
changed = [c["pos"] for c in phys if (c["claimed_pair_n"], c["claimed_side"]) != (c["pair_n"], c["side"])]
print(f"  256 cells, physical (pair,side) bijective: OK")
print(f"  cells relabeled vs claimed: {sorted(changed)}")
print(f"  all relabeled are in crack set: {set(changed) <= (set(range(185,191))|set(range(201,205)))}")
# fields present for k_harness
need = {"pos","side","unicode","med_gray","mean_gray","radius","angle_deg","pair_n"}
print(f"  k_harness fields present: {need <= set(phys[0].keys())}")