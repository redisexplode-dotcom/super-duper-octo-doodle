"""Tone-value assembly battery — the step the community never ran.

Hypothesis (author-hinted): "97% of the recoloring" + "a much easier and
precise normalization than grayscale-to-tone exists" => the SKIN-TONE data is
load-bearing. lembang recovered tones but "can't figure out what to even do"
with them. We test what to DO: assemble the tone sequence into scalars and
oracle-check d/k/c. Exhaustive over mappings x orders x encodings x truncs.
"""
import sys, os, json, itertools
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "tools"))
from oracle import check_int, recover_d, verify_d, N

TONE_CP = {0x1F3FB: 0, 0x1F3FC: 1, 0x1F3FD: 2, 0x1F3FE: 3, 0x1F3FF: 4}

def load(path):
    return json.load(open(path, encoding="utf-8"))

def tone_index(cps):
    """First skin-tone modifier index in a codepoint list, else None."""
    for c in cps:
        if c in TONE_CP:
            return TONE_CP[c]
    return None

def cell_cps(c):
    return [int(x, 16) for x in c["unicode"].replace("-", " ").split()]

def build_series(cells, notone_val):
    """Return list of (pos, tone_index_or_None) in pos order."""
    out = []
    for c in sorted(cells, key=lambda x: x["pos"]):
        ti = tone_index(cell_cps(c))
        out.append((c["pos"], ti))
    return out

def orders(cells):
    o = {}
    o["pos"] = sorted(cells, key=lambda c: c["pos"])
    o["radius_in"] = sorted(cells, key=lambda c: c["radius"])
    o["radius_out"] = sorted(cells, key=lambda c: -c["radius"])
    o["angle"] = sorted(cells, key=lambda c: (c["angle_deg"], c["pos"]))
    if all("pair_n" in c for c in cells):
        o["pair"] = sorted(cells, key=lambda c: (c["pair_n"], c["side"]))
    return o

def assemble(values, encoding, endian="big"):
    """values: list of ints (tone indices, already filtered/mapped)."""
    if not values:
        return b""
    if encoding == "3bit_msb":
        bits = "".join(format(v & 7, "03b") for v in values)
        if len(bits) % 8:
            bits += "0" * (8 - len(bits) % 8) if endian == "big" else "0" * (8 - len(bits) % 8) + bits
        b = bytes(int(bits[i:i+8], 2) for i in range(0, len(bits), 8))
    elif encoding == "3bit_lsb":
        bits = "".join(format(v & 7, "03b")[::-1] for v in values)
        if len(bits) % 8:
            bits = "0" * (8 - len(bits) % 8) + bits if endian == "little" else bits + "0" * (8 - len(bits) % 8)
        b = bytes(int(bits[i:i+8], 2) for i in range(0, len(bits), 8))
    elif encoding == "base6":
        acc = 0
        for v in values:
            acc = acc * 6 + v
        b = acc.to_bytes((acc.bit_length() + 7) // 8 or 1, "big")
    elif encoding == "base6_rev":
        acc = 0
        for v in reversed(values):
            acc = acc * 6 + v
        b = acc.to_bytes((acc.bit_length() + 7) // 8 or 1, "big")
    elif encoding == "concat_dec":
        s = "".join(str(v) for v in values)
        b = s.encode()
    elif encoding == "concat_hex":
        s = "".join(format(v, "x") for v in values)
        b = bytes.fromhex(s.zfill(len(s) + len(s) % 2))
    elif encoding == "byte8":
        b = bytes((v << 5) & 0xFF for v in values)
    else:
        return b""
    if endian == "little":
        b = b[::-1]
    return b

def test(b, label, hits):
    if len(b) < 4:
        return
    for nbytes in (32, 64, 72, 16, 8):
        if len(b) >= nbytes:
            for sl, bb in (("head", b[:nbytes]), ("tail", b[-nbytes:])):
                for endian in ("big", "little"):
                    m = int.from_bytes(bb, endian)
                    if m == 0:
                        continue
                    h = check_int(m)
                    if h:
                        for role in h:
                            d = recover_d(m, role)
                            v = verify_d(d) if d else {}
                            ok = v.get("ok")
                            print(f"*** HIT [{label}/{nbytes}B/{sl}/{endian}] role={role} d={hex(d) if d else None} VERIFIED={ok}")
                            hits.append((label, role, m, d, ok))
    # also whole-buffer int
    m = int.from_bytes(b, "big")
    if m:
        h = check_int(m)
        if h:
            for role in h:
                d = recover_d(m, role)
                v = verify_d(d) if d else {}
                print(f"*** HIT [{label}/whole] role={role} d={hex(d) if d else None} VERIFIED={v.get('ok')}")
                hits.append((label, role, m, d, v.get("ok")))

def main():
    phys_path = os.path.join(os.path.dirname(__file__), "..", "data", "cells256_physical.json")
    claimed_path = os.path.join(os.path.dirname(__file__), "..", "data", "cells256.json")
    cells = load(phys_path if os.path.exists(phys_path) else claimed_path)
    print("cells:", len(cells), "source:", "physical" if os.path.exists(phys_path) else "claimed")

    # census
    series = build_series(cells, None)
    toned = [ti for _, ti in series if ti is not None]
    from collections import Counter
    print("toned cells:", len(toned), "/", len(series), " tone-index census:", dict(Counter(toned)))

    hits = []
    total = 0
    ords = orders(cells)
    # mappings for no-tone cells
    notone_map = {"skip": "skip", "zero": 0, "five": 5, "six": 6}
    encodings = ["3bit_msb", "3bit_lsb", "base6", "base6_rev", "concat_dec", "concat_hex", "byte8"]

    for oname, ocells in ords.items():
        oseries = build_series(ocells, None)
        values_toned_only = [ti for _, ti in oseries if ti is not None]
        for nm_name, nm_val in notone_map.items():
            if nm_val == "skip":
                values_all = values_toned_only
            else:
                values_all = [(ti if ti is not None else nm_val) for _, ti in oseries]
            for vlabel, values in (("all", values_all), ("toned", values_toned_only)):
                if not values:
                    continue
                for enc in encodings:
                    for endian in ("big", "little"):
                        b = assemble(values, enc, endian)
                        total += 1
                        test(b, f"{oname}/{nm_name}/{vlabel}/{enc}/{endian}", hits)
    print(f"\ntested {total} assemblies, hits: {len(hits)}")
    if not hits:
        print("NO HITS — tone-value assembly family is dead under this coverage.")

if __name__ == "__main__":
    main()
