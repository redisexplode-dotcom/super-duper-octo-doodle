"""Nine-emoji ordering sweep.

The 9 non-zero s bytes 5b 89 0b 29 2b a1 ab d9 b1 (all odd) are 1-based draw
positions 91,137,11,41,43,161,171,177,217 selecting 9 emojis whose codepoint
low bytes concatenate (in ascending position order) to the 32-byte HS stream.

This script:
  1. Re-verifies all 9! orders of the 9 low-byte blocks (canonical and
     per-block reversed) as d / k / c scalars.
  2. Tests natural orders (angular around the coin, radius, s-byte order,
     west-wind/equinox start directions) with low-byte and full-codepoint
     byte streams (all 32-byte windows).
"""
import os
import sys
from itertools import permutations
from multiprocessing import Pool

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import CELLS, Sweep, oracle  # noqa: E402

TONES = {"1F3FB", "1F3FC", "1F3FD", "1F3FE", "1F3FF"}
SKIP = {"FE0F", "200D"}
S_BYTES = [0x5B, 0x89, 0x0B, 0x29, 0x2B, 0xA1, 0xAB, 0xD9, 0xB1]
POS9 = sorted(S_BYTES)  # 11, 41, 43, 91, 137, 161, 171, 177, 217 (1-based draw positions)
CELLS9 = [CELLS[p - 1] for p in POS9]


def cps(cell):
    return [int(x, 16) for x in cell["unicode"].split("-")]


def low_block(cell):
    return bytes(cp & 0xFF for cp in cps(cell))


BLOCKS = [low_block(c) for c in CELLS9]
HS = b"".join(BLOCKS)
assert HS.hex() == "1dffd7ff0d400f0afcc3fdcefc0d400f0da10f3a390f77ff0d400f68fe0d080f", HS.hex()

VARIANTS = [
    ("canon", BLOCKS),
    ("blockrev", [b[::-1] for b in BLOCKS]),
    ("blockrevorder", BLOCKS),
]


def _worker(args):
    first, vname = args
    blocks = dict((n, b) for n, b in VARIANTS)[vname]
    rest = [i for i in range(9) if i != first]
    hits = []
    seen = set()
    for perm in permutations(rest):
        order = (first,) + perm
        if vname == "blockrevorder":
            bs = b"".join(blocks[i] for i in order[::-1])
        else:
            bs = b"".join(blocks[i] for i in order)
        c = int.from_bytes(bs, "big") % oracle.N
        if c == 0 or c in seen:
            continue
        seen.add(c)
        h = oracle.check_int(c)
        if h:
            for role in h:
                d = oracle.recover_d(c, role)
                v = oracle.verify_d(d)
                hits.append({"role": role, "scalar": hex(c), "label": f"9! {vname} order={order}",
                             "recovered_d": hex(d) if d else None, "verification": v})
    return hits


def run():
    sw = Sweep("nine_orders")
    sw.notes.append("selected positions (1-based): " + ",".join(map(str, POS9)))
    sw.notes.append("HS: " + HS.hex())

    # ---- 1. all 9! orders, 3 variants -------------------------------------
    tasks = [(first, vname) for vname in ("canon", "blockrev", "blockrevorder") for first in range(9)]
    nproc = min(len(tasks), os.cpu_count() or 2)
    with Pool(nproc) as pool:
        res = pool.map(_worker, tasks)
    total_hits = [h for sub in res for h in sub]
    sw.candidates += 362880 * 3
    sw.checked += 362880 * 3
    for h in total_hits:
        sw.hits.append(h)
        print("HIT", h["role"], h["label"], h["scalar"], h["verification"].get("ok"))
    print(f"[nine_orders] 9! sweep done: perms=362880 variants=3 hits={len(total_hits)} procs={nproc}")

    # ---- 2. natural orders, richer streams --------------------------------
    cx0 = cy0 = 1023.5
    import math

    def ang(c):
        return math.degrees(math.atan2(c["cy"] - cy0, c["cx"] - cx0)) % 360.0

    def order_from(key):
        return sorted(range(9), key=lambda i: key(CELLS9[i]))

    def circular_from(start_deg, cw=True):
        # order by angular distance from start angle; cw = decreasing angle (west wind from west)
        out = []
        for i in range(9):
            a = ang(CELLS9[i])
            if cw:
                d = (start_deg - a) % 360.0
            else:
                d = (a - start_deg) % 360.0
            out.append((d, i))
        return [i for d, i in sorted(out)]

    natural = {
        "pos_asc": list(range(9)),
        "pos_desc": list(range(8, -1, -1)),
        "sbyte_asc": sorted(range(9), key=lambda i: S_BYTES[i]),
        "sbyte_desc": sorted(range(9), key=lambda i: -S_BYTES[i]),
        "angle_asc": order_from(ang),
        "angle_desc": order_from(lambda c: -ang(c)),
        "radius_asc": order_from(lambda c: c["radius"]),
        "radius_desc": order_from(lambda c: -c["radius"]),
        "pair_asc": order_from(lambda c: c["pair_n"]),
        "pair_desc": order_from(lambda c: -c["pair_n"]),
        "west_cw": circular_from(180.0, True),
        "west_ccw": circular_from(180.0, False),
        "east_cw": circular_from(0.0, True),
        "east_ccw": circular_from(0.0, False),
        "north_cw": circular_from(90.0, True),
        "south_cw": circular_from(270.0, True),
    }

    # stream builders for one order -> list of 32-byte windows
    def stream_windows(order, mode):
        cc = [cps(CELLS9[i]) for i in order]
        if mode == "lowbytes":
            return [b"".join(low_block(CELLS9[i]) for i in order)]
        if mode == "cp4be":
            raw = b"".join(cp.to_bytes(4, "big") for seq in cc for cp in seq)
        elif mode == "cp4le":
            raw = b"".join(cp.to_bytes(4, "little") for seq in cc for cp in seq)
        elif mode == "utf8":
            raw = b"".join(chr(cp).encode("utf-8") for seq in cc for cp in seq)
        elif mode == "cp2be":
            raw = b"".join((cp & 0xFFFF).to_bytes(2, "big") for seq in cc for cp in seq)
        elif mode == "hexascii":
            raw = "".join(CELLS9[i]["unicode"].replace("-", "") for i in order).encode()
        else:
            return []
        wins = []
        for off in range(0, max(0, len(raw) - 31)):
            wins.append(raw[off:off + 32])
        if raw:
            wins.append((raw + raw)[:32])
        return wins

    modes = ["lowbytes", "cp4be", "cp4le", "utf8", "cp2be", "hexascii"]
    for oname, order in natural.items():
        for mode in modes:
            for wi, bs in enumerate(stream_windows(order, mode)):
                sw.candidates += 1
                sw.check(int.from_bytes(bs, "big"), f"natural {oname} {mode} w{wi}")
                sw.check(int.from_bytes(bs, "little"), f"natural {oname} {mode} w{wi} le")

    res = sw.finish({"selected_positions": POS9, "natural_orders": list(natural.keys())})
    return res


if __name__ == "__main__":
    run()
