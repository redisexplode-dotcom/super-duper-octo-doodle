"""Shared data + feature channels for the Phy Challenge CI sweeps.

cells256.json: 256 cells in draw order (pos 1..256), each:
  pos, pair_n (8..135), side (A/B), aid (AFTB angular id), unicode (hex codepoints,
  '-'-joined), name, cx, cy (px in 2048x2048 image), angle_deg, radius (px),
  mean_gray (0..255, grayscale glyph luminance), med_gray.

Everything in this repo is reproducible from public data:
  - transcription: SecretAdmirere/kTimesG-PhyChallenge Final_Emoji_Identified.csv
    joined with the AFTB angular map (aid_map.json) and the public puzzle image.
"""
import hashlib
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "tools"))

import oracle  # noqa: E402

DATA = os.path.join(ROOT, "data")
RESULTS = os.path.join(ROOT, "results")

with open(os.path.join(DATA, "cells256.json"), encoding="utf-8") as _f:
    CELLS = json.load(_f)
assert len(CELLS) == 256
assert [c["pos"] for c in CELLS] == list(range(1, 257))

TONES = {"1F3FB": 1, "1F3FC": 2, "1F3FD": 3, "1F3FE": 4, "1F3FF": 5}
SKIP = {"FE0F", "200D", "2640", "2642", "27A1"}


def _popcount(x):
    return bin(x).count("1")


def build_features():
    """Return dict channel -> list of 256 bits (draw order index 0..255)."""
    f = {
        "side": [],            # 0 = A, 1 = B
        "gray_hi": [],         # mean luminance >= 128
        "gray_med": [],        # mean luminance >= median
        "gray_parity": [],     # round(mean luminance) & 1
        "gray_quart": [],      # mean luminance in upper half of quartile split
        "tone_present": [],    # emoji carries any skin-tone modifier
        "tone_parity": [],     # first tone index (1..5) & 1 (0 if none)
        "tone_dark": [],       # any tone >= 4 (FE0F/FF dark)
        "tone_light": [],      # any tone <= 2 (FB/FC light)
        "tone_avg_hi": [],     # mean tone index >= 3
        "gender_w": [],        # contains 2640
        "gender_m": [],        # contains 2642
        "gendered": [],        # contains 2640 or 2642
        "dir_27a1": [],        # right-facing variant (27A1)
        "cp_len_parity": [],   # number of codepoints odd
        "cp_len_ge4": [],      # >= 4 codepoints
        "base_lsb0": [],       # bit 0 of first base codepoint low byte
        "base_lsb1": [],
        "base_lsb2": [],
        "base_lsb3": [],
        "base_hw_parity": [],  # popcount(first base codepoint) & 1
        "aid_parity": [],      # AFTB angular id & 1
        "pos_parity": [],      # 1-based draw position & 1
        "pair_parity": [],     # pair_n & 1
        "radius_outer": [],    # pair_n >= 72 (outer half in draw order)
    }
    grays = sorted(c["mean_gray"] for c in CELLS)
    med = grays[len(grays) // 2]
    q3 = grays[(3 * len(grays)) // 4]
    for i, c in enumerate(CELLS):
        ps = c["unicode"].split("-")
        tones = [TONES[p] for p in ps if p in TONES]
        base = [p for p in ps if p not in TONES and p not in SKIP]
        b0 = int(base[0], 16) if base else 0
        t1 = tones[0] if tones else 0
        avg = (sum(tones) / len(tones)) if tones else 0
        f["side"].append(1 if c["side"] == "B" else 0)
        f["gray_hi"].append(1 if c["mean_gray"] >= 128 else 0)
        f["gray_med"].append(1 if c["mean_gray"] >= med else 0)
        f["gray_parity"].append(int(round(c["mean_gray"])) & 1)
        f["gray_quart"].append(1 if c["mean_gray"] >= q3 else 0)
        f["tone_present"].append(1 if tones else 0)
        f["tone_parity"].append(t1 & 1)
        f["tone_dark"].append(1 if tones and max(tones) >= 4 else 0)
        f["tone_light"].append(1 if tones and min(tones) <= 2 else 0)
        f["tone_avg_hi"].append(1 if avg >= 3 else 0)
        f["gender_w"].append(1 if "2640" in ps else 0)
        f["gender_m"].append(1 if "2642" in ps else 0)
        f["gendered"].append(1 if ("2640" in ps or "2642" in ps) else 0)
        f["dir_27a1"].append(1 if "27A1" in ps else 0)
        f["cp_len_parity"].append(len(ps) & 1)
        f["cp_len_ge4"].append(1 if len(ps) >= 4 else 0)
        f["base_lsb0"].append(b0 & 1)
        f["base_lsb1"].append((b0 >> 1) & 1)
        f["base_lsb2"].append((b0 >> 2) & 1)
        f["base_lsb3"].append((b0 >> 3) & 1)
        f["base_hw_parity"].append(_popcount(b0) & 1)
        f["aid_parity"].append(int(c["aid"]) & 1)
        f["pos_parity"].append(i & 1)
        f["pair_parity"].append(int(c["pair_n"]) & 1)
        f["radius_outer"].append(1 if int(c["pair_n"]) >= 72 else 0)
    return f


# ---------------- packing helpers ----------------

def bits_to_int(bits, msb_first=True):
    """Pack a 0/1 bit sequence into an integer (MSB-first is standard)."""
    v = 0
    if msb_first:
        for b in bits:
            v = (v << 1) | (b & 1)
    else:
        for i, b in enumerate(bits):
            v |= (b & 1) << i
    return v


def int_to_bytes_orders(v, nbytes=32):
    """Return candidate byte-orders for a 256-bit integer."""
    b = v.to_bytes(nbytes, "big")
    out = {
        "be": int.from_bytes(b, "big"),
        "le": int.from_bytes(b, "little"),
        "bitrev": int.from_bytes(bytes(int(f"{x:08b}"[::-1], 2) for x in b), "big"),
    }
    return out


# ---------------- result collection ----------------

class Sweep:
    def __init__(self, name):
        self.name = name
        self.t0 = time.time()
        self.checked = 0
        self.candidates = 0
        self.hits = []
        self.notes = []
        self.seen = set()

    def check(self, c, label):
        """Check integer scalar (mod N) in all roles. Records any hit."""
        c %= oracle.N
        if c == 0 or c in self.seen:
            return []
        self.seen.add(c)
        self.checked += 1
        hits = oracle.check_int(c)
        if hits:
            for role in hits:
                rec = oracle.report_hit(c, role, label)
                self.hits.append(rec)
        return hits

    def check_bytes(self, bs, label):
        self.candidates += 1
        return self.check(int.from_bytes(bs, "big"), label)

    def finish(self, extra=None):
        dt = time.time() - self.t0
        res = {
            "sweep": self.name,
            "elapsed_s": round(dt, 2),
            "unique_scalars_checked": self.checked,
            "streams_generated": self.candidates,
            "hits": self.hits,
            "notes": self.notes,
        }
        if extra:
            res.update(extra)
        os.makedirs(RESULTS, exist_ok=True)
        path = os.path.join(RESULTS, self.name + ".json")
        with open(path, "w", encoding="utf-8") as fh:
            json.dump(res, fh, indent=2)
        print(f"[{self.name}] elapsed={dt:.1f}s checked={self.checked} streams={self.candidates} hits={len(self.hits)}")
        for h in self.hits:
            print("  HIT:", json.dumps(h)[:500])
        # GitHub step summary
        sm = os.environ.get("GITHUB_STEP_SUMMARY")
        if sm:
            with open(sm, "a", encoding="utf-8") as fh:
                fh.write(f"### {self.name}\n\n")
                fh.write(f"- elapsed: {dt:.1f}s\n- unique scalars checked: {self.checked}\n")
                fh.write(f"- **hits: {len(self.hits)}**\n\n")
                for h in self.hits:
                    fh.write(f"- `{h['role']}` {h['scalar']} ({h['label']}) verified={h['verification'].get('ok')}\n")
        return res
