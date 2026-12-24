"""Fresh angle 21: ZEPHYRUS-derived scalars (last battery).

A1Z26 letter->number mappings of 'zephyrus'/'zephyr'/'west' as:
  - raw ints, byte streams (BE/LE), mod-n
  - letter->position (1..256 via mod) -> emoji low-byte streams -> windows
  - west-pointing cell (angle closest to 270 clockwise-from-north) field combos
"""
import io
import json
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
sys.path.insert(0, r"C:\Users\CCX\AppData\Local\Temp\opencode\phy-ci\tools")
import oracle as O

n = O.N
cells = json.load(open(r"C:\Users\CCX\AppData\Local\Temp\opencode\phy-ci\data\cells256.json"))
bypos = {c["pos"]: c for c in cells}
seen = set()
tested = 0
hits = []


def test(v, label):
    global tested
    if v is None or v <= 1:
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


def a1z26(s):
    return [ord(ch) - 96 for ch in s.lower() if ch.isalpha()]


for word in ("zephyrus", "zephyr", "west", "boreas", "Mrculehf", "flabit", "Mox"):
    idx = a1z26(word)
    test(int("".join("%02d" % i for i in idx)), "A1Z26 %s digits" % word)
    test(int("".join("%03d" % i for i in idx)), "A1Z26 %s 3dig" % word)
    test(sum(idx), "A1Z26 %s sum" % word)
    b = bytes(i & 0xFF for i in idx)
    test(int.from_bytes(b, "big"), "A1Z26 %s bytes BE" % word)
    test(int.from_bytes(b, "little"), "A1Z26 %s bytes LE" % word)
    # letters as positions mod 256 -> cell -> low bytes
    pos_cells = [bypos.get((i - 1) % 256 + 1) for i in idx]
    if all(pos_cells):
        stream = bytes()
        for c in pos_cells:
            stream += bytes(int(p, 16) & 0xFF for p in c["unicode"].split("-"))
        test(int.from_bytes(stream, "big"), "A1Z26 %s cellstream BE" % word)
        test(int.from_bytes(stream, "little"), "A1Z26 %s cellstream LE" % word)
        test(sum(int(p, 16) & 0xFF for p in
                 [x for c in pos_cells for x in c["unicode"].split("-")]), "A1Z26 %s byte sum" % word)

# west-pointing cell (angle closest to 270 deg clockwise-from-north)
west_cell = min(cells, key=lambda c: abs((c["angle_deg"] - 270 + 180) % 360 - 180))
print("west cell:", west_cell["pos"], west_cell["name"], west_cell["angle_deg"], "aid", west_cell["aid"])
wc = west_cell
for v, lab in ((wc["pos"], "pos"), (wc["aid"], "aid"), (wc["pair_n"], "pair"),
               (int(wc["angle_deg"] * 100), "ang100"), (int(wc["radius"] * 100), "rad100"),
               (int(wc["cx"] * 2), "cx2"), (int(wc["cy"]), "cy")):
    test(v, "west %s" % lab)
    test(v * 256 + wc["pos"], "west %s*256+pos" % lab)

# east/north/south cells too (full compass)
for direction, target in (("east", 90), ("north", 0), ("south", 180)):
    c = min(cells, key=lambda cc: abs((cc["angle_deg"] - target + 180) % 360 - 180))
    print(direction, "cell:", c["pos"], c["name"], c["angle_deg"])
    test(c["pos"], "%s pos" % direction)
    test(c["aid"], "%s aid" % direction)

print("tested unique:", tested)
print("HITS:", len(hits))
