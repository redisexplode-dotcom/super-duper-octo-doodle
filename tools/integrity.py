"""Data + oracle integrity checks (run first in CI)."""
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import oracle  # noqa: E402


def main():
    puzzle = json.load(open(os.path.join(ROOT, "data", "puzzle.json"), encoding="utf-8"))
    cells = json.load(open(os.path.join(ROOT, "data", "cells256.json"), encoding="utf-8"))

    # ---- oracle facts ----
    assert oracle.R[0] == oracle.r, "R.x != r"
    # s*R == z*G + r*Q
    lhs = oracle.mul(oracle.s, oracle.R)
    rhs = oracle.add(oracle.mul(oracle.z), oracle.mul(oracle.r, oracle.Q))
    assert lhs == rhs, "ECDSA relation failed"
    assert oracle.Qb.hex() == puzzle["pubkey_compressed"] == oracle.EXPECTED_PUBKEY
    h160 = oracle.ripemd160(hashlib.sha256(oracle.Qb).digest()).hex()
    assert h160 == puzzle["hash160"] == oracle.EXPECTED_HASH160, h160
    addr = oracle.p2wpkh_address(bytes.fromhex(h160))
    assert addr == puzzle["address"] == oracle.EXPECTED_ADDRESS, addr
    assert oracle.s == int(puzzle["signature_s_significant_hex"], 16)
    assert oracle.r == int(puzzle["signature_r"], 16)
    assert oracle.z == int(puzzle["signature_z"], 16) if "signature_z" in puzzle else True

    # ---- cells ----
    assert len(cells) == 256
    assert [c["pos"] for c in cells] == list(range(1, 257))
    assert len({c["unicode"] for c in cells}) == 256, "unicode must be unique"
    assert len({(c["pair_n"], c["side"]) for c in cells}) == 256
    for k in range(8, 136):
        assert sum(1 for c in cells if c["pair_n"] == k) == 2, k
    assert all(isinstance(c["mean_gray"], (int, float)) for c in cells)
    assert sum(1 for c in cells if c["side"] == "A") == 128
    assert sum(1 for c in cells if c["side"] == "B") == 128

    # ---- selected nine reconstruct HS ----
    s = oracle.s
    sb = [(s >> (8 * i)) & 0xFF for i in range(8, -1, -1)]
    assert all(b % 2 == 1 for b in sb), sb
    pos = sorted(sb)
    assert pos == [11, 41, 43, 91, 137, 161, 171, 177, 217], pos
    hs = b"".join(bytes(int(x, 16) & 0xFF for x in cells[p - 1]["unicode"].split("-")) for p in pos)
    assert hs.hex() == "1dffd7ff0d400f0afcc3fdcefc0d400f0da10f3a390f77ff0d400f68fe0d080f", hs.hex()
    # all 9 selected cells are side A when selected 0-based? (s byte parity -> side A)
    assert all(cells[p - 1]["side"] == "A" for p in pos)

    print("integrity OK")
    print("  address:", addr)
    print("  hash160:", h160)
    print("  HS:", hs.hex())
    sm = os.environ.get("GITHUB_STEP_SUMMARY")
    if sm:
        with open(sm, "a", encoding="utf-8") as fh:
            fh.write("### integrity\n\n- oracle: OK (R.x==r, sR==zG+rQ, pubkey/hash160/address match)\n")
            fh.write("- cells256: 256 unique cells, 128 pairs, 128 A/B\n")
            fh.write(f"- s-selected nine: positions {pos} -> HS {hs.hex()}\n\n")


if __name__ == "__main__":
    main()
