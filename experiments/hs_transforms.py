"""Structured byte transforms of the 32-byte HS stream + algebraic combos.

HS = low bytes of the 32 codepoints of the 9 s-selected emojis:
  1dffd7ff0d400f0afcc3fdcefc0d400f0da10f3a390f77ff0d400f68fe0d080f

Covered:
  - cyclic byte rotations (X and reverse(X))
  - all 256 cyclic bit rotations
  - word/byte reversals (16/32/64/128-bit), half swaps, faro in/out,
    odd/even deinterleave, nibble swap, per-byte and whole bit reverse,
    complement, XOR patterns, cumulative xor/add, byte sorts
  - byte-matrix and bit-matrix transposes
  - 16-byte halves and 8-byte quarters as scalars
  - algebraic combos with r, z, s (mod N): +/- constants, products,
    inverses, squares/cubes, xor with constants
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import Sweep, oracle  # noqa: E402

N, r, s, z = oracle.N, oracle.r, oracle.s, oracle.z
HS = bytes.fromhex("1dffd7ff0d400f0afcc3fdcefc0d400f0da10f3a390f77ff0d400f68fe0d080f")
assert len(HS) == 32
NBYTES = 32
MASK = (1 << 256) - 1


def rotl_bits(v, k):
    k %= 256
    if k == 0:
        return v
    return ((v << k) | (v >> (256 - k))) & MASK


def bitrev_byte(x):
    return int(f"{x:08b}"[::-1], 2)


def bitrev_int(v):
    return int(f"{v:0256b}"[::-1], 2)


def transpose_bytes(bs, rows, cols):
    assert rows * cols == len(bs)
    out = bytearray(len(bs))
    for r in range(rows):
        for c in range(cols):
            out[c * rows + r] = bs[r * cols + c]
    return bytes(out)


def transpose_bits(bs, rows, cols):
    assert rows * cols == len(bs) * 8
    bits = []
    for b in bs:
        for i in range(7, -1, -1):
            bits.append((b >> i) & 1)
    assert len(bits) == rows * cols
    out = [0] * len(bits)
    for r in range(rows):
        for c in range(cols):
            out[c * rows + r] = bits[r * cols + c]
    res = bytearray()
    for i in range(0, len(out), 8):
        v = 0
        for bit in out[i:i + 8]:
            v = (v << 1) | bit
        res.append(v)
    return bytes(res)


def faro_out(bs):
    n = len(bs)
    h = (n + 1) // 2
    out = bytearray()
    for i in range(h):
        out.append(bs[i])
        if i + h < n:
            out.append(bs[i + h])
    return bytes(out)


def faro_in(bs):
    n = len(bs)
    h = n // 2
    out = bytearray()
    for i in range(h):
        out.append(bs[i])
        out.append(bs[i + h])
    return bytes(out)


def transforms():
    T = {}
    T["id"] = HS
    T["rev"] = HS[::-1]
    for k in range(1, 32):
        T[f"rotbyte_{k}"] = HS[k:] + HS[:k]
        R = HS[::-1]
        T[f"rotbyte_rev_{k}"] = R[k:] + R[:k]
    # 256 bit rotations
    v0 = int.from_bytes(HS, "big")
    for k in range(1, 256):
        T[f"rotbit_{k}"] = rotl_bits(v0, k).to_bytes(32, "big")
    # word reversals
    for w in (2, 4, 8, 16):
        T[f"wordrev_{w}"] = b"".join(HS[i:i + w][::-1] for i in range(0, 32, w))
        T[f"wordswap_{w}"] = b"".join(reversed([HS[i:i + w] for i in range(0, 32, w)]))
    T["halfswap"] = HS[16:] + HS[:16]
    T["faro_out"] = faro_out(HS)
    T["faro_in"] = faro_in(HS)
    T["deinterleave"] = HS[0::2] + HS[1::2]
    T["interleave"] = faro_in(HS)
    T["nibbleswap"] = bytes(((b & 0x0F) << 4) | (b >> 4) for b in HS)
    T["bitrev_byte"] = bytes(bitrev_byte(b) for b in HS)
    T["bitrev_int"] = bitrev_int(v0).to_bytes(32, "big")
    T["comp"] = bytes(255 - b for b in HS)
    for pat in (0xAA, 0x55, 0x0F, 0xF0, 0x33, 0xCC, 0xFF):
        T[f"xor_{pat:02x}"] = bytes(b ^ pat for b in HS)
    T["xor_idx"] = bytes(b ^ i for i, b in enumerate(HS))
    T["add_idx"] = bytes((b + i) & 0xFF for i, b in enumerate(HS))
    T["sub_idx"] = bytes((b - i) & 0xFF for i, b in enumerate(HS))
    cx = 0
    ca = 0
    ox = bytearray()
    oa = bytearray()
    for b in HS:
        cx ^= b
        ca = (ca + b) & 0xFF
        ox.append(cx)
        oa.append(ca)
    T["cumxor"] = bytes(ox)
    T["cumadd"] = bytes(oa)
    T["sort_asc"] = bytes(sorted(HS))
    T["sort_desc"] = bytes(sorted(HS, reverse=True))
    for rows, cols in ((2, 16), (4, 8), (8, 4), (16, 2)):
        T[f"bytetr_{rows}x{cols}"] = transpose_bytes(HS, rows, cols)
    for rows, cols in ((16, 16), (8, 32), (32, 8), (4, 64), (64, 4), (2, 128), (128, 2)):
        T[f"bittr_{rows}x{cols}"] = transpose_bits(HS, rows, cols)
    return T


def main():
    sw = Sweep("hs_transforms")
    T = transforms()
    sw.notes.append(f"transforms={len(T)}")
    trans_ints = []
    for name, bs in T.items():
        v = int.from_bytes(bs, "big")
        trans_ints.append((name, v))
        sw.check(v, f"T:{name}")
        # 16-byte halves / quarters
        sw.check(int.from_bytes(bs[:16], "big"), f"T16lo:{name}")
        sw.check(int.from_bytes(bs[16:], "big"), f"T16hi:{name}")
        sw.check(int.from_bytes(bs[:8], "big"), f"T8a:{name}")
        sw.check(int.from_bytes(bs[8:16], "big"), f"T8b:{name}")

    consts = {"r": r, "z": z, "s": s}
    for name, v in trans_ints:
        vm = v % N
        cands = {}
        cands["self"] = vm
        cands["neg"] = (-vm) % N
        cands["sq"] = vm * vm % N
        cands["cube"] = vm * vm % N * vm % N
        cands["inv"] = pow(vm, -1, N) if vm else 0
        for cn, c in consts.items():
            cands[f"+{cn}"] = (vm + c) % N
            cands[f"-{cn}"] = (vm - c) % N
            cands[f"{cn}-"] = (c - vm) % N
            cands[f"*{cn}"] = vm * c % N
            cands[f"/{cn}"] = vm * pow(c, -1, N) % N
            cands[f"{cn}/"] = c * pow(vm, -1, N) % N if vm else 0
            cands[f"xor{cn}"] = (v ^ c) & MASK
            cands[f"{cn}+2T"] = (c + 2 * vm) % N
            cands[f"{cn}-2T"] = (c - 2 * vm) % N
        for key, cv in cands.items():
            if cv:
                sw.check(cv, f"A:{name} {key}")
    res = sw.finish({"transforms": len(T)})
    return res


if __name__ == "__main__":
    main()
