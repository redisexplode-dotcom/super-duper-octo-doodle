"""Fresh angle 14: raw signature constants + algebraic combos as direct d/k/c candidates.

The fork used r/hash160/pubx as *selectors* (seat 054) and did small-value BSGS, but
testing the raw constants and their simple combinations directly in the three oracle
roles is a distinct, cheap lane. Also tests the c=d/k structure explicitly.
"""
import sys
sys.path.insert(0, r"C:\Users\CCX\AppData\Local\Temp\opencode\phy-ci\tools")
import oracle as O

n, r, s, z = O.N, O.r, O.s, O.z
Qx, Qy = O.Qx, O.Qy
Rx, Ry = O.R
seen = set()
tested = 0
hits = []


def test(c, label):
    global tested
    if c is None:
        return
    c = int(c) % n
    if c <= 1 or c in seen:
        return
    seen.add(c)
    tested += 1
    h = O.check_int(c)
    if h:
        hits.append((label, c, h))
        print("HIT", label, hex(c), h)


base = {"r": r, "s": s, "z": z, "Qx": Qx, "Qy": Qy, "Rx": Rx, "Ry": Ry, "n": n}
# raw
for k, v in base.items():
    test(v, "raw " + k)
    test((-v) % n, "neg " + k)
# pairwise sums/diffs/products (r,s,z focus)
focus = ["r", "s", "z"]
import itertools
for a, b in itertools.permutations(focus, 2):
    test(base[a] + base[b], "%s+%s" % (a, b))
    test((base[a] - base[b]) % n, "%s-%s" % (a, b))
    test(base[a] * base[b] % n, "%s*%s" % (a, b))
    test(base[a] * pow(base[b], -1, n) % n, "%s/%s" % (a, b))
# triples
test((r + s + z) % n, "r+s+z")
test((r * s * z) % n, "r*s*z")
test((r + s) * z % n, "(r+s)z")
test((r * s + z) % n, "rs+z")
test((r * s - z) % n, "rs-z")
# s is tiny: s*small, s powers
for i in range(2, 65):
    test(pow(s, i, n), "s^%d" % i)
    test(s * i, "s*%d" % i)
# r,s,z bit-related
test(r ^ s, "r^s")
test(r ^ z, "r^z")
test(s ^ z, "s^z")
test(r & s, "r&s")
test(r | s, "r|s")
# halves / shifts
test(r >> 1, "r>>1")
test(s << 1, "s<<1")
# n - x
test((n - r) % n, "n-r")
# Qx, Rx combos
test((Qx + Rx) % n, "Qx+Rx")
test((Qx - Rx) % n, "Qx-Rx")
test((Qx * Rx) % n, "Qx*Rx")

print("tested unique:", tested)
print("HITS:", len(hits))
for label, c, h in hits:
    d = O.recover_d(c, h[0])
    v = O.verify_d(d)
    print("  HIT", label, hex(c), h, "verify_ok=", v.get("ok"))
