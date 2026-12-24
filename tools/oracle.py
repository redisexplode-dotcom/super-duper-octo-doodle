"""Phy Challenge oracle: signature constants + candidate scalar checks.

Target (from the first Bitcointalk post / puzzle data):
  pubkey  = 02 425afdd1716149faf414b6fdb96d5e7afc8ce42496042f4df559c80a7c6650eb
  hash160 = 1866a383a757092447cd64051779c1dc6c16e7a5
  address = bc1qrpn28qa82uyjg37dvsz3w7wpm3kpdea957nm9p
  signature (header 39, P2WPKH): r, s below; signed-message z below.

A candidate scalar c is a HIT if any of these hold:
  d-role : c*G == Q                 (c is the private key)
  k-role : x(c*G) == r              (c is the ECDSA nonce, up to sign)
  c-role : c*R == Q                 (c == d/k, "This is a hint.")
Any role algebraically yields d:
  d      = c
  d      = (s*c - z) / r            (from s*k = z + r*d)
  d      = c*z / (s - c*r)          (from Q = c*R = c*k*G and s*k = z + r*d)
and d is then fully verified against pubkey, hash160 and bech32 address.
"""
import hashlib
import sys

P = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEFFFFFC2F
N = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEBAAEDCE6AF48A03BBFD25E8CD0364141
Gx = 0x79BE667EF9DCBBAC55A06295CE870B07029BFCDB2DCE28D959F2815B16F81798
Gy = 0x483ADA7726A3C4655DA4FBFC0E1108A8FD17B448A68554199C47D08FFB10D4B8
G = (Gx, Gy)

r = 0x4775BC7C8B5905E441664185F426656BBC8E05C0E780E02F1F9B3C940D06B2F8
s = 0x5B890B292BA1ABD9B1
z = 0xBC4FDA25213E0528C531760D82529FD2AC59570EE028F9909F1C83915E481D3F
Qx = 0x425AFDD1716149FAF414B6FDB96D5E7AFC8CE42496042F4DF559C80A7C6650EB
Qy = pow((Qx * Qx * Qx + 7) % P, (P + 1) // 4, P)
if Qy & 1:
    Qy = P - Qy
Q = (Qx, Qy)

EXPECTED_HASH160 = "1866a383a757092447cd64051779c1dc6c16e7a5"
EXPECTED_ADDRESS = "bc1qrpn28qa82uyjg37dvsz3w7wpm3kpdea957nm9p"
EXPECTED_PUBKEY = "02425afdd1716149faf414b6fdb96d5e7afc8ce42496042f4df559c80a7c6650eb"


def inv(a, m=N):
    return pow(a % m, -1, m)


def add(p, q):
    if p is None:
        return q
    if q is None:
        return p
    x1, y1 = p
    x2, y2 = q
    if x1 == x2 and (y1 + y2) % P == 0:
        return None
    if p == q:
        lam = (3 * x1 * x1) * inv(2 * y1, P) % P
    else:
        lam = (y2 - y1) * inv((x2 - x1) % P, P) % P
    x3 = (lam * lam - x1 - x2) % P
    y3 = (lam * (x1 - x3) - y1) % P
    return (x3, y3)


def mul(k, p=G):
    res = None
    k %= N
    while k:
        if k & 1:
            res = add(res, p)
        p = add(p, p)
        k >>= 1
    return res


def comp(pt):
    return bytes([2 + (pt[1] & 1)]) + pt[0].to_bytes(32, "big")


# R = k*G, with x(R) = r; ECDSA gives R = s^-1 (z*G + r*Q).
R = mul(inv(s), add(mul(z), mul(r, Q)))
assert R is not None and R[0] == r, "R self-check failed"
Qb = comp(Q)
Rb = comp(R)
RB = r.to_bytes(32, "big")

# ---- bech32 (BIP-173) for P2WPKH address verification ----------------------
CHARSET = "qpzry9x8gf2tvdw0s3jn54khce6mua7l"


def _bech32_polymod(values):
    gen = [0x3B6A57B2, 0x26508E6D, 0x1EA119FA, 0x3D4233DD, 0x2A1462B3]
    chk = 1
    for v in values:
        b = chk >> 25
        chk = ((chk & 0x1FFFFFF) << 5) ^ v
        for i in range(5):
            chk ^= gen[i] if ((b >> i) & 1) else 0
    return chk


def _bech32_hrp_expand(hrp):
    return [ord(x) >> 5 for x in hrp] + [0] + [ord(x) & 31 for x in hrp]


def _bech32_create_checksum(hrp, data):
    values = _bech32_hrp_expand(hrp) + data
    polymod = _bech32_polymod(values + [0, 0, 0, 0, 0, 0]) ^ 1
    return [(polymod >> 5 * (5 - i)) & 31 for i in range(6)]


def _convertbits(data, frombits, tobits, pad=True):
    acc = 0
    bits = 0
    ret = []
    maxv = (1 << tobits) - 1
    for value in data:
        acc = (acc << frombits) | value
        bits += frombits
        while bits >= tobits:
            bits -= tobits
            ret.append((acc >> bits) & maxv)
    if pad and bits:
        ret.append((acc << (tobits - bits)) & maxv)
    return ret


def p2wpkh_address(h160: bytes) -> str:
    data = [0] + _convertbits(h160, 8, 5)
    chk = _bech32_create_checksum("bc", data)
    return "bc1" + "".join(CHARSET[d] for d in data + chk)


# ---- pure-python RIPEMD-160 (OpenSSL 3 builds may lack it in hashlib) -----
_R1 = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15,
       7, 4, 13, 1, 10, 6, 15, 3, 12, 0, 9, 5, 2, 14, 11, 8,
       3, 10, 14, 4, 9, 15, 8, 1, 2, 7, 0, 6, 13, 11, 5, 12,
       1, 9, 11, 10, 0, 8, 12, 4, 13, 3, 7, 15, 14, 5, 6, 2,
       4, 0, 5, 9, 7, 12, 2, 10, 14, 1, 3, 8, 11, 6, 15, 13]
_R2 = [5, 14, 7, 0, 9, 2, 11, 4, 13, 6, 15, 8, 1, 10, 3, 12,
       6, 11, 3, 7, 0, 13, 5, 10, 14, 15, 8, 12, 4, 9, 1, 2,
       15, 5, 1, 3, 7, 14, 6, 9, 11, 8, 12, 2, 10, 0, 4, 13,
       8, 6, 4, 1, 3, 11, 15, 0, 5, 12, 2, 13, 9, 7, 10, 14,
       12, 15, 10, 4, 1, 5, 8, 7, 6, 2, 13, 14, 0, 3, 9, 11]
_S1 = [11, 14, 15, 12, 5, 8, 7, 9, 11, 13, 14, 15, 6, 7, 9, 8,
       7, 6, 8, 13, 11, 9, 7, 15, 7, 12, 15, 9, 11, 7, 13, 12,
       11, 13, 6, 7, 14, 9, 13, 15, 14, 8, 13, 6, 5, 12, 7, 5,
       11, 12, 14, 15, 14, 15, 9, 8, 9, 14, 5, 6, 8, 6, 5, 12,
       9, 15, 5, 11, 6, 8, 13, 12, 5, 12, 13, 14, 11, 8, 5, 6]
_S2 = [8, 9, 9, 11, 13, 15, 15, 5, 7, 7, 8, 11, 14, 14, 12, 6,
       9, 13, 15, 7, 12, 8, 9, 11, 7, 7, 12, 7, 6, 15, 13, 11,
       9, 7, 15, 11, 8, 6, 6, 14, 12, 13, 5, 14, 13, 13, 7, 5,
       15, 5, 8, 11, 14, 14, 6, 14, 6, 9, 12, 9, 12, 5, 15, 8,
       8, 5, 12, 9, 12, 5, 14, 6, 8, 13, 6, 5, 15, 13, 11, 11]
_K1 = [0x00000000, 0x5A827999, 0x6ED9EBA1, 0x8F1BBCDC, 0xA953FD4E]
_K2 = [0x50A28BE6, 0x5C4DD124, 0x6D703EF3, 0x7A6D76E9, 0x00000000]


def _rol(x, n):
    return ((x << n) | (x >> (32 - n))) & 0xFFFFFFFF


def _rf(j, x, y, zz):
    if j < 16:
        return x ^ y ^ zz
    if j < 32:
        return (x & y) | (~x & zz)
    if j < 48:
        return (x | ~y) ^ zz
    if j < 64:
        return (x & zz) | (y & ~zz)
    return x ^ (y | ~zz)


def ripemd160(data: bytes) -> bytes:
    h0, h1, h2, h3, h4 = 0x67452301, 0xEFCDAB89, 0x98BADCFE, 0x10325476, 0xC3D2E1F0
    ml = len(data) * 8
    msg = data + b"\x80"
    while len(msg) % 64 != 56:
        msg += b"\x00"
    msg += ml.to_bytes(8, "little")
    for off in range(0, len(msg), 64):
        X = [int.from_bytes(msg[off + 4 * i: off + 4 * i + 4], "little") for i in range(16)]
        a, b, c, d, e = h0, h1, h2, h3, h4
        aa, bb, cc, dd, ee = h0, h1, h2, h3, h4
        for j in range(80):
            jj = j // 16
            T = (_rol((a + _rf(j, b, c, d) + X[_R1[j]] + _K1[jj]) & 0xFFFFFFFF, _S1[j]) + e) & 0xFFFFFFFF
            a, e, d, c, b = e, d, _rol(c, 10), b, T
            T = (_rol((aa + _rf(79 - j, bb, cc, dd) + X[_R2[j]] + _K2[jj]) & 0xFFFFFFFF, _S2[j]) + ee) & 0xFFFFFFFF
            aa, ee, dd, cc, bb = ee, dd, _rol(cc, 10), bb, T
        t = (h1 + c + dd) & 0xFFFFFFFF
        h1 = (h2 + d + ee) & 0xFFFFFFFF
        h2 = (h3 + e + aa) & 0xFFFFFFFF
        h3 = (h4 + a + bb) & 0xFFFFFFFF
        h4 = (h0 + b + cc) & 0xFFFFFFFF
        h0 = t
    return b"".join(w.to_bytes(4, "little") for w in (h0, h1, h2, h3, h4))


# ---- accelerated checker (coincurve) --------------------------------------
try:
    from coincurve import PublicKey

    _G = PublicKey.from_valid_secret((1).to_bytes(32, "big"))
    _R = PublicKey.from_point(R[0], R[1])
    _HAVE_CC = True
except Exception:  # pragma: no cover - fallback to pure python
    _HAVE_CC = False


def _g_point(c: int):
    if _HAVE_CC:
        return _G.multiply(c.to_bytes(32, "big")).format(compressed=True)
    pt = mul(c)
    return comp(pt) if pt else None


def check_int(c: int):
    """Return list of role hits (subset of ['d','k','c']) for scalar c."""
    c %= N
    if c == 0:
        return []
    hits = []
    gp = _g_point(c)
    if gp is None:
        return []
    if gp == Qb:
        hits.append("d")
    if gp[1:] == RB:
        hits.append("k")
    if not hits:
        if _HAVE_CC:
            try:
                if _R.multiply(c.to_bytes(32, "big")).format(compressed=True) == Qb:
                    hits.append("c")
            except Exception:
                pass
        else:
            pt = mul(c, R)
            if pt is not None and comp(pt) == Qb:
                hits.append("c")
    return hits


def recover_d(c: int, role: str):
    c %= N
    if role == "d":
        return c
    if role == "k":
        # s*k = z + r*d  ->  d = (s*k - z) / r
        return ((s * c - z) % N) * inv(r) % N
    if role == "c":
        # Q = c*R = c*k*G, and s*k = z + r*d  ->  d = c*z / (s - c*r)
        den = (s - c * r) % N
        if den == 0:
            return None
        return (c * z % N) * inv(den) % N
    return None


def verify_d(d: int):
    """Full end-to-end verification of a private key scalar."""
    if d is None:
        return {"ok": False, "reason": "none"}
    if not (0 < d < N):
        return {"ok": False, "reason": "out of range"}
    pt = mul(d)
    if pt is None:
        return {"ok": False, "reason": "point at infinity"}
    pub = comp(pt)
    h160 = ripemd160(hashlib.sha256(pub).digest())
    addr = p2wpkh_address(h160)
    return {
        "ok": pub.hex() == EXPECTED_PUBKEY and h160.hex() == EXPECTED_HASH160 and addr == EXPECTED_ADDRESS,
        "pubkey": pub.hex(),
        "pubkey_ok": pub.hex() == EXPECTED_PUBKEY,
        "hash160": h160.hex(),
        "hash160_ok": h160.hex() == EXPECTED_HASH160,
        "address": addr,
        "address_ok": addr == EXPECTED_ADDRESS,
        "wif": _wif(d),
    }


def _wif(d: int) -> str:
    payload = b"\x80" + d.to_bytes(32, "big") + b"\x01"
    return _b58check(payload)


B58 = "123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz"


def _b58encode(b: bytes) -> str:
    n = int.from_bytes(b, "big")
    out = ""
    while n:
        n, rem = divmod(n, 58)
        out = B58[rem] + out
    pad = 0
    for ch in b:
        if ch == 0:
            pad += 1
        else:
            break
    return "1" * pad + out


def _b58check(payload: bytes) -> str:
    chk = hashlib.sha256(hashlib.sha256(payload).digest()).digest()[:4]
    return _b58encode(payload + chk)


def report_hit(c: int, role: str, label: str):
    d = recover_d(c, role)
    v = verify_d(d)
    rec = {
        "role": role,
        "scalar": hex(c),
        "label": label,
        "recovered_d": hex(d) if d is not None else None,
        "verification": v,
    }
    print("HIT", role, label, hex(c), "VERIFIED" if v.get("ok") else "FAILED-VERIFY")
    return rec


if __name__ == "__main__":
    print("R.x == r:", R[0] == r)
    print("Q compressed:", Qb.hex(), Qb.hex() == EXPECTED_PUBKEY)
    print("R:", Rb.hex())
    print("hash160:", ripemd160(hashlib.sha256(Qb).digest()).hex())
    print("address:", p2wpkh_address(bytes.fromhex(EXPECTED_HASH160)))
    print("Q verify (d = ?):", check_int(1))
    # end-to-end self-test of recovery algebra with a synthetic signature
    import secrets

    kk = secrets.randbelow(N - 2) + 1
    dd = secrets.randbelow(N - 2) + 1
    rr = mul(kk)[0]
    ss = (pow(kk, -1, N) * (z + rr * dd)) % N
    if ss and rr:
        # d from k: (s*k - z)/r
        rec_k = ((ss * kk - z) % N) * inv(rr, N) % N
        # c-role recovery when c = d/k
        cc = dd * inv(kk, N) % N
        rec_c = (cc * z % N) * inv((ss - cc * rr) % N, N) % N
        print("recovery algebra self-test:", rec_k == dd and rec_c == dd)
    print("done")
