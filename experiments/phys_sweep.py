"""Task 4 & 5 sweep: does the PHYSICAL geometry / fold reading yield a scalar?

Tests, against the oracle (d/k/c roles):
  - the "1 bit per emoji" arm channel (physical side, claimed side, and the
    arm-SWAP gauge) under many physical read orders (radius in/out, angle from
    N/E/S/W cw+ccw, physical pair order, arm-separated, and fold variants);
  - the other k_harness bit channels under the natural physical orders;
  - fold hypotheses anchored at the crack radius band (pairs 100-109).
Assembly variants: MSB-first, LSB-first, bit-reversed, complement.
"""
import json, math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "tools"))
from oracle import check_int, recover_d, verify_d, N

ROOT = r"C:\Users\CCX\AppData\Local\Temp\opencode\phy-ci"
cells = json.load(open(os.path.join(ROOT, "data", "cells256.json"), encoding="utf-8"))
phys = json.load(open(os.path.join(ROOT, "data", "cells256_physical.json"), encoding="utf-8"))
by_pos = {c["pos"]: c for c in cells}
PHYS_SIDE = {c["pos"]: c["side"] for c in phys}
PHYS_PAIR = {c["pos"]: c["pair_n"] for c in phys}
CX = CY = 1024.0
for c in cells + phys:
    c["bear"] = math.degrees(math.atan2(c["cx"] - CX, CY - c["cy"])) % 360.0

CRACK = set(range(185, 191)) | set(range(201, 205))
CRACK_KK = (92, 101)          # pairs 100..109 -> kk 92..101
CRACK_R = (776.0, 811.0)      # measured crack radius band

# ---- channels ---------------------------------------------------------------
def chan_bits(cell_list):
    meds = sorted(c["med_gray"] for c in cell_list if c.get("med_gray") is not None)
    means = sorted(c["mean_gray"] for c in cell_list if c.get("mean_gray") is not None)
    med_med = meds[len(meds)//2]; mean_med = means[len(means)//2]
    ch = {}
    for c in cell_list:
        p = c["pos"]
        cps = c["unicode"].replace("-", " ").split()
        ch[p] = {
            "arm_phys": 1 if PHYS_SIDE[p] == "B" else 0,
            "arm_claim": 1 if by_pos[p]["side"] == "B" else 0,
            "arm_swap": 0 if PHYS_SIDE[p] == "B" else 1,
            "tone_med": 1 if (c.get("med_gray") is not None and c["med_gray"] >= med_med) else 0,
            "tone_mean": 1 if (c["mean_gray"] >= mean_med) else 0,
            "zwj": 1 if any(int(x, 16) == 0x200D for x in cps) else 0,
            "tone_mod": 1 if any(0x1F3FB <= int(x, 16) <= 0x1F3FF for x in cps) else 0,
            "has_mod": 1 if any(int(x, 16) > 0x2000 for x in cps) else 0,
            "parity_pos": p & 1,
            "crack_flag": 1 if p in CRACK else 0,
        }
    return ch

CH = chan_bits(cells)

# ---- orderings (each is a list of pos in read order) -------------------------
def by_key(key, reverse=False):
    return [c["pos"] for c in sorted(cells, key=key, reverse=reverse)]

ORD = {}
ORD["pos"] = by_key(lambda c: c["pos"])
ORD["radius_in"] = by_key(lambda c: c["radius"])
ORD["radius_out"] = by_key(lambda c: -c["radius"])
ORD["pair_phys"] = by_key(lambda c: (PHYS_PAIR[c["pos"]], PHYS_SIDE[c["pos"]]))
ORD["pair_claim"] = by_key(lambda c: (c["pair_n"], c["side"]))
for st, sn in ((0, "N"), (90, "E"), (180, "S"), (270, "W")):
    ORD[f"ang_{sn}_cw"] = [c["pos"] for c in sorted(cells, key=lambda c, st=st: ((st - c["bear"]) % 360.0))]
    ORD[f"ang_{sn}_ccw"] = [c["pos"] for c in sorted(cells, key=lambda c, st=st: ((c["bear"] - st) % 360.0))]
# arm-separated: all A (by radius) then all B (by radius); and reversed
ORD["armA_then_B"] = [c["pos"] for c in sorted(cells, key=lambda c: (c["side"] != "A", c["radius"]))]
ORD["armB_then_A"] = [c["pos"] for c in sorted(cells, key=lambda c: (c["side"] != "B", c["radius"]))]
ORD["armA_then_B_rev"] = ORD["armA_then_B"][::-1]
# fold at crack radius: inner (r<776) outward, then outer (r>811) folded back
inner = [c["pos"] for c in sorted(cells, key=lambda c: c["radius"]) if c["radius"] < CRACK_R[0]]
outer = [c["pos"] for c in sorted(cells, key=lambda c: c["radius"]) if c["radius"] > CRACK_R[1]]
band = [c["pos"] for c in sorted(cells, key=lambda c: c["radius"]) if CRACK_R[0] <= c["radius"] <= CRACK_R[1]]
ORD["fold_in_then_outer"] = inner + outer + band
ORD["fold_in_then_outer_rev"] = inner + outer[::-1] + band
ORD["fold_in_rev_outer"] = inner[::-1] + outer
ORD["fold_band_last_rev"] = inner + outer + band[::-1]
# interleave inner/outer by angle
ORD["fold_angle_interleave"] = [c["pos"] for c in sorted(cells, key=lambda c: (c["radius"] < CRACK_R[0], c["bear"]))]

# ---- assembly + oracle -------------------------------------------------------
def pack(bits, mode):
    s = "".join(map(str, bits))
    n = len(s)
    if mode == "msb":
        v = int(s, 2)
    elif mode == "lsb":
        v = int(s[::-1], 2)
    elif mode == "bitrev":
        v = int(s, 2)
        v = int(format(v, "0256b")[::-1], 2)
    elif mode == "comp":
        v = int(s, 2) ^ ((1 << n) - 1)
    return v

hits = []
tested = 0
seen = set()
def test(v, label):
    global tested
    v %= N
    if v <= 1 or v in seen:
        return
    seen.add(v); tested += 1
    h = check_int(v)
    if h:
        for role in h:
            d = recover_d(v, role)
            ok = verify_d(d).get("ok") if d else False
            hits.append((label, role, v, d, ok))
            print(f"*** HIT [{label}] role={role} scalar={hex(v)} verified={ok}")

# primary: arm channel (the "1 bit") across all orders + all modes
for oname, order in ORD.items():
    for chan in ("arm_phys", "arm_claim", "arm_swap"):
        bits = [CH[p][chan] for p in order]
        for mode in ("msb", "lsb", "bitrev", "comp"):
            test(pack(bits, mode), f"{oname}/{chan}/{mode}")

# secondary: other channels under natural physical orders
for oname in ("pos", "radius_in", "radius_out", "ang_N_cw", "ang_E_cw", "pair_phys", "armA_then_B"):
    order = ORD[oname]
    for chan in ("tone_med", "tone_mean", "zwj", "tone_mod", "has_mod", "parity_pos", "crack_flag"):
        bits = [CH[p][chan] for p in order]
        for mode in ("msb", "lsb"):
            test(pack(bits, mode), f"{oname}/{chan}/{mode}")

print(f"\nphys_sweep: tested={tested} unique_scalars hits={len(hits)}")
if not hits:
    print("NO ORACLE HITS from physical-order / fold / arm-swap readings.")
json.dump({"tested": tested, "hits": [h[0] for h in hits]},
          open(os.path.join(ROOT, "results", "phys_sweep.json"), "w"), indent=2)