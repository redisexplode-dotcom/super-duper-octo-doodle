"""Fresh battery: candidate scalars from under-explored sources -> check_int.

Families (none individually on the dead list as scalar families):
 F1 hashes of puzzle artifacts (image sha, sig, PGP, meta-clue, txid, address)
 F2 funding txid scalars
 F3 sel9 geometry fields (angles/radii/k/pair_n/aid) as scalars, several orders
 F4 spiral fit constants (SecretAdmirere) as scalars
 F5 coin precise geometry (center/radius/offset) as scalars
 F6 H >> shift for all shifts, H mod powers of two, H/n variants
 F7 meta-clue letter arithmetic
 F8 aid-missing-23 relatives
 F9 cracking-face (pos 232) field relatives + codepoints 1FAEA/1FAEB
"""
import hashlib
import json
import math
import sys

sys.path.insert(0, r"C:\Users\CCX\AppData\Local\Temp\opencode\phy-ci\tools")
import oracle as O

n, r, s, z = O.N, O.r, O.s, O.z
seen = set()
tested = 0
hits = []


def test(c, label):
    global tested
    if c is None:
        return
    try:
        c = int(c)
    except Exception:
        return
    c %= n
    if c <= 1 or c in seen:
        return
    seen.add(c)
    tested += 1
    h = O.check_int(c)
    if h:
        hits.append((label, c, h))
        print("HIT", label, hex(c), h)


# ---------- F1: artifact hashes ----------
img = open(r"C:\Users\CCX\AppData\Local\Temp\opencode\phy_orig_check.png", "rb").read()
arts = {
    "image": img,
    "sig_b64_fixed": b"J0d1vHyLWQXkQWZBhfQmZWu8jgXA54DgLx+bPJQNBrL4AAAAAAAAAAAAAAAAAAAAAAAAAAAAAABbiQspK6Gr2bE=",
    "sig_b64_asis": b"0d1vHyLWQXkQWZBhfQmZWu8jgXA54DgLx+bPJQNBrL4AAAAAAAAAAAAAAAAAAAAAAAAAAAAAABbiQspK6Gr2bE",
    "sig_raw65": bytes.fromhex("39") + r.to_bytes(32, "big") + s.to_bytes(32, "big"),
    "pgp_block": b"-----BEGIN PGP MESSAGE-----\n\njA0ECQMKVwglgSLxlRn/0jcBn0f9h3kbilK/NDDWZCkuONpev7JZbbw+l6uVZC0NaJFXTLG6sbLXr6t0z3scptSM3vWBCmOU\n=D+ub\n-----END PGP MESSAGE-----\n",
    "pgp_body": b"jA0ECQMKVwglgSLxlRn/0jcBn0f9h3kbilK/NDDWZCkuONpev7JZbbw+l6uVZC0NaJFXTLG6sbLXr6t0z3scptSM3vWBCmOU",
    "meta_clue": b"gvonys fhelucrM kbZ",
    "address": b"bc1qrpn28qa82uyjg37dvsz3w7wpm3kpdea957nm9p",
    "pubkey": bytes.fromhex(O.EXPECTED_PUBKEY),
    "hash160": bytes.fromhex(O.EXPECTED_HASH160),
    "title": b"Phy Challenge",
    "author": b"kTimesG",
}
for name, b in arts.items():
    for algo in ("sha256", "sha1", "md5", "sha512"):
        try:
            d = getattr(hashlib, algo)(b).digest()
        except Exception:
            continue
        test(int.from_bytes(d, "big"), "F1 %s.%s" % (name, algo))
        test(int.from_bytes(d, "little"), "F1 %s.%s.LE" % (name, algo))

# ---------- F2: funding txid ----------
txid = "2ba79d0b377ab2c41f3508e91e84d0b2aff771fd81b97b8e85c24788795964d3"
tb = bytes.fromhex(txid)
test(int.from_bytes(tb, "big"), "F2 txid BE")
test(int.from_bytes(tb, "little"), "F2 txid LE")
test(int.from_bytes(tb[::-1], "big"), "F2 txid rev")
test(int(txid[:16], 16), "F2 txid head")
test(int(txid[16:], 16), "F2 txid tail")

# ---------- F3: sel9 geometry ----------
cells = json.load(open(r"C:\Users\CCX\AppData\Local\Temp\opencode\phy-ci\data\cells256.json"))
by = {c["pos"]: c for c in cells}
sel = [11, 41, 43, 91, 137, 161, 171, 177, 217]
sbytes = [5 * 16 + 11, 8 * 16 + 9, 0 * 16 + 11, 2 * 16 + 9, 2 * 16 + 11,
          10 * 16 + 1, 10 * 16 + 11, 13 * 16 + 9, 11 * 16 + 1]
# s-byte order positions: 91,137,11,41,43,161,171,217,177
sel_sorder = [91, 137, 11, 41, 43, 161, 171, 217, 177]

def geom_variants(order, tag):
    rows = [by[p] for p in order]
    ks = [(p - 1) // 2 for p in order]
    pairs = [by[p]["pair_n"] for p in order]
    aids = [by[p]["aid"] for p in order]
    angs = [by[p]["angle_deg"] for p in order]
    rads = [by[p]["radius"] for p in order]
    # individual fields
    for nm, arr, conv in (("k", ks, int), ("pair", pairs, int), ("aid", aids, int),
                          ("angI", [int(a) for a in angs], int),
                          ("angR", [round(a) for a in angs], int),
                          ("radI", [int(x) for x in rads], int)):
        # concatenation
        v = 0
        for x in arr:
            v = v * (10 ** len(str(abs(x)))) + abs(x)
        test(v, "F3 %s %s concat" % (tag, nm))
        test(v % n, "F3 %s %s concat mod" % (tag, nm))
        # reversed concat
        v2 = 0
        for x in reversed(arr):
            v2 = v2 * (10 ** len(str(abs(x)))) + abs(x)
        test(v2, "F3 %s %s concatRev" % (tag, nm))
        # sum, product, sum*10^j
        test(sum(arr), "F3 %s %s sum" % (tag, nm))
        pr = 1
        for x in arr:
            pr *= max(1, x)
        test(pr, "F3 %s %s prod" % (tag, nm))
    # pairwise field mixes
    for i in range(9):
        for j in range(i + 1, 9):
            test(ks[i] * 256 + ks[j], "F3 %s kpair %d-%d" % (tag, i, j))
            test(aids[i] * 258 + aids[j], "F3 %s aidpair %d-%d" % (tag, i, j))
    # interleavings: k/aid/ang/rad round-robin small ints
    test(int("".join(str(aids[i]) for i in range(9))), "F3 %s aids digits" % tag)
    test(int("".join(str(ks[i]) for i in range(9))), "F3 %s ks digits" % tag)
    test(int("".join("%02d" % aids[i] for i in range(9))), "F3 %s aids 2dig" % tag)

geom_variants(sel, "posorder")
geom_variants(sel_sorder, "sorder")
# angle-sorted
sel_angle = sorted(sel, key=lambda p: by[p]["angle_deg"])
geom_variants(sel_angle, "angsort")
sel_rad = sorted(sel, key=lambda p: by[p]["radius"])
geom_variants(sel_rad, "radsort")

# ---------- F4: spiral constants ----------
consts = {
    "t0": 90.0501, "inc": 49.73946, "B": 50.6057, "C": 75.4179, "em": 66.1,
}
for nm, v in consts.items():
    for mult in (1, 10, 100, 1000, 10000, 100000):
        test(int(round(v * mult)), "F4 %s*%d" % (nm, mult))
test(int(90.0501 * 10000) * 10**8 + int(49.73946 * 100000), "F4 t0.inc")
test(int(49.73946 * 100000), "F4 inc*1e5")
test(int(360 / 49.73946 * 100000), "F4 360/inc")

# ---------- F5: coin geometry ----------
# from fresh4/5: gold centroid (1023.781,1028.587); all-colored centroid (1023.565,1029.502);
# edge profile north 80.1 / south 92.4; cream centroid (1021.828,1036.867)
coin_vals = {
    "coin_cx10": 10238, "coin_cy10": 10286, "coin_offy": 9,
    "coin_offy100": 925, "coin_r85": 85, "coin_r88": 88,
    "gold_cx": 1023781, "gold_cy": 1028587,
    "all_cx": 1023565, "all_cy": 1029502,
    "cream_cx": 1021828, "cream_cy": 1036867,
    "offx100": -50, "offy1000": 9250,
}
for nm, v in coin_vals.items():
    test(abs(v), "F5 %s" % nm)
    test(abs(v) * 1000003, "F5 %s*P3" % nm)

# ---------- F6: H shifts/mods ----------
Hx = 0x1DFFD7FF0D400F0AFCC3FDCEFC0D400F0DA10F3A390F77FF0D400F68FE0D080F
for sh in range(0, 256):
    test(Hx >> sh, "F6 H>>%d" % sh)
for bits in (64, 96, 128, 160, 192, 224, 248, 252, 255):
    test(Hx % (1 << bits), "F6 H mod 2^%d" % bits)
test(Hx // 2, "F6 H//2")
test((Hx * 3) % n, "F6 H*3")
test((Hx + r) % n, "F6 H+r")
test((Hx - r) % n, "F6 H-r")
test((Hx * r) % n, "F6 H*r")
test((Hx + z) % n, "F6 H+z")
test((Hx * z) % n, "F6 H*z")
test((Hx + s) % n, "F6 H+s")
test((Hx * s) % n, "F6 H*s")

# ---------- F7: meta-clue letter arithmetic ----------
meta = "gvonys fhelucrM kbZ"
letters = [c for c in meta if c.isalpha()]
idx = [ord(c.lower()) - 96 for c in letters]  # 1..26
test(sum(idx), "F7 meta sum")
test(int("".join(str(i) for i in idx)), "F7 meta idx concat")
words = ["gvonys", "fhelucrM", "kbZ"]
widx = [[ord(c.lower()) - 96 for c in w] for w in words]
for i, w in enumerate(widx):
    test(sum(w), "F7 w%d sum" % i)
    test(int("".join(str(x) for x in w)), "F7 w%d concat" % i)
    test(int("".join("%02d" % x for x in w)), "F7 w%d 2dig" % i)
test(sum(sum(w) for w in widx) * 26 + 17, "F7 totals")
# capitals M=13 Z=26
test(13 * 26, "F7 M*Z")
test(13 * 26 * 17, "F7 M*Z*17")

# ---------- F8: aid-missing-23 ----------
for v in (23, 257, 23 * 256, 256 - 23, 23 * 23, 2 ** 23, 23 * 1024, 23 * 65536):
    test(v, "F8 %d" % v)

# ---------- F9: cracking face / pos 232 ----------
c232 = by[232]
test(0x1FAEA, "F9 U+1FAEA")
test(0x1FAEB, "F9 U+1FAEB")
test(232, "F9 pos232")
test(c232["aid"], "F9 aid232")
test(c232["pair_n"], "F9 pair232")
test(int(c232["angle_deg"] * 100), "F9 ang232")
test(int(c232["radius"] * 100), "F9 rad232")
test(int(c232["cx"] * 2), "F9 cx232")
test(int(c232["cy"]), "F9 cy232")
test(232 * 256 + c232["aid"], "F9 pos*256+aid")
test(0x1FAEA * 256 + 232, "F9 cp*256+pos")
test(0x1FAEB * 256 + 232, "F9 cpB*256+pos")

print("tested unique:", tested)
print("HITS:", len(hits))
for label, c, h in hits:
    print("  HIT", label, hex(c), h)
    d = O.recover_d(c, h[0])
    v = O.verify_d(d)
    print("   role=%s recovered_d=%s verify_ok=%s" % (h[0], hex(d) if d else None, v.get("ok")))
