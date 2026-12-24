"""Fresh angle 1: unbounded known-scalar multiples vs H + aid structure analysis.

Checks:
  A) H == m*G for m in a set of known scalars (s, r, z and simple combos) --
     seat 015 only did BOUNDED a*H+b*Q/R/G combos; unbounded known-scalar
     equalities like H == s*G / z*G / r*G were never explicitly listed dead.
  B) H as a scalar (BE/LE int of body/x/y, complements) through check_int.
  C) aid structure: missing value in 1..257, aid vs angle/pos relations.
"""
import json
import sys

sys.path.insert(0, r"C:\Users\CCX\AppData\Local\Temp\opencode\phy-ci\tools")
import oracle as O

Hx = 0x1DFFD7FF0D400F0AFCC3FDCEFC0D400F0DA10F3A390F77FF0D400F68FE0D080F
Hbody = Hx.to_bytes(32, "big")
Hy = pow((Hx * Hx % O.P * Hx % O.P + 7) % O.P, (O.P + 1) // 4, O.P)
if (Hy * Hy - (Hx * Hx % O.P * Hx % O.P + 7)) % O.P != 0:
    print("H NOT on curve?!")
if Hy % 2 == 1:  # prefix says 03 -> odd y
    pass
else:
    Hy = O.P - Hy
print("H y recovered, prefix check (03 => y odd):", Hy % 2 == 1)
Hpt = (Hx, Hy)
Hb = O.comp(Hpt)
print("H compressed:", Hb.hex())

r, s, z, n, P = O.r, O.s, O.z, O.N, O.P

# ---- A) unbounded known-scalar multiples equal H? -------------------------
known = {
    "s": s, "r": r, "z": z,
    "s+r": (s + r) % n, "s-r": (s - r) % n, "r-s": (r - s) % n,
    "z+r": (z + r) % n, "z-r": (z - r) % n, "z+s": (z + s) % n, "z-s": (z - s) % n,
    "z*r": z * r % n, "z*s": z * s % n, "r*s": r * s % n,
    "z+r+s": (z + r + s) % n, "-s": (-s) % n, "-r": (-r) % n, "-z": (-z) % n,
    "s*2": 2 * s % n, "r*2": 2 * r % n, "z*2": 2 * z % n,
    "Qx": O.Qx, "R.x": O.R[0],
    "z//s": z * pow(s, -1, n) % n, "r//s": r * pow(s, -1, n) % n,
    "s//r": s * pow(r, -1, n) % n, "z//r": z * pow(r, -1, n) % n,
}
for name, m in known.items():
    pt = O.mul(m, O.G)
    if pt == Hpt:
        print("H == %s * G  *** HIT ***" % name)
print("A) unbounded known-scalar H==mG checks done:", len(known))

# also H vs small multiples of G (1..2^16) and vs Q/R combos with known scalars
hit = False
Hcomp = b"\x03" + Hx.to_bytes(32, "big")
assert O._HAVE_CC, "coincurve needed for speed"
for m in range(1, 1 << 16):
    if O._g_point(m) == Hcomp:
        print("H == %d * G" % m)
        hit = True
print("A2) small-multiple scan (2^16) done, hit:", hit)

# ---- B) H as scalar through the oracle ------------------------------------
cands = {}
cands["H_body_BE"] = int.from_bytes(Hbody, "big")
cands["H_body_LE"] = int.from_bytes(Hbody, "little")
cands["H_x"] = Hx
cands["H_y"] = Hy
cands["n-Hx"] = (n - Hx) % n
cands["n-Hy"] = (n - Hy) % n
cands["P-Hx"] = (P - Hx) % P
cands["H_x_swapped_pairs"] = int.from_bytes(bytes(b for b in Hbody), "big")  # placeholder
# nibble/byte reversed
cands["H_rev"] = int.from_bytes(Hbody[::-1], "big")
cands["H_rev_LE"] = int.from_bytes(Hbody[::-1], "little")
# H with 03 prefix stripped variants already are body; also full 33-byte
full = bytes.fromhex("031dffd7ff0d400f0afcc3fdcefc0d400f0da10f3a390f77ff0d400f68fe0d080f")
cands["H_full33"] = int.from_bytes(full, "big")
cands["H_full33_LE"] = int.from_bytes(full, "little")
for name, c in cands.items():
    hits = O.check_int(c)
    if hits:
        print("B) check_int HIT", name, hits)
    else:
        print("B) no:", name)
print("B done")

# ---- C) aid structure -------------------------------------------------------
cells = json.load(open(r"C:\Users\CCX\AppData\Local\Temp\opencode\phy-ci\data\cells256.json"))
aids = sorted(c["aid"] for c in cells)
full_set = set(range(1, 258))
missing = sorted(full_set - set(aids))
print("C) missing aid(s) in 1..257:", missing)
dup = [a for a in set(aids) if aids.count(a) > 1]
print("C) dup aids:", dup)

# aid vs angle: is aid a rank of angle? or angle = f(aid)?
by_pos = {c["pos"]: c for c in cells}
# sort by aid, look at angle sequence
bya = sorted(cells, key=lambda c: c["aid"])
print("C) aid=1..8 rows (aid,pos,angle,radius):")
for c in bya[:8]:
    print("   ", c["aid"], c["pos"], c["angle_deg"], c["radius"])
# test angle ~ golden angle * (aid-1)?
GA = 137.50776405003785
res = []
for c in cells:
    pred = ((c["aid"] - 1) * GA) % 360
    d = abs((pred - c["angle_deg"] + 180) % 360 - 180)
    res.append(d)
import statistics
print("C) |golden*(aid-1) - angle| median:", statistics.median(res), "max:", max(res))
# test pos vs golden angle
res2 = []
for c in cells:
    pred = ((c["pos"] - 1) * GA) % 360
    d = abs((pred - c["angle_deg"] + 180) % 360 - 180)
    res2.append(d)
print("C) |golden*(pos-1) - angle| median:", statistics.median(res2), "max:", max(res2))
# radius vs sqrt(pos)
res3 = []
for c in cells:
    pred = 111.0 * (c["pos"] ** 0.5)
    res3.append(abs(pred - c["radius"]) / c["radius"])
print("C) radius vs 111*sqrt(pos) rel-err median:", statistics.median(res3))
