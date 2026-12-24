"""crack_newfam.py — the four NEW families requested after the refined crack.

Re-anchor (results/crack_permutation.json, pixel-measured, supersedes coarse
3-cycle estimate):
  cluster 1 = ONE 6-cycle 100A->101A->102A->100B->101B->102B->100A (the
  102->100 leg flips sides), cluster 2 = TWO 2-cycles 108A<->109A and
  108B<->109B, overall ODD parity. True B-arm offset 179.748 deg (old
  177.38/170.05 were wrong). Red heart (pos 189) physically at slot 100B
  (claimed 102A), displaced ~1006 px.

Does NOT re-run (already oracle-checked negatives):
  k_harness (420), phys_sweep (153), crack_scalars F1/F3/F5/F6 (715),
  crack_orders F2/F4 (1475), crack_orders2 (80).

New assembly families here:
  GA  6-cycle as a group-theoretic object: order/sign/cycle-type invariants,
      Lehmer (factorial-number-system) codes of the 6-cycle and of the full
      10-slot permutation, slot-index displacement invariants (sum/abs/prod
      of physical-minus-claimed), permutation-matrix trace/det/permanent,
      string+byte hash assemblies, sigma^i rotations of the cycle glyph
      order, and hashes of the full-permutation-reordered 256-glyph streams.
  GB  red-heart-at-100B marker: pos / slot-linear-index scalar set, ranks
      among the 10 displaced cells, glyph codepoints, string hashes, LCG
      seeds, and the NEW side-FLIP channel (claimed side != physical side;
      exactly two ones: the 102->100 leg).
  GC  crack geometry as POINTS (not scalars): on-curve tests of (cx,cy) /
      (dx,dy) and centroid deltas at several scales, equality against R/Q,
      a small-multiple sweep for any point that lands on the curve, plus raw
      coordinate scalar assemblies (cx/cy/dx/dy were never tested before).
  GD  corrected offset constants: round(f*10^k) of every lattice-model float
      (F3 only truncated with int()), the refined rounded values (179.748,
      49.738, 0.669, 0.078, 49.741), arcsec/radian conversions, arm-midpoint
      and antipodal-defect constants, winding-turn numbers, LCG/hash seeds.

Every candidate goes through oracle.check_int (d/k/c roles); dedup by value.
"""
import hashlib
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import Sweep, oracle, CELLS  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PHYS = json.load(open(os.path.join(ROOT, "data", "cells256_physical.json"), encoding="utf-8"))
PERM = json.load(open(os.path.join(ROOT, "results", "crack_permutation.json"), encoding="utf-8"))
MODEL = json.load(open(os.path.join(ROOT, "results", "lattice_model.json")))["model"]

PH = {c["pos"]: c for c in PHYS}
CRACK_POS = list(range(185, 191)) + list(range(201, 205))
CLAIM = {c["pos"]: c for c in CELLS}
HEART = PH[189]

sw = Sweep("crack_newfam")
C = lambda m, lbl: sw.check(m, lbl)
fam_counts = {}


def fam(name):
    before = sw.checked
    return lambda: fam_counts.__setitem__(name, sw.checked - before)


def cps(cell):
    return [int(x, 16) for x in cell["unicode"].split("-")]


HASHES = {
    "sha256": hashlib.sha256,
    "sha512": hashlib.sha512,
    "sha1": hashlib.sha1,
    "md5": hashlib.md5,
    "blake2b": hashlib.blake2b,
    "blake2s": hashlib.blake2s,
}


def hash_strings(strings, fam_tag):
    """Hash each string with all 6 hashers -> int -> oracle."""
    for sname, s in strings.items():
        data = s.encode("utf-8") if isinstance(s, str) else s
        for hname, h in HASHES.items():
            C(int.from_bytes(h(data).digest(), "big"), f"{fam_tag}/hash/{sname}/{hname}")


def lcg(seed, n=8):
    x = seed & 0xFFFFFFFFFFFFFFFF
    out = bytearray()
    while len(out) < n:
        x = (x * 6364136223846793005 + 1442695040888963407) & 0xFFFFFFFFFFFFFFFF
        out += x.to_bytes(8, "big")
    return bytes(out[:n])


def lehmer_code(perm):
    n = len(perm)
    return [sum(1 for j in range(i + 1, n) if perm[j] < perm[i]) for i in range(n)]


def lehmer_value(code):
    n = len(code)
    return sum(c * math.factorial(n - 1 - i) for i, c in enumerate(code))


def slot_idx(s):
    """Linear 0-based slot index: pair 8..135 x side A/B."""
    return (int(s[:-1]) - 8) * 2 + (1 if s[-1] == "B" else 0)


# ============================================================ family GA
end_ga = fam("GA")
CYC = ["100A", "101A", "102A", "100B", "101B", "102B"]
TR1 = ["108A", "109A"]
TR2 = ["108B", "109B"]
cyc_arrow = "->".join(CYC + [CYC[0]])
full_arrow = cyc_arrow + "|" + "<->".join(TR1) + "|" + "<->".join(TR2)

# --- GA1: group invariants as non-bit scalars -------------------------------
# order of 6-cycle = 6; sign = -1 (odd); cycle type (6); full perm = 5+1+1 = 7
# transpositions; overall parity ODD.
invalars = {
    "n_transpositions": 7,          # 5 (6-cycle) + 1 + 1 (2-cycles)
    "six_pow_two": 36,
    "six_mul_seven": 42,
    "six_pow_six": 6 ** 6,          # 46656
    "six_pow_six_m1": 6 ** 6 - 1,
    "six_pow_seven": 6 ** 7,
    "seven_pow_six": 7 ** 6,
    "six_fact": math.factorial(6),       # 720
    "seven_fact": math.factorial(7),     # 5040
    "ten_fact": math.factorial(10),      # 3628800
    "c_ten_six": math.comb(10, 6),       # 210
    "sign_neg1": (-1) % oracle.N,        # sign of an odd permutation
    "ct_622_concat": 622,                # cycle type (6,2,2) as digits
    "ct_counts_concat": 12246,           # (1 six, 2 twos, 246 fixed) as digits
    "ct_counts_concat2": 10246,
    "orbit_sum_pos": 12,                 # + slot-index displacements
    "orbit_sum_neg": -12,                # - slot-index displacements
}
for k, v in invalars.items():
    C(v % oracle.N, f"ga1/{k}")

# --- GA2: permutation-matrix invariants of the 6-cycle ----------------------
# char poly of a 6-cycle permutation matrix = x^6 - 1 -> coeff tuple (1,0,0,0,0,0,-1)
charpoly = (1, 0, 0, 0, 0, 0, -1)
C(int("".join(str(abs(c)) for c in charpoly), 10), "ga2/charpoly_digits")
C((-1) % oracle.N, "ga2/det")            # det = -1
C(1, "ga2/permanent")                    # permanent of a cycle matrix = 1

# --- GA3: Lehmer codes (factorial number system) ----------------------------
# 6-cycle on cycle positions: sigma = [1,2,3,4,5,0]; inverse [5,0,1,2,3,4]
perm6 = [1, 2, 3, 4, 5, 0]
inv6 = [0] * 6
for i, v in enumerate(perm6):
    inv6[v] = i
CRACK_SLOTS10 = ["100A", "100B", "101A", "101B", "102A", "102B", "108A", "108B", "109A", "109B"]
idx10 = {s: i for i, s in enumerate(CRACK_SLOTS10)}
sigma = {s: s for s in [f"{p}{x}" for p in range(8, 136) for x in ("A", "B")]}
for cyc in PERM["permutation_cycles"]:
    for i, s in enumerate(cyc):
        sigma[s] = cyc[(i + 1) % len(cyc)]
perm10 = [idx10[sigma[s]] for s in CRACK_SLOTS10]
inv10 = [0] * 10
for i, v in enumerate(perm10):
    inv10[v] = i
for lbl, perm in (("cyc6", perm6), ("cyc6_inv", inv6), ("perm10", perm10), ("perm10_inv", inv10)):
    code = lehmer_code(perm)
    C(lehmer_value(code), f"ga3/lehmer/{lbl}")
    C(lehmer_value(code[::-1]), f"ga3/lehmer/{lbl}/code_rev")
    C(int("".join(map(str, code)), 10), f"ga3/lehmerdigits/{lbl}")

# --- GA4: slot-index displacement invariants --------------------------------
disps = []
for row in PERM["crack_rows"]:
    disps.append(slot_idx(row["physical"]) - slot_idx(row["claimed"]))
assert sum(disps) == 0, "permutation displacements must sum to zero"
C(abs(sum(disps)), "ga4/disp_sum")
C(sum(abs(d) for d in disps), "ga4/disp_abs_sum")
C(sum(d * d for d in disps), "ga4/disp_sq_sum")
p = 1
for d in disps:
    p *= d
C(p % oracle.N, "ga4/disp_prod")
C(sum(d for d in disps if d > 0), "ga4/disp_pos_sum")
C(-sum(d for d in disps if d < 0), "ga4/disp_neg_abs_sum")
# pair_n-level displacements (physical pair - claimed pair)
pdisps = []
for row in PERM["crack_rows"]:
    pdisps.append(int(row["physical"][:-1]) - int(row["claimed"][:-1]))
C(sum(abs(d) for d in pdisps), "ga4/pdisp_abs_sum")
p2 = 1
for d in pdisps:
    p2 *= d
C(p2 % oracle.N, "ga4/pdisp_prod")
C(sum(d * d for d in pdisps), "ga4/pdisp_sq_sum")

# --- GA5: string / byte assemblies -> hashes --------------------------------
ga_strings = {
    "cyc_arrow": cyc_arrow,
    "cyc_space": " ".join(CYC),
    "cyc_concat": "".join(CYC),
    "cyc_json": json.dumps(PERM["permutation_cycles"], separators=(",", ":")),
    "full_arrow": full_arrow,
    "invar_6_1_6": "6-1-6",
    "invar_616": "616",
    "sideflip_legs": "102A->100B,102B->100A",
}
hash_strings(ga_strings, "ga5")
# raw ASCII of the cycle labels -> direct ints (BE/LE)
for lbl, bs in (("cyc_concat_ascii", "".join(CYC).encode()),
                ("full_ascii", full_arrow.encode())):
    C(int.from_bytes(bs, "big"), f"ga5/raw/{lbl}/be")
    C(int.from_bytes(bs, "little"), f"ga5/raw/{lbl}/le")

# --- GA6: sigma^i rotations of the cycle glyph order ------------------------
CYC6_POS = [185, 187, 189, 186, 188, 190]  # 100A,101A,102A,100B,101B,102B (pos order)
for i in range(6):
    rot = CYC6_POS[i:] + CYC6_POS[:i]
    for lbl, order in (("fwd", rot), ("rev", rot[::-1])):
        flat = [cp for p in order for cp in cps(CLAIM[p])]
        lb = bytes(cp & 0xFF for cp in flat)
        C(int.from_bytes(lb, "big"), f"ga6/cyc{i}/{lbl}/low_be")
        C(int.from_bytes(lb, "little"), f"ga6/cyc{i}/{lbl}/low_le")
        C(int.from_bytes(hashlib.sha256(lb).digest(), "big"), f"ga6/cyc{i}/{lbl}/sha256")

# --- GA7: hashes of full-permutation-reordered 256-glyph streams ------------
SLOTS = [f"{pp}{s}" for pp in range(8, 136) for s in ("A", "B")]
claim_map = {f"{c['pair_n']}{c['side']}": c for c in CELLS}
phys_map = {f"{c['pair_n']}{c['side']}": c for c in PHYS}
order_C = list(range(1, 257))
order_P = [phys_map[s]["pos"] for s in SLOTS]
order_S = [claim_map[sigma[s]]["pos"] for s in SLOTS]
for oname, seq in (("C", order_C), ("P", order_P), ("S", order_S)):
    low = bytes(cps(CELLS[p - 1])[0] & 0xFF for p in seq)          # first-cp low bytes
    lowall = bytes(cp & 0xFF for p in seq for cp in cps(CELLS[p - 1]))
    u32 = b"".join(cp.to_bytes(4, "big") for p in seq for cp in cps(CELLS[p - 1]))
    hexs = "-".join(CELLS[p - 1]["unicode"] for p in seq).encode()
    for lbl, bs in (("cp0low", low), ("cpall_low", lowall), ("cpall_u32be", u32), ("hexascii", hexs)):
        C(int.from_bytes(hashlib.sha256(bs).digest(), "big"), f"ga7/{oname}/{lbl}/sha256")
        C(int.from_bytes(hashlib.sha256(bs[::-1]).digest(), "big"), f"ga7/{oname}/{lbl}/sha256rev")
# crack-only 10-glyph streams under P and S slot orders
crack_seq_P = [phys_map[s]["pos"] for s in
               ["100A", "100B", "101A", "101B", "102A", "102B", "108A", "108B", "109A", "109B"]]
crack_seq_S = [claim_map[sigma[s]]["pos"] for s in
               ["100A", "100B", "101A", "101B", "102A", "102B", "108A", "108B", "109A", "109B"]]
for lbl, seq in (("crackP", crack_seq_P), ("crackS", crack_seq_S)):
    lowall = bytes(cp & 0xFF for p in seq for cp in cps(CELLS[p - 1]))
    C(int.from_bytes(hashlib.sha256(lowall).digest(), "big"), f"ga7/{lbl}/sha256")
end_ga()

# ============================================================ family GB
end_gb = fam("GB")
# --- GB1: marker scalar set -------------------------------------------------
gb_scalars = {
    "pos": 189, "pos0": 188,
    "slot_100B_0based": slot_idx("100B"),   # 185
    "slot_100B_1based": slot_idx("100B") + 1,
    "slot_102A_0based": slot_idx("102A"),   # 188
    "slot_102A_1based": slot_idx("102A") + 1,
    "claimed_pair": 102, "physical_pair": 100,
    "physical_kk": 92, "claimed_kk": 94,
    "aid": HEART["aid"],
    "disp_int": int(HEART["disp_px"]), "disp_round": int(round(HEART["disp_px"])),
    "disp_x10": int(round(HEART["disp_px"] * 10)),
    "disp_x100": int(round(HEART["disp_px"] * 100)),
    "disp_deg_abs": int(round(abs(HEART["disp_deg"]) * 100)),
    "margin_int": int(round(HEART["margin_px"] if "margin_px" in HEART else 80.9)),
    "cx": int(round(HEART["cx"])), "cy": int(round(HEART["cy"])),
    "dx_abs": int(abs(round(HEART["dx"]))), "dy_abs": int(abs(round(HEART["dy"]))),
    "dx_mod": int(round(HEART["dx"])) % oracle.N, "dy_mod": int(round(HEART["dy"])) % oracle.N,
    "rad_x100": int(round(HEART["rad"] * 100)),
    "bear_x100": int(round(HEART["bear"] * 100)),
    "cp_2764": 0x2764, "cp_fe0f": 0xFE0F,
    "cp_concat_hex": 0x2764FE0F,
    "cp_dec_concat": int("2764" + "FE0F", 16),
    "unique_no_tone": 1,   # the only crack glyph without a skin-tone modifier
}
for k, v in gb_scalars.items():
    C(v % oracle.N, f"gb1/{k}")

# --- GB2: ranks of the heart among the 10 displaced cells -------------------
rows = PERM["crack_rows"]
for key, lbl in (("disp_px", "disp"), ("margin_px", "margin")):
    order_desc = sorted(rows, key=lambda r: -r[key])
    order_asc = sorted(rows, key=lambda r: r[key])
    rank_d = [r["pos"] for r in order_desc].index(189) + 1
    rank_a = [r["pos"] for r in order_asc].index(189) + 1
    C(rank_d, f"gb2/{lbl}_rank_desc")
    C(rank_a, f"gb2/{lbl}_rank_asc")
    C(11 - rank_d, f"gb2/{lbl}_rank_desc_inv")
    C(11 - rank_a, f"gb2/{lbl}_rank_asc_inv")
absdeg = sorted(rows, key=lambda r: -abs(r["dang_deg"]))
C([r["pos"] for r in absdeg].index(189) + 1, "gb2/absdeg_rank_desc")

# --- GB3: string hashes ------------------------------------------------------
gb_strings = {
    "red_heart": "red heart",
    "red_heart_cap": "Red Heart",
    "red_heart_up": "RED HEART",
    "heart_word": "heart",
    "heart_sym": "\u2764",
    "heart_sym_vs": "\u2764\ufe0f",
    "cp_stream": "2764-FE0F",
    "cp_concat": "2764FE0F",
    "slot_100B": "100B",
    "slot_102A": "102A",
    "pos_189": "189",
    "disp_1006": "1006",
    "disp_1005_5": "1005.5",
}
hash_strings(gb_strings, "gb3")

# --- GB4: LCG seeds from marker values --------------------------------------
for seed in (189, 188, 185, 186, 1006, 1005, 10084, 65039, 2764, 269, 831, 755, 193):
    C(int.from_bytes(lcg(seed, 8), "big"), f"gb4/lcg8/{seed}")
    C(int.from_bytes(lcg(seed, 32), "big"), f"gb4/lcg32/{seed}")

# --- GB5: side-FLIP channel (NEW channel: claimed side != physical side) ----
flip_bits = [1 if CLAIM[p]["side"] != PH[p]["side"] else 0 for p in range(1, 257)]
assert sum(flip_bits) == 2, f"expected exactly 2 side flips, got {sum(flip_bits)}"
s256 = "".join(map(str, flip_bits))
C(int(s256, 2), "gb5/flip256_msb")
C(int(s256[::-1], 2), "gb5/flip256_lsb")
c10 = "".join(str(flip_bits[p - 1]) for p in CRACK_POS)
C(int(c10, 2), "gb5/flip10")
C(int(c10[::-1], 2), "gb5/flip10_rev")
# heart displacement vector claimed->physical
hx = round(PERM["crack_rows"][4]["physical_xy"][0] - PERM["crack_rows"][4]["claimed_xy"][0])
hy = round(PERM["crack_rows"][4]["physical_xy"][1] - PERM["crack_rows"][4]["claimed_xy"][1])
C(hx % oracle.N, "gb5/heart_vec_dx")
C(hy % oracle.N, "gb5/heart_vec_dy")
C(abs(hx) * 1000 + abs(hy), "gb5/heart_vec_concat")
end_gb()

# ============================================================ family GC
end_gc = fam("GC")
P = oracle.P


def on_curve(x, y):
    return (y * y - x * x * x - 7) % P == 0


def comp(pt):
    return bytes([2 + (pt[1] & 1)]) + pt[0].to_bytes(32, "big")


oncurve_hits = []
points = []
# per-crack-cell coordinate points at several scales
for ppos in CRACK_POS:
    c = PH[ppos]
    cx, cy = int(round(c["cx"])), int(round(c["cy"]))
    dx, dy = int(round(c["dx"])), int(round(c["dy"]))
    for sc in (1, 2, 4, 256, 65536):
        points.append((f"cell{ppos}/cxy/x{sc}", (cx * sc) % P, (cy * sc) % P))
        points.append((f"cell{ppos}/dxy/x{sc}", (dx * sc) % P, (dy * sc) % P))
    points.append((f"cell{ppos}/dxneg_dyneg", (-dx) % P, (-dy) % P))
# centroid deltas: cluster1 (185-190), cluster2 (201-204), all 10
def centroid_from_rows(rows):
    xs_c = sum(r["claimed_xy"][0] for r in rows) / len(rows)
    ys_c = sum(r["claimed_xy"][1] for r in rows) / len(rows)
    xs_p = sum(r["physical_xy"][0] for r in rows) / len(rows)
    ys_p = sum(r["physical_xy"][1] for r in rows) / len(rows)
    return xs_c, ys_c, xs_p, ys_p


for lbl, sub in (("cl1", rows[:6]), ("cl2", rows[6:]), ("all10", rows)):
    xc, yc, xp, yp = centroid_from_rows(sub)
    points.append((f"centroid_{lbl}/phys", int(round(xp)) % P, int(round(yp)) % P))
    points.append((f"centroid_{lbl}/delta", int(round(xp - xc)) % P, int(round(yp - yc)) % P))
# (kk, side) lattice points of the 5 crack pairs
for pn, side in ((100, 0), (101, 0), (102, 0), (108, 0), (109, 0),
                 (100, 1), (101, 1), (102, 1), (108, 1), (109, 1)):
    points.append((f"kkpair/{pn}{'AB'[side]}", pn - 8, side))

n_oncurve = 0
for lbl, x, y in points:
    if not on_curve(x, y):
        continue
    n_oncurve += 1
    pt = (x, y)
    print(f"  [gc] ON-CURVE point: {lbl} = ({x},{y})")
    if comp(pt) == oracle.Rb:
        print(f"    -> equals R ({lbl})")
    if comp(pt) == oracle.Qb:
        print(f"    -> equals Q ({lbl})")
    C(x, f"gc/oncurve/{lbl}/x")
    C(y, f"gc/oncurve/{lbl}/y")
    # small-multiple sweep: is this point m*G / m*R / m*Q for small m?
    for base, base_lbl, upto in ((oracle.G, "G", 65535), (oracle.R, "R", 255), (oracle.Q, "Q", 255)):
        cur = None
        for m in range(1, upto + 1):
            cur = oracle.add(cur, base) if cur is not None else base
            if cur == pt:
                print(f"    -> equals {m}*{base_lbl}")
                C(m, f"gc/mult/{lbl}/{base_lbl}{m}")
                break

# --- raw coordinate scalar assemblies (cx/cy/dx/dy never tested before) -----
for ppos in CRACK_POS:
    c = PH[ppos]
    cx, cy = int(round(c["cx"])), int(round(c["cy"]))
    dx, dy = int(round(c["dx"])), int(round(c["dy"]))
    for v, vn in ((cx, "cx"), (cy, "cy"), (dx, "dx"), (dy, "dy")):
        C(v % oracle.N, f"gc1/{vn}/{ppos}")
        C((-v) % oracle.N, f"gc1/{vn}neg/{ppos}")
        C(abs(v), f"gc1/{vn}abs/{ppos}")
    C(cx * 100000 + cy, f"gc1/cxy_concat/{ppos}")
    C(abs(dx) * 10000 + abs(dy), f"gc1/dxy_concat/{ppos}")
    pair = dx.to_bytes(8, "big", signed=True) + dy.to_bytes(8, "big", signed=True)
    C(int.from_bytes(pair, "big"), f"gc1/dxy_pair_be/{ppos}")
    C(int.from_bytes(pair, "little"), f"gc1/dxy_pair_le/{ppos}")
    cpair = cx.to_bytes(8, "big") + cy.to_bytes(8, "big")
    C(int.from_bytes(cpair, "big"), f"gc1/cxy_pair_be/{ppos}")
    C(int.from_bytes(cpair, "little"), f"gc1/cxy_pair_le/{ppos}")
# centroid deltas as scalars
for lbl, sub in (("cl1", rows[:6]), ("cl2", rows[6:]), ("all10", rows)):
    xc, yc, xp, yp = centroid_from_rows(sub)
    ddx, ddy = int(round(xp - xc)), int(round(yp - yc))
    C(ddx % oracle.N, f"gc1/cdelta_dx/{lbl}")
    C(ddy % oracle.N, f"gc1/cdelta_dy/{lbl}")
    C(abs(ddx) * 10000 + abs(ddy), f"gc1/cdelta_concat/{lbl}")
print(f"  [gc] on-curve points found: {n_oncurve} / {len(points)}")
end_gc()

# ============================================================ family GD
end_gd = fam("GD")
SCALES = (1, 10, 100, 1000, 10 ** 4, 10 ** 5, 10 ** 6, 10 ** 8)
# --- GD1: round(f*10^k) of every lattice-model float (F3 only truncated) ----
for arm in ("A", "B"):
    for const in ("b0", "step", "B0", "C0"):
        f = MODEL[arm][const]
        for sc in SCALES:
            C(int(round(f * sc)), f"gd1/{arm}{const}/round_x{sc}")
# --- GD2: refined rounded constants (parent's pixel-measured values) --------
REFINED = {
    "b0B_rounded": 179.748,
    "stepB_rounded": 49.738,
    "stepA_rounded": 49.741,
    "b0A_rounded": 0.078,
    "ang_std_A": 0.605,
    "ang_std_B": 0.669,
    "rad_std_A": 4.46,
    "rad_std_B": 4.57,
    "antipodal_approx": 179.67,
    "antipodal_defect": 180.0 - (MODEL["B"]["b0"] - MODEL["A"]["b0"]),
    "arm_sum": MODEL["A"]["b0"] + MODEL["B"]["b0"],
    "arm_mid": (MODEL["A"]["b0"] + MODEL["B"]["b0"]) / 2.0,
    "arm_mid_mod90": ((MODEL["A"]["b0"] + MODEL["B"]["b0"]) / 2.0) % 90.0,
    "three_sixty_minus_b0B": 360.0 - MODEL["B"]["b0"],
    "b0B_minus_b0A": (MODEL["B"]["b0"] - MODEL["A"]["b0"]) % 360.0,
    "winding_lo": 12.71,
    "winding_hi": 13.96,
    "two_minus_b0A": 2.0 - MODEL["A"]["b0"],
}
for name, f in REFINED.items():
    for sc in (1, 10, 100, 1000, 10 ** 4, 10 ** 6):
        C(int(round(f * sc)), f"gd2/{name}/round_x{sc}")
# --- GD3: arcsec / radian conversions ---------------------------------------
b0B = MODEL["B"]["b0"]
stepB = MODEL["B"]["step"]
convs = {
    "b0B_arcsec": b0B * 3600.0,
    "b0B_rounded_arcsec": 179.748 * 3600.0,
    "stepB_arcsec": stepB * 3600.0,
    "b0A_arcsec": MODEL["A"]["b0"] * 3600.0,
    "b0B_rad": math.radians(b0B),
    "stepB_rad": math.radians(stepB),
    "b0B_grad": b0B * 400.0 / 360.0,
}
for name, f in convs.items():
    for sc in (1, 10, 100, 10 ** 6):
        C(int(round(f * sc)), f"gd3/{name}/round_x{sc}")
# --- GD4: LCG seeds + string hashes from corrected offsets -------------------
for seed in (179748, 49738, 669, 605, 647091, 647092, 252, 179670, 49737500, 89912654):
    C(int.from_bytes(lcg(seed, 8), "big"), f"gd4/lcg8/{seed}")
    C(int.from_bytes(lcg(seed, 32), "big"), f"gd4/lcg32/{seed}")
hash_strings({
    "deg_179_748": "179.748",
    "deg_49_738": "49.738",
    "deg_b0B_full": "179.74756463670346",
    "deg_stepB_full": "49.737500000008296",
    "deg_49_7375": "49.7375",
}, "gd4")
end_gd()

# ============================================================ finish
sw.notes.append(
    "NEW families only (no re-runs): GA 6-cycle group-theory invariants + "
    "Lehmer codes + displacement invariants + string/stream hashes + sigma^i "
    "rotations; GB red-heart marker (scalars, ranks, hashes, LCG seeds, "
    "side-flip channel); GC geometry points on-curve/R-Q-equality/"
    "small-multiple tests + raw cx/cy/dx/dy scalar assemblies; GD corrected "
    "offset constants (round-variants, arcsec/rad, arm-midpoint, winding, "
    "seeds). All through oracle.check_int, dedup by value."
)
res = sw.finish(extra={"family_counts": fam_counts,
                       "gc_points_tested": len(points),
                       "gc_oncurve_hits": n_oncurve})
print("\nDONE crack_newfam")