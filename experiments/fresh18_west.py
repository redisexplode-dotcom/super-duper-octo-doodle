"""Fresh angle 18: ZEPHYRUS = west wind consequences.

W4: wind-name / meta strings as direct scalars.
W5: wind-related emojis present in the image?
W2: FULL spiral (256 cells) in angular order starting from WEST (both senses),
    6 stream modes x all 32-byte windows x BE/LE. The fork tested west-start
    only for the 9 selected emojis (nine_orders) and draw-order rotations for
    the full stream (seat 013) -- angular-reorder-from-west full streams are new.
"""
import io
import json
import math
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
sys.path.insert(0, r"C:\Users\CCX\AppData\Local\Temp\opencode\phy-ci\tools")
import oracle as O

n = O.N
cells = json.load(open(r"C:\Users\CCX\AppData\Local\Temp\opencode\phy-ci\data\cells256.json"))
seen = set()
tested = 0
hits = []


def test(v, label):
    global tested
    if v <= 1:
        return
    v %= n
    if v in seen:
        return
    seen.add(v)
    tested += 1
    h = O.check_int(v)
    if h:
        hits.append((label, v, h))
        print("HIT", label, hex(v), h)


# ---------- W4: strings as scalars ----------
STRINGS = [
    "zephyrus", "Zephyrus", "ZEPHYRUS", "zephyr", "Zephyr", "ZEPHYR",
    "west", "West", "WEST", "boreas", "Boreas", "notus", "Notus", "eurus",
    "Eurus", "aeolus", "Aeolus", "anemoi", "Anemoi",
    "gvonys", "fhelucrM", "kbZ", "Mrculehf", "flabit", "Mox", "synovg", "Zbk",
    "gvonys fhelucrM kbZ", "Zbk Mrculehf synovg",
]
for s in STRINGS:
    b = s.encode()
    test(int.from_bytes(b, "big"), "W4 str-BE " + s)
    test(int.from_bytes(b, "little"), "W4 str-LE " + s)

# ---------- W5: wind-related emojis in the image ----------
print("\nW5: wind-related names in transcription:")
for c in cells:
    nm = (c["name"] or "").lower()
    if any(t in nm for t in ("wind", "breeze", "leaf", "blow", "cyclone", "tornado", "cloud", "fan")):
        print("   pos=%3d U+%s %s (aid=%d, ang=%.2f, rad=%.1f)" %
              (c["pos"], c["unicode"], c["name"], c["aid"], c["angle_deg"], c["radius"]))

# ---------- W2: full-spiral angular orders from west ----------
# cells256 angle_deg: clockwise from north. West = 270.
def circular_order(start_deg, cw):
    idx = list(range(256))
    def key(i):
        a = cells[i]["angle_deg"]
        return (start_deg - a) % 360.0 if cw else (a - start_deg) % 360.0
    return sorted(idx, key=key)


TONES = {"1F3FB", "1F3FC", "1F3FD", "1F3FE", "1F3FF"}


def cps(c):
    return [int(x, 16) for x in c["unicode"].split("-")]


def low_block(c):
    return bytes(cp & 0xFF for cp in cps(c))


def stream(order, mode, drop_mods=False):
    cc = [cells[i] for i in order]
    if mode == "lowbytes":
        return b"".join(low_block(c) for c in cc)
    if drop_mods:
        cc2 = [[cp for cp in cps(c) if cp not in TONES and cp != 0xFE0F] for c in cc]
    else:
        cc2 = [cps(c) for c in cc]
    if mode == "cp4be":
        raw = b"".join(cp.to_bytes(4, "big") for seq in cc2 for cp in seq)
    elif mode == "cp4le":
        raw = b"".join(cp.to_bytes(4, "little") for seq in cc2 for cp in seq)
    elif mode == "utf8":
        raw = b"".join(chr(cp).encode("utf-8") for seq in cc2 for cp in seq)
    elif mode == "cp2be":
        raw = b"".join((cp & 0xFFFF).to_bytes(2, "big") for seq in cc2 for cp in seq)
    elif mode == "hexascii":
        raw = "".join(cells[i]["unicode"].replace("-", "") for i in order).encode()
    else:
        return b""
    return raw


orders = {
    "west_cw": circular_order(270.0, True),
    "west_ccw": circular_order(270.0, False),
}
modes = ["lowbytes", "cp4be", "cp4le", "utf8", "cp2be", "hexascii"]
for oname, order in orders.items():
    for mode in modes:
        raw = stream(order, mode)
        for off in range(0, max(0, len(raw) - 31)):
            chunk = raw[off:off + 32]
            test(int.from_bytes(chunk, "big"), "W2 %s %s w%d BE" % (oname, mode, off))
            test(int.from_bytes(chunk, "little"), "W2 %s %s w%d LE" % (oname, mode, off))
        # also 8/16-byte windows for good measure
        for w in (8, 16):
            for off in range(0, max(0, len(raw) - w + 1)):
                test(int.from_bytes(raw[off:off + w], "big"), "W2 %s %s w%d-%d" % (oname, mode, w, off))
    # drop-modifier variant of lowbytes (base codepoints only)
    raw = stream(order, "lowbytes", drop_mods=True)
    for off in range(0, max(0, len(raw) - 31)):
        test(int.from_bytes(raw[off:off + 32], "big"), "W2 %s lowbytes-nomods w%d" % (oname, off))

print("\ntested unique:", tested)
print("HITS:", len(hits))
for label, v, h in hits:
    d = O.recover_d(v, h[0])
    ver = O.verify_d(d)
    print("  HIT", label, hex(v), h, "ok=", ver.get("ok"))
