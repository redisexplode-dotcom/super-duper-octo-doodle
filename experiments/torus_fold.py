"""Torus / fold sweep.

Hypothesis (user lead): the 256 emoji cells form a toroidal (or folded) board.
Read the board in many torus-compatible ways, take one-bit-per-cell channels
(side, tone class, luminance class, gender, direction, codepoint bits, ...),
pack 256 bits into 32-byte scalars, and test every scalar as d / k / c.

Families covered:
  1. 16x16 grids built from draw order and from angular order.
  2. Dihedral (rotate/mirror), snake rows/cols, skew/twist folds
     (r,c)->(r,(c+k*r) mod 16), diagonal walks, and all 16x16 torus
     translations applied to base read orders.
  3. Complement and 4 packings per stream (MSB/LSB-First x BE/LE bytes).
  4. Fold-pair channels: 128 pair bits (XOR across a fold) for channel pairs,
     combined into 32-byte scalars (concat and interleaved).
"""
import os
import sys
from itertools import combinations

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import CELLS, Sweep, build_features, bits_to_int, oracle  # noqa: E402

MASK256 = (1 << 256) - 1
N = oracle.N


def bitrev256(v):
    r = 0
    for _ in range(256):
        r = (r << 1) | (v & 1)
        v >>= 1
    return r


FEATS = {k: v for k, v in build_features().items() if 0 < sum(v) < 256}

DRAW_GRID = [[16 * r + c for c in range(16)] for r in range(16)]
ANG_ORDER = sorted(range(256), key=lambda i: CELLS[i]["angle_deg"])
ANG_GRID = [[ANG_ORDER[16 * r + c] for c in range(16)] for r in range(16)]


def read_row(G):
    return [G[r][c] for r in range(16) for c in range(16)]


def read_col(G):
    return [G[r][c] for c in range(16) for r in range(16)]


def read_snake_row(G):
    out = []
    for r in range(16):
        cols = range(16) if r % 2 == 0 else range(15, -1, -1)
        out.extend(G[r][c] for c in cols)
    return out


def rot90(G):
    return [[G[15 - c][r] for c in range(16)] for r in range(16)]


def mirror(G):
    return [[G[r][15 - c] for c in range(16)] for r in range(16)]


def transpose(G):
    return [[G[c][r] for c in range(16)] for r in range(16)]


def base_perms(G):
    """Named read-order permutations (lists of 256 cell indices)."""
    out = {}
    out["row"] = read_row(G)
    out["col"] = read_col(G)
    out["snake_row"] = read_snake_row(G)
    # dihedral x {row, col}
    for flip in (0, 1):
        H = mirror(G) if flip else G
        for rot in range(4):
            if rot:
                H = rot90(H)
            out[f"dihedral_f{flip}_r{rot}_row"] = read_row(H)
            out[f"dihedral_f{flip}_r{rot}_col"] = read_col(H)
    # skew / twisted folds: (r,c) -> (r,(c+k*r) mod 16)
    for k in range(1, 16):
        S = [[G[r][(c + k * r) % 16] for c in range(16)] for r in range(16)]
        out[f"skew_row_{k}"] = read_row(S)
        out[f"skew_col_{k}"] = read_col(S)
    # diagonal walks
    cells = [(r, c) for r in range(16) for c in range(16)]
    for d in range(16):
        out[f"diag_{d}"] = [G[r][c] for (r, c) in sorted(cells, key=lambda rc: ((rc[0] + rc[1] + d) % 16, rc[0]))]
        out[f"antidiag_{d}"] = [G[r][c] for (r, c) in sorted(cells, key=lambda rc: ((rc[0] - rc[1] + d) % 16, rc[0]))]
    # torus translations applied to a few base read orders
    for dr in range(16):
        for dc in range(16):
            T = [[G[(r + dr) % 16][(c + dc) % 16] for c in range(16)] for r in range(16)]
            out[f"t_row_{dr}_{dc}"] = read_row(T)
            out[f"t_col_{dr}_{dc}"] = read_col(T)
            if dr == 0 and dc == 0:
                continue
    # translations of skew1 and snake rows
    for dr in range(16):
        for dc in range(16):
            T = [[G[(r + dr) % 16][(c + dc) % 16] for c in range(16)] for r in range(16)]
            S = [[T[r][(c + r) % 16] for c in range(16)] for r in range(16)]
            out[f"tskew1_{dr}_{dc}"] = read_row(S)
            out[f"tsnake_{dr}_{dc}"] = read_snake_row(T)
    return out


def stream_variants(bits):
    """Return dict name->int for a 256-bit stream in 6 variants."""
    v = bits_to_int(bits, True)
    out = {"msb": v, "msb_le": int.from_bytes(v.to_bytes(32, "big")[::-1], "big")}
    vr = bitrev256(v)
    out["lsb"] = vr
    out["lsb_le"] = int.from_bytes(vr.to_bytes(32, "big")[::-1], "big")
    cv = v ^ MASK256
    out["cmsb"] = cv
    out["cmsb_le"] = int.from_bytes(cv.to_bytes(32, "big")[::-1], "big")
    cvr = vr ^ MASK256
    out["clsb"] = cvr
    return out


def run():
    sw = Sweep("torus_fold")
    sw.notes.append("features: " + ",".join(FEATS.keys()))

    perms = {}
    for gname, G in (("draw", DRAW_GRID), ("ang", ANG_GRID)):
        for pname, perm in base_perms(G).items():
            perms[f"{gname}:{pname}"] = perm
    sw.notes.append(f"read_perms={len(perms)}")

    for pname, perm in perms.items():
        for fname, bits in FEATS.items():
            # bits[cell] -> stream according to perm
            b = [bits[i] for i in perm]
            for vname, v in stream_variants(b).items():
                sw.candidates += 1
                sw.check(v, f"torus {pname} {fname} {vname}")

    # ---- fold-pair channels ------------------------------------------------
    def pair_folds(G):
        folds = {}
        # geometric folds on the 16x16 grid
        folds["mirror_row"] = [(r * 16 + c, (15 - r) * 16 + c) for r in range(8) for c in range(16)]
        folds["mirror_col"] = [(r * 16 + c, r * 16 + (15 - c)) for r in range(16) for c in range(8)]
        folds["antipodal_grid"] = [(r * 16 + c, (15 - r) * 16 + (15 - c)) for r in range(8) for c in range(16)]
        folds["twist"] = [(r * 16 + c, (15 - r) * 16 + ((c + 8) % 16)) for r in range(8) for c in range(16)]
        # draw-order folds (indices in draw order)
        folds["ab_pairs"] = [(2 * k, 2 * k + 1) for k in range(128)]
        folds["ring_inner_outer_A"] = [(2 * k, 2 * (k + 64)) for k in range(64)]
        folds["ring_inner_outer_B"] = [(2 * k + 1, 2 * (k + 64) + 1) for k in range(64)]
        folds["ring_all"] = folds["ring_inner_outer_A"] + folds["ring_inner_outer_B"]
        folds["k_k64_shift"] = [(k, k + 64) for k in range(128)]
        # map grid pairs -> draw indices
        out = {}
        for name, fl in folds.items():
            if name in ("mirror_row", "mirror_col", "antipodal_grid", "twist"):
                out[name] = [(G[a // 16][a % 16], G[b // 16][b % 16]) for a, b in fl]
            else:
                out[name] = fl
        return out

    folds = pair_folds(DRAW_GRID)
    for fname, pairs in folds.items():
        # pairs may have 128 pairs except 64-pair ring folds -> normalize to 128 pairs
        if len(pairs) != 128:
            continue
        fold_xor = {}
        for ch, bits in FEATS.items():
            fold_xor[ch] = [bits[a] ^ bits[b] for a, b in pairs]

        # channel pairs -> 256-bit scalar in concat and interleaved forms
        for c1, c2 in combinations(FEATS.keys(), 2):
            x1 = fold_xor[c1]
            x2 = fold_xor[c2]
            # concat: channel1 as top/bottom 128 bits
            v = bits_to_int(x1 + x2, True)
            sw.candidates += 2
            sw.check(v, f"foldpair {fname} cat {c1}+{c2} msb")
            sw.check(bitrev256(v), f"foldpair {fname} cat {c1}+{c2} lsb")
            # interleave: 2 bits per pair
            inter = []
            for a, b in zip(x1, x2):
                inter.append(a)
                inter.append(b)
            v = bits_to_int(inter, True)
            sw.candidates += 2
            sw.check(v, f"foldpair {fname} int {c1}+{c2} msb")
            sw.check(bitrev256(v), f"foldpair {fname} int {c1}+{c2} lsb")
            # interleave swapped channel order
            inter2 = []
            for a, b in zip(x1, x2):
                inter2.append(b)
                inter2.append(a)
            sw.check(bits_to_int(inter2, True), f"foldpair {fname} int {c2}+{c1} msb")
        # single-channel fold bits as 16-byte halves: pair with complement/self
        for ch, x in fold_xor.items():
            b16 = bits_to_int(x, True).to_bytes(16, "big")
            for other, y in (("self", b16), ("comp", bytes(255 - q for q in b16))):
                bs = b16 + y
                sw.candidates += 1
                sw.check(int.from_bytes(bs, "big"), f"foldhalf {fname} {ch} {other}")

    res = sw.finish({"read_perms": len(perms), "features": len(FEATS), "folds": len(folds)})
    return res


if __name__ == "__main__":
    run()
