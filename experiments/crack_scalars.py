"""Crack-derived SCALAR families (families 1, 3, 5, 6 of the crack task).

Ground truth (results/crack_permutation.json, pixel-verified):
  sigma (slot -> physical slot of the glyph claimed for it):
    6-cycle 100A->101A->102A->100B->101B->102B->100A
    transpositions 108A<->109A, 108B<->109B   (ODD overall parity)
  crack pos values: 185-190 (pairs 100,101,102) and 201-204 (pairs 108,109)
  k = pair_n - 8 in {92,93,94,100,101}

Family 1: index sets (pos / pair_n / k / aid / codepoints) -- singles, sums,
          products, XORs, decimal & hex concatenations, per-pair combos,
          cycle-ordered codepoint streams.
Family 3: angular constants (fitted lattice model, task constants, crack
          thetas/bears/deltas) as scaled integers + minimal LCG-seed expansion.
Family 5: crack-shell radii, squares, residuals vs lattice model, shell counts.
Family 6: bounded crack-scalar x {r,s,z} algebra (not previously covered;
          the exhausted 332-ratio battery used only {r,s,z} internals).

Every candidate goes through oracle.check_int (d/k/c roles). Dedup by value.
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import Sweep, oracle  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CELLS = json.load(open(os.path.join(ROOT, "data", "cells256.json"), encoding="utf-8"))
PHYS = json.load(open(os.path.join(ROOT, "data", "cells256_physical.json"), encoding="utf-8"))
MODEL = json.load(open(os.path.join(ROOT, "results", "lattice_model.json")))["model"]
PERM = json.load(open(os.path.join(ROOT, "results", "crack_permutation.json"), encoding="utf-8"))

CRACK_POS = list(range(185, 191)) + list(range(201, 205))  # pos values, 1-based
CRACK = [CELLS[p - 1] for p in CRACK_POS]
PH = {c["pos"]: c for c in PHYS}
PAIRS = [100, 101, 102, 108, 109]
KS = [p - 8 for p in PAIRS]

# sanity: claimed labels consistent between the two files
for c in CRACK:
    ph = PH[c["pos"]]
    assert ph["claimed_pair_n"] == c["pair_n"] and ph["claimed_side"] == c["side"]

sw = Sweep("crack_scalars")
C = lambda m, lbl: sw.check(m, lbl)


def cps(cell):
    return [int(x, 16) for x in cell["unicode"].split("-")]


def fold_xor(xs):
    v = 0
    for x in xs:
        v ^= x
    return v


def prod(xs):
    v = 1
    for x in xs:
        v *= x
    return v


def concat_dec(xs):
    return int("".join(map(str, xs)), 10)


def concat_hex(xs):
    return int("".join(format(x, "x") for x in xs), 16)


# ---------------------------------------------------------------- family 1
POS0 = [p - 1 for p in CRACK_POS]
AIDS = [c["aid"] for c in CRACK]
ALLCP = [cp for c in CRACK for cp in cps(c)]
LOWS = [cp & 0xFF for cp in ALLCP]

sets1 = {
    "pos": CRACK_POS, "pos0": POS0, "pair": PAIRS, "k": KS,
    "aid": AIDS, "cp_all": ALLCP, "cp_low": LOWS,
}
for name, xs in sets1.items():
    for i, x in enumerate(xs):
        C(x, f"f1/{name}[{i}]")
    C(sum(xs), f"f1/{name}/sum")
    C(prod(xs), f"f1/{name}/prod")
    C(fold_xor(xs), f"f1/{name}/xor")
    C(concat_dec(xs), f"f1/{name}/concat_dec")
    C(concat_hex(xs), f"f1/{name}/concat_hex")
    C(concat_dec(list(reversed(xs))), f"f1/{name}/concat_dec_rev")
    C(concat_hex(list(reversed(xs))), f"f1/{name}/concat_hex_rev")

# per-pair (posA, posB) combos: the 5 displaced pairs
for pn, (pa, pb) in zip(PAIRS, [(185, 186), (187, 188), (189, 190), (201, 202), (203, 204)]):
    C(pa * pb, f"f1/pairprod/{pn}")
    C(pa + pb, f"f1/pairsum/{pn}")
    C(int(f"{pa}{pb}"), f"f1/pairconcat/{pn}")
    C(fold_xor([pa, pb]), f"f1/pairxor/{pn}")

# per-cell index combos
for p, c in zip(CRACK_POS, CRACK):
    C(p * c["pair_n"], f"f1/pos_x_pair/{p}")
    C(p + c["pair_n"], f"f1/pos_plus_pair/{p}")
    C(c["pair_n"] * (c["pair_n"] - 8), f"f1/pair_x_k/{c['pair_n']}")
    C(p * c["aid"], f"f1/pos_x_aid/{p}")

# codepoint-derived scalars per crack glyph
for i, c in enumerate(CRACK):
    cs = cps(c)
    C(cs[0], f"f1/cp0_full/{i}")
    C(cs[0] & 0xFF, f"f1/cp0_low/{i}")
    C(int("".join(format(x, "x") for x in cs), 16), f"f1/cpconcat/{i}")
    C(sum(cs), f"f1/cpsum/{i}")

# low-byte stream of the 10 crack glyphs (21 bytes), BE + LE
lb = bytes(LOWS)
C(int.from_bytes(lb, "big"), "f1/lowbytes_be")
C(int.from_bytes(lb, "little"), "f1/lowbytes_le")

# cycle-ordered streams (6-cycle slot order -> glyph pos order, and the two
# transpositions): read glyphs in sigma-chain order instead of pos order
CYC6 = [185, 187, 189, 186, 188, 190]      # 100A,101A,102A,100B,101B,102B
TR1 = [201, 203]                            # 108A<->109A
TR2 = [202, 204]                            # 108B<->109B
for lbl, order in (("cyc6", CYC6), ("cyc6_rev", list(reversed(CYC6))),
                   ("tr12", TR1 + TR2), ("tr12_rev", list(reversed(TR1 + TR2))),
                   ("all10_cycfirst", CYC6 + [201, 202, 203, 204])):
    xs = [[int(x, 16) for x in CELLS[p - 1]["unicode"].split("-")] for p in order]
    flat = [cp for sub in xs for cp in sub]
    C(concat_hex(flat), f"f1/{lbl}/cpconcat_hex")
    C(int("".join(format(cp & 0xFF, "02x") for cp in flat), 16), f"f1/{lbl}/lowconcat_hex")
    C(int.from_bytes(bytes(cp & 0xFF for cp in flat), "big"), f"f1/{lbl}/lowbytes_be")
    C(int.from_bytes(bytes(cp & 0xFF for cp in flat), "little"), f"f1/{lbl}/lowbytes_le")
    C(sum(p * (cp + 1) for p, sub in zip(order, xs) for cp in sub), f"f1/{lbl}/weighted")

# ---------------------------------------------------------------- family 3
FLOATS = {
    "b0A": MODEL["A"]["b0"], "stepA": MODEL["A"]["step"],
    "B0A": MODEL["A"]["B0"], "C0A": MODEL["A"]["C0"],
    "b0B": MODEL["B"]["b0"], "stepB": MODEL["B"]["step"],
    "B0B": MODEL["B"]["B0"], "C0B": MODEL["B"]["C0"],
    "task_theta0": 90.05, "task_step": 49.73946,
    "task_B0": 50.6057, "task_C0": 75.4179,
    "site_offset": 49.74, "arm_offset": 177.0,
}
for c in CRACK:
    FLOATS[f"angle_{c['pos']}"] = c["angle_deg"]
    FLOATS[f"bear_{c['pos']}"] = PH[c["pos"]]["bear"]
FLOATS["b0B_minus_b0A"] = (MODEL["B"]["b0"] - MODEL["A"]["b0"]) % 360.0
FLOATS["stepB_minus_stepA"] = MODEL["B"]["step"] - MODEL["A"]["step"]
FLOATS["B0B_minus_B0A"] = MODEL["B"]["B0"] - MODEL["A"]["B0"]
FLOATS["C0B_minus_C0A"] = MODEL["B"]["C0"] - MODEL["A"]["C0"]

SCALES = (1, 10, 100, 1000, 10 ** 4, 10 ** 5, 10 ** 6, 10 ** 8)
for name, f in FLOATS.items():
    for sc in SCALES:
        C(int(f * sc), f"f3/{name}/x{sc}")
    C(round(f), f"f3/{name}/round")

# angular displacement / physical distance per crack row (from pixel verify)
for row in PERM["crack_rows"]:
    p = row["pos"]
    C(int(round(row["dang_deg"] * 100)), f"f3/dang100/{p}")
    C(int(round(row["dang_deg"] * 1000)), f"f3/dang1000/{p}")
    C(int(round(row["disp_px"] * 100)), f"f3/disp100/{p}")
    C(int(round(row["disp_px"])), f"f3/disp/{p}")
    C(int(round(row["margin_px"] * 100)), f"f3/margin100/{p}")


def lcg8(seed, n=8):
    x = seed & 0xFFFFFFFFFFFFFFFF
    out = bytearray()
    while len(out) < n:
        x = (x * 6364136223846793005 + 1442695040888963407) & 0xFFFFFFFFFFFFFFFF
        out += x.to_bytes(8, "big")
    return bytes(out[:n])


for seed in (sum(CRACK_POS), int(49.73946 * 10 ** 6), int(90.05 * 100),
             int(MODEL["A"]["step"] * 10 ** 5), int(49.74 * 10 ** 6)):
    C(int.from_bytes(lcg8(seed), "big"), f"f3/lcg8/{seed}")
    C(int.from_bytes(lcg8(seed, 32), "big"), f"f3/lcg32/{seed}")

# ---------------------------------------------------------------- family 5
RADII = [c["radius"] for c in CRACK]
RADPH = [PH[p]["rad"] for p in CRACK_POS]
for i, (r, rp) in enumerate(zip(RADII, RADPH)):
    for sc in (1, 10, 100, 1000):
        C(int(r * sc), f"f5/radius[{i}]/x{sc}")
    C(int(r * r), f"f5/radius2/{i}")
    C(int(rp * 100), f"f5/radphys/{i}")
    C(int(round((rp - r) * 10 ** 6)), f"f5/raddelta/{i}")

ri100 = [int(r * 100) for r in RADII]
C(sum(ri100), "f5/radius100_sum")
C(prod(ri100), "f5/radius100_prod")
C(fold_xor(ri100), "f5/radius100_xor")
C(concat_dec(ri100), "f5/radius100_concat")

# residual of each crack radius vs the sqrt-law prediction for its PHYSICAL slot
for p in CRACK_POS:
    ph = PH[p]
    side = ph["side"]
    kk = ph["pair_n"] - 8
    pred = MODEL[side]["B0"] + MODEL[side]["C0"] * (kk + 0.5) ** 0.5
    resid = ph["rad"] - pred
    C(int(round(resid * 100)), f"f5/rresid100/{p}")
    C(int(round(abs(resid) * 10 ** 6)), f"f5/rresid_abs1e6/{p}")

# shell / structure counts
for v, lbl in [(256, "ncells"), (128, "npairs"), (127, "nshells_inner"),
               (135, "last_pair"), (8, "first_pair"), (5, "crack_pairs"),
               (10, "crack_cells"), (6, "cycle_len"), (2, "transpositions"),
               (3, "n_cycles"), (1, "odd_parity"), (49, "site_deg_int"),
               (92, "k_min"), (101, "k_max")]:
    C(v, f"f5/count/{lbl}")

# ---------------------------------------------------------------- family 6
s, r, z, N = oracle.s, oracle.r, oracle.z, oracle.N
base_scalars = {
    "sum_pos": sum(CRACK_POS),
    "prod_pos": prod(CRACK_POS),
    "concat_pos": concat_dec(CRACK_POS),
    "sum_pair": sum(PAIRS),
    "prod_pair": prod(PAIRS),
    "concat_pair": concat_dec(PAIRS),
    "sum_k": sum(KS),
    "concat_k": concat_dec(KS),
    "lowbytes": int.from_bytes(lb, "big"),
    "cpconcat": concat_hex(ALLCP),
    "radius100_sum": sum(ri100),
    "xor_pos": fold_xor(CRACK_POS),
}
OPS = {
    "x_s": lambda m: m * s % N,
    "x_r": lambda m: m * r % N,
    "x_z": lambda m: m * z % N,
    "add_z": lambda m: (m + z) % N,
    "sub_z": lambda m: (m - z) % N,
    "x_s_add_z": lambda m: (m * s + z) % N,
    "x_r_add_z": lambda m: (m * r + z) % N,
    "x_s_sub_z": lambda m: (m * s - z) % N,
    "neg": lambda m: (-m) % N,
    "inv": lambda m: pow(m % N, -1, N) if m % N else 0,
}
for bn, bv in base_scalars.items():
    for on, fn in OPS.items():
        C(fn(bv), f"f6/{bn}/{on}")

sw.notes.append("families: f1 index-set combos, f3 angular constants+scales+LCG seeds, "
                "f5 crack radii/residuals/counts, f6 bounded crack x {r,s,z} algebra")
res = sw.finish()
print("\nDONE crack_scalars")