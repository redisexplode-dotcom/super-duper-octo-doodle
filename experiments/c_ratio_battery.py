"""Algebraic ratio battery for the c-relation (c*R==Q) and d/k roles.

The author endorsed detechs's c-algebra ("This is a hint.", post #88) and said
the smart approach solves in "4 milliseconds" (one point multiply). If c is any
simple algebraic combination of the published constants (r, s, z), it is found
here. Also tests d and k roles for every candidate.
"""
import sys, os, itertools
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "tools"))
from oracle import check_int, recover_d, verify_d, N, r, s, z

cands = {}
base = {"r": r, "s": s, "z": z, "N": N}

# pairwise products and quotients mod n
for a, b in itertools.permutations(base.items(), 2):
    an, av = a; bn, bv = b
    if bv == 0:
        continue
    inv = pow(bv, N - 2, N)
    cands[f"{an}*{bn}"] = (av * bv) % N
    cands[f"{an}/{bn}"] = (av * inv) % N
    cands[f"{an}-{bn}"] = (av - bv) % N
    cands[f"{bn}-{an}"] = (bv - av) % N

# triple products / quotients
for a, b, c in itertools.permutations(base.items(), 3):
    an, av = a; bn, bv = b; cn, cv = c
    if cv == 0:
        continue
    inv = pow(cv, N - 2, N)
    cands[f"{an}*{bn}/{cn}"] = (av * bv % N * inv) % N
    cands[f"{an}*{bn}*{cn}"] = (av * bv % N * cv) % N

# with small constants
for k in (2, 3, 4, 7, 8, 9, 11, 16, 32, 34, 64, 128, 256, 1024, 4084, 65537):
    for n, v in base.items():
        if n == "N":
            continue
        cands[f"{n}*{k}"] = (v * k) % N
        cands[f"{n}+{k}"] = (v + k) % N
        cands[f"{n}-{k}"] = (v - k) % N
        cands[f"{n}/{k}"] = (v * pow(k, N - 2, N)) % N
        cands[f"{k}/{n}"] = (k * pow(v, N - 2, N)) % N

# squares / roots
for n, v in base.items():
    if n == "N":
        continue
    cands[f"{n}^2"] = (v * v) % N
    # modular sqrt via Tonelli not needed; just test v and -v
    cands[f"-{n}"] = (-v) % N

# z/r, s/r already covered; add e-based: z is e. add r*z, s*z covered.
# low/high byte extracts combined
cands["r_lo64/s_lo64"] = ((r & ((1<<64)-1)) * pow(s & ((1<<64)-1), N-2, N)) % N
cands["z_lo72*r_lo72"] = ((z & ((1<<72)-1)) * (r & ((1<<72)-1))) % N

print(f"ratio battery: {len(cands)} candidates")
hits = []
for lbl, m in cands.items():
    m %= N
    if m == 0:
        continue
    h = check_int(m)
    if h:
        for role in h:
            d = recover_d(m, role)
            v = verify_d(d) if d else {}
            ok = v.get("ok")
            print(f"*** HIT [{lbl}] role={role} m={hex(m)} d={hex(d) if d else None} VERIFIED={ok}")
            hits.append((lbl, role, m, d, ok))
print(f"\ntested {len(cands)}, hits: {len(hits)}")
if not hits:
    print("NO HITS — algebraic ratio family over {r,s,z} is dead.")
