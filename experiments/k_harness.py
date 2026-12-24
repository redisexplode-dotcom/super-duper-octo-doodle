"""Flexible k/c/d candidate harness.

Usage:
  python experiments/k_harness.py [cells_json]

Reads a cells JSON (default data/cells256.json; or data/cells256_physical.json
when the crack subagent delivers). For each cell, derives several 1-bit
"channel" values, then assembles 256-bit (and truncated) scalars under many
read orders, testing each against the oracle's d/k/c roles.

Channels (per cell):
  arm        : A=0 / B=1            (side)
  tone_med   : med_gray >= band_med  (light/dark median)
  tone_mean  : mean_gray >= band_mean
  zwj        : codepoint stream contains 200D
  tone_mod   : codepoint stream contains a skin-tone modifier (1F3FB..1F3FF)
  has_mod    : any codepoint > 0x2000 beyond base (modifier/ZWJ/VS)
  parity_pos : pos even/odd

Read orders:
  pos        : 1..256
  radius     : in-out by radius
  radius_out : out-in by radius
  angle      : by angle_deg
  pair       : by pair_n then side

For each (channel, order): assemble MSB-first and LSB-first 256-bit ints,
plus first/last 32/64/72-byte truncations, and test check_int on each.
"""
import sys, os, json, itertools
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "tools"))
from oracle import check_int, recover_d, verify_d, N

def load(path):
    cells = json.load(open(path, encoding="utf-8"))
    return cells

def channels(cells):
    # band medians
    meds = [c["med_gray"] for c in cells if c.get("med_gray") is not None]
    means = [c["mean_gray"] for c in cells if c.get("mean_gray") is not None]
    meds.sort(); means.sort()
    med_med = meds[len(meds)//2]; mean_med = means[len(means)//2]
    out = {}
    for c in cells:
        p = c["pos"]
        cps = c["unicode"].replace("-", " ").split()
        has_zwj = any(int(x,16) == 0x200D for x in cps)
        has_tone = any(0x1F3FB <= int(x,16) <= 0x1F3FF for x in cps)
        has_mod = any(int(x,16) > 0x2000 for x in cps)
        mg = c.get("med_gray"); gg = c.get("mean_gray")
        out[p] = {
            "arm": 1 if c["side"] == "B" else 0,
            "tone_med": 1 if (mg is not None and mg >= med_med) else 0,
            "tone_mean": 1 if (gg is not None and gg >= mean_med) else 0,
            "zwj": 1 if has_zwj else 0,
            "tone_mod": 1 if has_tone else 0,
            "has_mod": 1 if has_mod else 0,
            "parity_pos": p & 1,
        }
    return out

def orders(cells):
    o = {}
    o["pos"] = sorted(cells, key=lambda c: c["pos"])
    o["radius"] = sorted(cells, key=lambda c: c["radius"])
    o["radius_out"] = sorted(cells, key=lambda c: -c["radius"])
    o["angle"] = sorted(cells, key=lambda c: (c["angle_deg"], c["pos"]))
    o["pair"] = sorted(cells, key=lambda c: (c["pair_n"], c["side"]))
    return o

def assemble(bits, order_name, chan):
    seq = [ch[chan] for ch in bits]
    if order_name != "pos":
        seq = [ch[chan] for ch in bits]  # bits already ordered by caller
    return seq

def test_scalar(m, label, hits_out):
    if m == 0:
        return
    h = check_int(m)
    if h:
        for role in h:
            d = recover_d(m, role)
            v = verify_d(d) if d else {}
            ok = v.get("ok")
            print(f"*** HIT [{label}] role={role} scalar={hex(m)} d={hex(d) if d else None} VERIFIED={ok}")
            hits_out.append((label, role, m, d, ok))

def main():
    path = sys.argv[1] if len(sys.argv) > 1 else os.path.join(
        os.path.dirname(__file__), "..", "data", "cells256.json")
    print("cells file:", path)
    cells = load(path)
    chans = channels(cells)
    ords = orders(cells)
    chan_names = list(next(iter(chans.values).values()).keys()) if False else list(next(iter(chans.values())).keys())
    hits = []
    total = 0
    for oname, ocells in ords.items():
        for chan in chan_names:
            bits = [chans[c["pos"]][chan] for c in ocells]
            s = "".join(map(str, bits))
            for endian in ("big", "little"):
                b = bytes(int(s[i:i+8], 2) for i in range(0, len(s) - len(s) % 8, 8))
                # pad to multiple of 8
                if len(s) % 8:
                    s2 = s + "0" * (8 - len(s) % 8) if endian == "big" else "0" * (8 - len(s) % 8) + s
                    b = bytes(int(s2[i:i+8], 2) for i in range(0, len(s2), 8))
                if endian == "little":
                    b = b[::-1]
                for nbytes in (32, 64, 72, 8, 16):
                    if len(b) >= nbytes:
                        for slice_lbl, bb in (("head", b[:nbytes]), ("tail", b[-nbytes:])):
                            m = int.from_bytes(bb, "big")
                            total += 1
                            test_scalar(m, f"{oname}/{chan}/{endian}/{nbytes}B/{slice_lbl}", hits)
    print(f"\ntested {total} scalars, hits: {len(hits)}")
    if not hits:
        print("NO HITS — this (channel, order) family is dead for this cells file.")

if __name__ == "__main__":
    main()
