"""Head-on probe of H and 'plain-sight' scalars against k/d/c roles.

Author hints: tiny s is data; 9 s-bytes select 9 emojis -> point H
(031dffd7...0d080f); 'This is a hint' after c=d/k, cR==Q; solve in ~4ms;
'no hashing'; 'in plain sight'. k verifiable z-free via x(kG)==r.
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "tools"))
from oracle import (N, P, G, Q, R, r, s, z, Qx, Qy, mul, inv, comp,
                    check_int, recover_d, verify_d)

Hx = 0x1DFFD7FF0D400F0AFCC3FDCEFC0D400F0DA10F3A390F77FF0D400F68FE0D080F
# verify H on curve and prefix
Hy = pow((pow(Hx,3,P)+7) % P, (P+1)//4, P)
print("H on curve:", (Hy*Hy - pow(Hx,3,P) - 7) % P == 0)
print("H prefix parity (03 => y odd):", Hy & 1)
H = (Hx, Hy)
print("H == Q:", H == Q, " H == R:", H == R)

# the 9 s-bytes
sbytes = bytes.fromhex("5b890b292ba1abd9b1")
print("s bytes:", sbytes.hex(), "all odd:", all(b & 1 for b in sbytes))

def role_report(m, label):
    m %= N
    if m == 0:
        return
    hits = check_int(m)
    if hits:
        print("  *** HIT", label, hex(m), hits)
        for h in hits:
            d = recover_d(m, h)
            v = verify_d(d)
            print("      role", h, "d=", hex(d) if d else None, "VERIFIED" if v.get("ok") else "fail")
    return hits

print("\n=== battery 1: H-derived scalars ===")
cands = {
    "Hx": Hx,
    "Hy": Hy,
    "Hx_rev_bytes": int.from_bytes(Hx.to_bytes(32,"big")[::-1], "big"),
    "full03": int.from_bytes(b"\x03"+Hx.to_bytes(32,"big"), "big"),
    "Hx-1": Hx-1, "Hx+1": Hx+1,
}
for lab, m in cands.items():
    role_report(m, lab)

print("\n=== battery 2: plain-sight scalars (s, r, z, combos) ===")
base = {
    "s": s, "r": r, "z": z,
    "s_as_9byte_int": int.from_bytes(sbytes, "big"),
    "s_rev": int.from_bytes(sbytes[::-1], "big"),
    "r_low9": r & ((1<<72)-1),
    "s+r": (s+r)%N, "s-r": (s-r)%N, "s*r": (s*r)%N,
    "z_low": z & ((1<<72)-1),
    "N-s": N-s, "N-r": N-r,
}
for lab, m in base.items():
    role_report(m, lab)

print("\n=== battery 3: H linear combos small a,b ===")
def padd(p,q):
    if p is None: return q
    if q is None: return p
    x1,y1=p; x2,y2=q
    if x1==x2 and (y1+y2)%P==0: return None
    if p==q: lam=(3*x1*x1)*inv(2*y1,P)%P
    else: lam=(y2-y1)*inv((x2-x1)%P,P)%P
    x3=(lam*lam-x1-x2)%P; y3=(lam*(x1-x3)-y1)%P
    return (x3,y3)
Rxv = R[0]
found = False
for a in range(-6,7):
    for b in range(-6,7):
        if a==0 and b==0: continue
        pt = padd(mul(a,H), mul(b,Q))
        if pt is not None and pt[0]==Rxv:
            print("  combo", a, "H +", b, "Q -> x==r"); found = True
        if pt is not None and pt==Q:
            print("  combo", a, "H +", b, "Q -> ==Q"); found = True
if not found:
    print("  no small aH+bQ lands on x==r or ==Q")

print("\n=== battery 4: is k such that x(kG)==r findable near H? ===")
# check x((Hx+t)G) for small t? no. Instead check if R is a multiple of H
# R == m*H ?  m = log_H(R) - hard. skip.
print("done")
