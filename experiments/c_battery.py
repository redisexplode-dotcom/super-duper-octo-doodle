"""Structured-c battery: test candidate scalars against d/k/c roles.

Author-endorse kTimesG 'This is a hint.' (post #88) replies to detechs's
c-relation: c*R == Q, c = d*k^-1, k = e*(s - r*c)^-1. If c is small or
structurally derived, one point-multiplication finds it ("4 milliseconds").
"""
import sys, os, time
sys.path.insert(0, r"C:\Users\CCX\AppData\Local\Temp\opencode\phy-ci\tools")
from oracle import N, P, G, Q, R, r, s, z, check_int, recover_d, verify_d, mul

pyl = [2, 3, 4, 7, 8, 9, 11, 16, 17, 22, 33, 34, 64, 66, 72, 75, 124, 127, 128,
       256, 257, 260, 512, 1024, 2048, 4095, 666, 777, 1337, 2026, 2027, 4081,
       4084, 9861, 65537, 39, 74, 77, 3,
       0x27, 0x4d, 0x4a, 0x03,
       0x27d74c, 0x1dffd7, 0x0d080f, 0x5b890b292ba1abd9b1,
       0x274775bc7c8b5905e441664185f426656bbc8e05c0e780e02f1f9b3c940d06b2f8]
pyl += [(1 << n) for n in (8, 16, 24, 32, 40, 48, 56, 64, 72, 80, 96, 128, 160, 192, 224)]

cands = {f"lit_{v}": v for v in set(pyl) if 0 < v < N}
cands.update({
    "low72_r": r & ((1 << 72) - 1),
    "high32_r": (r >> 224) & 0xFFFFFFFF,
    "high32_z": (z >> 224) & 0xFFFFFFFF,
    "s_xor_z9": s ^ (z & ((1 << 72) - 1)),
    "s_plus1": s + 1,
    "s_minus1": s - 1,
    "r_minus_s": (r - s) % N,
})

print(f"battery size {len(cands)}")
t = time.time()
hits = []
for lbl, m in cands.items():
    v = check_int(m)
    if v:
        hits.append((lbl, m, v))
        print("*** HIT", lbl, hex(m), v)
        for h in v:
            d = recover_d(m, h)
            vr = verify_d(d)
            print("   role", h, hex(d) if d else None,
                  "VERIFIED" if vr.get("ok") else "fail")
print("check_int hits:", len(hits), "in", round(time.time() - t, 2), "s")

# literal c*R == Q sweep over small scalars + structural list
t = time.time()
found = False
for c in range(1, 2001):
    if mul(c, R) == Q:
        print("*** c*R == Q at c =", c)
        found = True
for v in set(pyl):
    if 0 < v < N and mul(v, R) == Q:
        print("*** c*R == Q at structural c =", v)
        found = True
print("c-role sweep done, found =", found, "in", round(time.time() - t, 2), "s")

# k-role sweep handled inside check_int, but double: x(vG) == r?
t = time.time()
kfound = False
for v in set(list(range(1, 501)) + [c for c in pyl if 0 < c < N]):
    try:
        Pnt = mul(v, G)
        if Pnt[0] == r:
            print("*** x(vG)==r at v =", v)
            kfound = True
    except Exception:
        pass
print("k-role sweep done, found =", kfound, "in", round(time.time() - t, 2), "s")
