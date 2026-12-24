"""Crack read-order families (families 2 & 4 of the crack task).

Slot-based read orders differ only where the crack permutes glyphs:
  C : claimed occupants in canonical slot order (== pos order; baseline)
  P : physical occupants in canonical slot order  (= sigma^-1 applied to labels)
  S : glyph whose CLAIMED label is sigma(slot)    (= sigma applied to labels)
where sigma = 6-cycle 100A->101A->102A->100B->101B->102B->100A plus
transpositions 108A<->109A, 108B<->109B (results/crack_permutation.json).

Geometry orders (pos / radius in-out / angle) read measured centroids and are
label-independent; only the arm channel there is gauge-sensitive.

Layer 1 (no gauge): 7 orders x 26 channels x 10 int variants (whole/head8/
  head16/tail8/tail16 bytes, BE+LE).
Layer 2 (arm gauge, family 4): all 2^5 = 32 A/B assignments at the 5 crack
  pairs {100,101,102,108,109}:
   (a) arm-bit flip on every order (geometry orders: bit-flip only)
   (b) within-pair glyph swap on slot orders C/P/S, primary channels
   (c) combined flip+swap for the arm channel on slot orders
  plus the GLOBAL arm gauge (author: "does globally swapping the two arms
  preserve the answer?"): arm-bit complement on all orders + full 128-pair
  swap on slot orders.
Bonus: crack-only 10-bit reads (all 32 gauges) as small scalars.

Every candidate goes through oracle.check_int (d/k/c roles). Dedup by value.
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import Sweep, oracle, build_features, CELLS  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PHYS = json.load(open(os.path.join(ROOT, "data", "cells256_physical.json"), encoding="utf-8"))
PERM = json.load(open(os.path.join(ROOT, "results", "crack_permutation.json"), encoding="utf-8"))

sw = Sweep("crack_orders")
C = lambda m, lbl: sw.check(m, lbl)

# ---------------------------------------------------------------- geometry
SLOTS = [f"{p}{s}" for p in range(8, 136) for s in ("A", "B")]  # canonical order
assert len(SLOTS) == 256

sigma = {s: s for s in SLOTS}
for cyc in PERM["permutation_cycles"]:
    for i, s in enumerate(cyc):
        sigma[s] = cyc[(i + 1) % len(cyc)]

PHYSB = {c["pos"]: c for c in PHYS}
CLAIM = {c["pos"]: c for c in CELLS}
claim_map, phys_map = {}, {}
for c in CELLS:
    claim_map[f"{c['pair_n']}{c['side']}"] = c
    assert PHYSB[c["pos"]]["claimed_pair_n"] == c["pair_n"]
    assert PHYSB[c["pos"]]["claimed_side"] == c["side"]
for c in PHYS:
    phys_map[f"{c['pair_n']}{c['side']}"] = c
assert len(claim_map) == 256 and len(phys_map) == 256

# verify sigma against the pixel-verified rows
for row in PERM["crack_rows"]:
    assert sigma[row["claimed"]] == row["physical"], row["pos"]

order_C = [claim_map[s]["pos"] for s in SLOTS]
order_P = [phys_map[s]["pos"] for s in SLOTS]
order_S = [claim_map[sigma[s]]["pos"] for s in SLOTS]
assert order_C == list(range(1, 257)), "claimed-slot order must equal pos order"

# geometry orders from measured centroids (cells256.json cx/cy are physical)
order_pos = list(range(1, 257))
order_rad_in = sorted(range(1, 257), key=lambda p: (CELLS[p - 1]["radius"], p))
order_rad_out = sorted(range(1, 257), key=lambda p: (-CELLS[p - 1]["radius"], p))
order_angle = sorted(range(1, 257), key=lambda p: (CELLS[p - 1]["angle_deg"], p))

BASE_ORDERS = {
    "C": (order_C, "claimed"),
    "P": (order_P, "physical"),
    "S": (order_S, "claimed"),
    "pos": (order_pos, "claimed"),
    "radius_in": (order_rad_in, "claimed"),
    "radius_out": (order_rad_out, "claimed"),
    "angle": (order_angle, "claimed"),
}
SLOT_ORDERS = ("C", "P", "S")

# print the crack region under each slot order (eyeball + report material)
CRACK_SLOTS = ["100A", "100B", "101A", "101B", "102A", "102B",
               "108A", "108B", "109A", "109B"]
for oname in SLOT_ORDERS:
    seq = BASE_ORDERS[oname][0]
    idx = {s: i for i, s in enumerate(SLOTS)}
    print(f"order {oname}: crack-region glyph pos sequence "
          + " ".join(f"{s}:{seq[idx[s]]}" for s in CRACK_SLOTS))

# ---------------------------------------------------------------- channels
FEATS = build_features()          # 25 channels, index = pos-1
meds = sorted(c["med_gray"] for c in CELLS if c["med_gray"] is not None)
n_null_med = 256 - len(meds)
med_med = meds[len(meds) // 2]
FEATS["tone_med"] = [
    1 if (c["med_gray"] is not None and c["med_gray"] >= med_med) else 0
    for c in CELLS
]
CHANNELS = sorted(FEATS.keys())
PRIMARY = ("side", "tone_med", "zwj", "tone_mod")
assert "zwj" in FEATS or True  # zwj comes from k_harness-style derivation below
# k_harness channels zwj / tone_mod are not in common.build_features under
# those names; derive them explicitly (task family 2 names them directly).
def _has_zwj(c):
    return any(int(x, 16) == 0x200D for x in c["unicode"].split("-"))

def _has_tone(c):
    return any(0x1F3FB <= int(x, 16) <= 0x1F3FF for x in c["unicode"].split("-"))

FEATS["zwj"] = [1 if _has_zwj(c) else 0 for c in CELLS]
FEATS["tone_mod"] = [1 if _has_tone(c) else 0 for c in CELLS]
CHANNELS = sorted(FEATS.keys())
print(f"channels: {len(CHANNELS)} ({', '.join(CHANNELS)})")
print(f"med_gray nulls: {n_null_med}; median split value: {med_med}")

# ---------------------------------------------------------------- packing
def int_variants(bits):
    """256-bit sequence -> 10 integer variants (whole/head/tail 8/16B, BE+LE)."""
    assert len(bits) == 256
    s = "".join(map(str, bits))
    b = bytes(int(s[i:i + 8], 2) for i in range(0, 256, 8))
    out = {}
    out["whole"] = int.from_bytes(b, "big")
    out["whole_rev"] = int.from_bytes(b, "little")
    for n in (8, 16):
        out[f"head{n}"] = int.from_bytes(b[:n], "big")
        out[f"head{n}_rev"] = int.from_bytes(b[:n], "little")
        out[f"tail{n}"] = int.from_bytes(b[-n:], "big")
        out[f"tail{n}_rev"] = int.from_bytes(b[-n:], "little")
    return out


def msb_lsb(bits):
    v_msb = int("".join(map(str, bits)), 2)
    v_lsb = int("".join(map(str, reversed(bits))), 2)
    return v_msb, v_lsb


def arm_bits(seq, gauge, side_source):
    """Arm bit per glyph; gauge flips side label for crack-pair members."""
    bits = []
    for p in seq:
        src = PHYSB[p] if side_source == "physical" else CLAIM[p]
        pair = src["pair_n"]
        side = src["side"]
        b = 1 if side == "B" else 0
        if pair in gauge:
            b ^= 1
        bits.append(b)
    return bits


def swap_pairs(seq, gauge):
    """Slot-order gauge: swap the two glyphs sitting at each gauged pair."""
    out = list(seq)
    for pair in gauge:
        i = 2 * (pair - 8)
        out[i], out[i + 1] = out[i + 1], out[i]
    return out


# ---------------------------------------------------------------- layer 1
base_count = 0
for oname, (seq, side_src) in BASE_ORDERS.items():
    for chan in CHANNELS:
        bits = [FEATS[chan][p - 1] for p in seq]
        for vname, v in int_variants(bits).items():
            C(v, f"f2/{oname}/{chan}/{vname}")
            base_count += 1
print(f"layer1 checks queued: {base_count}")

# ---------------------------------------------------------------- layer 2
CRACK_PAIRS = [100, 101, 102, 108, 109]
gauge_count = 0
for mask in range(32):
    gauge = {CRACK_PAIRS[i] for i in range(5) if (mask >> i) & 1}
    glbl = "".join(str(p) for p in sorted(gauge)) or "none"

    # (a) arm-bit flip on every order (geometry orders: bits only)
    for oname, (seq, side_src) in BASE_ORDERS.items():
        bits = arm_bits(seq, gauge, side_src)
        vm, vl = msb_lsb(bits)
        C(vm, f"f4a/arm/{oname}/g{glbl}/msb")
        C(vl, f"f4a/arm/{oname}/g{glbl}/lsb")
        gauge_count += 2

    # (b) within-pair swap on slot orders, primary channels (bits follow glyphs)
    for oname in SLOT_ORDERS:
        seq = swap_pairs(BASE_ORDERS[oname][0], gauge)
        for chan in PRIMARY:
            bits = [FEATS[chan][p - 1] for p in seq]
            vm, vl = msb_lsb(bits)
            C(vm, f"f4b/{chan}/{oname}swap/g{glbl}/msb")
            C(vl, f"f4b/{chan}/{oname}swap/g{glbl}/lsb")
            gauge_count += 2

        # (c) combined flip+swap for the arm channel on slot orders
        bits = arm_bits(seq, gauge, BASE_ORDERS[oname][1])
        vm, vl = msb_lsb(bits)
        C(vm, f"f4c/arm/{oname}swap/g{glbl}/msb")
        C(vl, f"f4c/arm/{oname}swap/g{glbl}/lsb")
        gauge_count += 2

# global arm gauge: complement arm bits on all orders
ALL_PAIRS = set(range(8, 136))
for oname, (seq, side_src) in BASE_ORDERS.items():
    bits = [1 - b for b in arm_bits(seq, set(), side_src)]
    vm, vl = msb_lsb(bits)
    C(vm, f"f4global/armcomp/{oname}/msb")
    C(vl, f"f4global/armcomp/{oname}/lsb")
    gauge_count += 2
    # full 128-pair swap on slot orders (all pairs, primary channels)
    if oname in SLOT_ORDERS:
        seqs = swap_pairs(seq, ALL_PAIRS)
        for chan in PRIMARY:
            bts = [FEATS[chan][p - 1] for p in seqs]
            vm, vl = msb_lsb(bts)
            C(vm, f"f4global/{chan}/{oname}allswap/msb")
            C(vl, f"f4global/{chan}/{oname}allswap/lsb")
            gauge_count += 2

# ---------------------------------------------------------------- bonus
# crack-only 10-bit reads (all 32 gauges) + padded 16/32-bit variants
CRACK_POS = list(range(185, 191)) + list(range(201, 205))
for chan in PRIMARY:
    bits = [FEATS[chan][p - 1] for p in CRACK_POS]
    s10 = "".join(map(str, bits))
    v10 = int(s10, 2)
    C(v10, f"bonus/crack10/{chan}")
    C(int(s10.ljust(16, "0"), 2), f"bonus/crack16pad/{chan}")
    C(int(s10.rjust(16, "0"), 2), f"bonus/crack16padl/{chan}")
    C(int(s10.ljust(32, "0"), 2), f"bonus/crack32pad/{chan}")
    C(int(s10.rjust(32, "0"), 2), f"bonus/crack32padl/{chan}")
for mask in range(32):
    gauge = {CRACK_PAIRS[i] for i in range(5) if (mask >> i) & 1}
    bits = arm_bits(CRACK_POS, gauge, "claimed")
    C(int("".join(map(str, bits)), 2), f"bonus/crack10arm/g{mask}")

sw.notes.append(
    "layer1: 7 orders (C/P/S slot orders + pos/radius_in/radius_out/angle) x "
    f"{len(CHANNELS)} channels x 10 int variants; layer2: 32 arm gauges x "
    "(arm-flip all orders + primary-channel pair-swap slot orders + combined); "
    "global arm complement + full 128-pair swap; crack-only 10-bit reads. "
    "NOT covered: interleaved multi-channel bit strings, permutation applied "
    "to geometry-order reads, radii/angles of non-crack cells as scalars."
)
res = sw.finish()
print("\nDONE crack_orders")