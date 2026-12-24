"""64 Klein-4 square sweep (huanca2 #125/#129).

Group the 256 cells into 64 groups of 4 and encode each group's 4 bit-channel
values as one nibble (64 nibbles = 32 bytes).  Test every bit ordering, nibble
ordering, byte order, cyclic nibble rotation, plus pair-XOR codes
(b0^b1, b2^b3, b0^b2, b1^b3) and channel-pair combinations.
"""
import os
import sys
from itertools import combinations, permutations

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import CELLS, Sweep, build_features  # noqa: E402

FEATS = {k: v for k, v in build_features().items() if 0 < sum(v) < 256}
ANG = sorted(range(256), key=lambda i: CELLS[i]["angle_deg"])


def groupings():
    G = {}
    G["ring_k_k64"] = [[2 * k, 2 * k + 1, 2 * (k + 64), 2 * (k + 64) + 1] for k in range(64)]
    G["ring_same_side"] = [[2 * k, 2 * (k + 64), 2 * k + 1, 2 * (k + 64) + 1] for k in range(64)]
    G["consec_pairs"] = [[4 * j, 4 * j + 1, 4 * j + 2, 4 * j + 3] for j in range(64)]
    G["pos_stride64"] = [[j, j + 64, j + 128, j + 192] for j in range(64)]
    G["ang_quad"] = [[ANG[j], ANG[j + 64], ANG[j + 128], ANG[j + 192]] for j in range(64)]
    G["ang_block4"] = [[ANG[4 * j + i] for i in range(4)] for j in range(64)]
    return G


def nibbles_to_ints(nibs, hi_first=True):
    """Pack 64 nibbles into 32 bytes -> candidate ints (BE/LE bytes)."""
    bs = bytearray()
    for i in range(0, 64, 2):
        a, b = nibs[i], nibs[i + 1]
        bs.append(((a << 4) | b) if hi_first else ((b << 4) | a))
    b = bytes(bs)
    return [int.from_bytes(b, "big"), int.from_bytes(b, "little")]


def run():
    sw = Sweep("klein4")
    G = groupings()
    sw.notes.append("features: " + ",".join(FEATS.keys()))
    sw.notes.append("groupings: " + ",".join(G.keys()))

    # ---- 1. direct 4-bit nibble encoding of each group ---------------------
    # all 24 cell->bit orders, both nibble orders, both byte orders
    order_perms = list(permutations(range(4)))
    for gname, groups in G.items():
        for ch, vals in FEATS.items():
            for op in order_perms:
                nibs = [vals[groups[g][op[0]]] | (vals[groups[g][op[1]]] << 1) |
                        (vals[groups[g][op[2]]] << 2) | (vals[groups[g][op[3]]] << 3) for g in range(64)]
                for hi in (True, False):
                    for v in nibbles_to_ints(nibs, hi):
                        sw.candidates += 1
                        sw.check(v, f"k4 {gname} {ch} perm{op} hi={hi}")
                # cyclic nibble rotations only for canonical order
                if op == (0, 1, 2, 3):
                    for rot in range(1, 64):
                        rn = nibs[rot:] + nibs[:rot]
                        for hi in (True, False):
                            for v in nibbles_to_ints(rn, hi):
                                sw.candidates += 1
                                sw.check(v, f"k4 {gname} {ch} rot{rot} hi={hi}")

    # ---- 2. pair-XOR codes per channel -------------------------------------
    for gname, groups in G.items():
        for ch, vals in FEATS.items():
            codes = []
            for g in groups:
                b0, b1, b2, b3 = vals[g[0]], vals[g[1]], vals[g[2]], vals[g[3]]
                codes.append([b0 ^ b1, b2 ^ b3, b0 ^ b2, b1 ^ b3])
            for op in order_perms:
                nibs = [c[op[0]] | (c[op[1]] << 1) | (c[op[2]] << 2) | (c[op[3]] << 3) for c in codes]
                for hi in (True, False):
                    for v in nibbles_to_ints(nibs, hi):
                        sw.candidates += 1
                        sw.check(v, f"k4xor {gname} {ch} perm{op} hi={hi}")

    # ---- 3. channel pairs: 2 pair-XOR bits per channel -> 4 bits/group -----
    for gname, groups in G.items():
        for c1, c2 in combinations(FEATS.keys(), 2):
            v1, v2 = FEATS[c1], FEATS[c2]
            nibs = []
            for g in groups:
                a0, a1, a2, a3 = v1[g[0]], v1[g[1]], v1[g[2]], v1[g[3]]
                b0, b1, b2, b3 = v2[g[0]], v2[g[1]], v2[g[2]], v2[g[3]]
                x1, x2 = a0 ^ a1, a2 ^ a3
                y1, y2 = b0 ^ b1, b2 ^ b3
                nibs.append((x1) | (x2 << 1) | (y1 << 2) | (y2 << 3))
            for hi in (True, False):
                for v in nibbles_to_ints(nibs, hi):
                    sw.candidates += 1
                    sw.check(v, f"k4xorpair {gname} {c1}+{c2} hi={hi}")
            # other pairing: (b0^b2, b1^b3)
            nibs = []
            for g in groups:
                a0, a1, a2, a3 = v1[g[0]], v1[g[1]], v1[g[2]], v1[g[3]]
                b0, b1, b2, b3 = v2[g[0]], v2[g[1]], v2[g[2]], v2[g[3]]
                x1, x2 = a0 ^ a2, a1 ^ a3
                y1, y2 = b0 ^ b2, b1 ^ b3
                nibs.append((x1) | (x2 << 1) | (y1 << 2) | (y2 << 3))
            for hi in (True, False):
                for v in nibbles_to_ints(nibs, hi):
                    sw.candidates += 1
                    sw.check(v, f"k4xorpair2 {gname} {c1}+{c2} hi={hi}")

    res = sw.finish({"groupings": len(G), "features": len(FEATS)})
    return res


if __name__ == "__main__":
    run()
