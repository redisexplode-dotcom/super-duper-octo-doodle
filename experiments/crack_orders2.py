"""Supplement to crack_orders.py — closes the remaining family-2 gaps:

  (i)  per-cell XOR of channel pairs (arm/tone_med/zwj/tone_mod) on C/P/S/pos
  (ii) per-cell 2-bit interleaves of channel pairs -> 512-bit ints (mod N)
  (iii) 4-channel XOR (arm ^ tone_med ^ zwj ^ tone_mod)
  (iv) global arm gauge COMBINED (complement + full 128-pair swap) on slot orders
  (v)  channel population census (degeneracy report)

All through oracle.check_int; dedup by value.
"""
import json
import os
import sys
from itertools import combinations

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import Sweep, oracle, build_features, CELLS  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PHYS = json.load(open(os.path.join(ROOT, "data", "cells256_physical.json"), encoding="utf-8"))
PERM = json.load(open(os.path.join(ROOT, "results", "crack_permutation.json"), encoding="utf-8"))

sw = Sweep("crack_orders2")
C = lambda m, lbl: sw.check(m, lbl)

SLOTS = [f"{p}{s}" for p in range(8, 136) for s in ("A", "B")]
sigma = {s: s for s in SLOTS}
for cyc in PERM["permutation_cycles"]:
    for i, s in enumerate(cyc):
        sigma[s] = cyc[(i + 1) % len(cyc)]
claim_map = {f"{c['pair_n']}{c['side']}": c for c in CELLS}
phys_map = {f"{c['pair_n']}{c['side']}": c for c in PHYS}
order_C = list(range(1, 257))
order_P = [phys_map[s]["pos"] for s in SLOTS]
order_S = [claim_map[sigma[s]]["pos"] for s in SLOTS]
ORDERS = {"C": order_C, "P": order_P, "S": order_S, "pos": order_C}

FEATS = build_features()
meds = sorted(c["med_gray"] for c in CELLS if c["med_gray"] is not None)
FEATS["tone_med"] = [1 if (c["med_gray"] is not None and c["med_gray"] >= meds[len(meds) // 2]) else 0
                     for c in CELLS]
FEATS["zwj"] = [1 if any(int(x, 16) == 0x200D for x in c["unicode"].split("-")) else 0 for c in CELLS]
FEATS["tone_mod"] = [1 if any(0x1F3FB <= int(x, 16) <= 0x1F3FF for x in c["unicode"].split("-")) else 0
                     for c in CELLS]
PRIMARY = ("side", "tone_med", "zwj", "tone_mod")

# ---- (v) census -----------------------------------------------------------
print("channel census (ones across 256 cells):")
for ch in PRIMARY:
    print(f"  {ch}: {sum(FEATS[ch])}")

def seq_bits(chan, seq):
    return [FEATS[chan][p - 1] for p in seq]

def msb_lsb(bits):
    return int("".join(map(str, bits)), 2), int("".join(map(str, reversed(bits))), 2)

# ---- (i) channel-pair XOR --------------------------------------------------
for a, b in combinations(PRIMARY, 2):
    for oname, seq in ORDERS.items():
        bits = [x ^ y for x, y in zip(seq_bits(a, seq), seq_bits(b, seq))]
        vm, vl = msb_lsb(bits)
        C(vm, f"sup/xor/{a}^{b}/{oname}/msb")
        C(vl, f"sup/xor/{a}^{b}/{oname}/lsb")

# ---- (ii) channel-pair 2-bit interleave (512-bit) --------------------------
for a, b in combinations(PRIMARY, 2):
    for oname, seq in ORDERS.items():
        ba, bb = seq_bits(a, seq), seq_bits(b, seq)
        inter = [x for pair in zip(ba, bb) for x in pair]
        v = int("".join(map(str, inter)), 2) % oracle.N
        C(v, f"sup/interleave/{a}|{b}/{oname}")
        v2 = int("".join(map(str, reversed(inter))), 2) % oracle.N
        C(v2, f"sup/interleave/{a}|{b}/{oname}/rev")

# ---- (iii) 4-channel XOR ---------------------------------------------------
for oname, seq in ORDERS.items():
    bits = [x[0] ^ x[1] ^ x[2] ^ x[3] for x in zip(*(seq_bits(ch, seq) for ch in PRIMARY))]
    vm, vl = msb_lsb(bits)
    C(vm, f"sup/xor4/all/{oname}/msb")
    C(vl, f"sup/xor4/all/{oname}/lsb")

# ---- (iv) global gauge combined: complement + full swap on slot orders -----
ALL_PAIRS = set(range(8, 136))
PHYSB = {c["pos"]: c for c in PHYS}
CLAIM = {c["pos"]: c for c in CELLS}
for oname, seq in (("C", order_C), ("P", order_P), ("S", order_S)):
    side_src = "physical" if oname == "P" else "claimed"
    swapped = list(seq)
    for pair in ALL_PAIRS:
        i = 2 * (pair - 8)
        swapped[i], swapped[i + 1] = swapped[i + 1], swapped[i]
    bits = []
    for p in swapped:
        src = PHYSB[p] if side_src == "physical" else CLAIM[p]
        b = 1 if src["side"] == "B" else 0
        bits.append(1 - b)  # global complement
    vm, vl = msb_lsb(bits)
    C(vm, f"sup/global/armswapcomp/{oname}/msb")
    C(vl, f"sup/global/armswapcomp/{oname}/lsb")

sw.notes.append("supplement: channel-pair XOR + 2-bit interleave (512-bit mod N) on "
                "C/P/S/pos; 4-channel XOR; global arm complement+swap combined on slot orders")
res = sw.finish()
print("\nDONE crack_orders2")