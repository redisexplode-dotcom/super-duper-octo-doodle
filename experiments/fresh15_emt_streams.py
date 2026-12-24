"""Fresh angle 15: EMT-transcription stream battery.

The fork's stream families were all conditional on the cells256 transcription.
AFTB's EMT project (GitHub arturfromtheblock/emoji-mapping-tool) is a THIRD
transcription: 49 base-glyph diffs + 82 tone diffs + the coin boxed as 'b'
(unified 0062). New hypotheses:
  S1 cells256 low-byte streams (baseline/dedup reference)
  S2 EMT low-byte streams (all codepoints / base-only)
  S4 cells256 with EMT substitutions at the 49 base-diff cells (per-cell)
  S5 single-cell corrections (pos 62 -> 1FAC5-1F3FF; pos 232 -> 1FAEB)
  S6 coin-byte variants: 0x62 ('b'), 0xBF (U+20BF low), prepended (inside-out
     reading starts at the centre = the coin) and appended
  S7 UTF-8 byte streams (EMT + cells256)
Windows: 4/8/16/32-byte contiguous (BE+LE), byte strides 2..16, cell strides.
Dedup by scalar; every unique scalar -> check_int.
"""
import io
import json
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
sys.path.insert(0, r"C:\Users\CCX\AppData\Local\Temp\opencode\phy-ci\tools")
import oracle as O

n = O.N
cells = json.load(open(r"C:\Users\CCX\AppData\Local\Temp\opencode\phy-ci\data\cells256.json"))
emt = json.load(open(r"C:\Users\CCX\AppData\Local\Temp\opencode\emt_project.json", encoding="utf-8"))
box_by_id = {b["id"]: b for b in emt["boxes"]}
bypos = {c["pos"]: c for c in cells}

TONE = {"1F3FB", "1F3FC", "1F3FD", "1F3FE", "1F3FF"}


def cps_of(seq_str):
    """cells256 'unicode' field: '1F468-1F3FC-...' ; EMT 'unified': same style."""
    return [p.upper() for p in seq_str.split("-") if p]


def lowbytes(cps):
    return bytes(int(p, 16) & 0xFF for p in cps)


def utf8bytes(cps):
    return "".join(chr(int(p, 16)) for p in cps).encode("utf-8")


def base_only(cps):
    return [p for p in cps if p not in TONE and p != "FE0F"]


# per-cell sequences
cell_cps = {}   # pos -> cells256 codepoints
emt_cps = {}    # pos -> EMT codepoints (via aid)
for c in cells:
    cell_cps[c["pos"]] = cps_of(c["unicode"])
for b in emt["boxes"]:
    if b["id"] == 258:
        continue
    # find cell with aid == b['id']
for c in cells:
    b = box_by_id.get(c["aid"])
    if b is not None:
        emt_cps[c["pos"]] = cps_of(b["unified"])

assert len(emt_cps) == 256, len(emt_cps)

# base-diff cells
base_diffs = []
for p in sorted(cell_cps):
    a = [x for x in cell_cps[p] if x not in TONE and x != "FE0F"]
    b = [x for x in emt_cps[p] if x not in TONE and x != "FE0F"]
    if a != b:
        base_diffs.append(p)
print("base-diff cells:", len(base_diffs))

# ---- stream builders ----
def stream_lowbyte(cps_map, order=None, transform=None):
    order = order or sorted(cps_map)
    out = bytearray()
    for p in order:
        cps = cps_map[p]
        if transform:
            cps = transform(cps)
        out += lowbytes(cps)
    return bytes(out)


def stream_utf8(cps_map, order=None):
    order = order or sorted(cps_map)
    return b"".join(utf8bytes(cps_map[p]) for p in order)


streams = {}
streams["S1_cells256_low"] = stream_lowbyte(cell_cps)
streams["S2_emt_low"] = stream_lowbyte(emt_cps)
streams["S2b_emt_baseonly_low"] = stream_lowbyte(emt_cps, transform=base_only)
streams["S2c_cells256_baseonly_low"] = stream_lowbyte(cell_cps, transform=base_only)
streams["S7_cells256_utf8"] = stream_utf8(cell_cps)
streams["S7b_emt_utf8"] = stream_utf8(emt_cps)
# S4: per-cell EMT substitution
for p in base_diffs:
    m = dict(cell_cps)
    m[p] = emt_cps[p]
    streams["S4_sub%d" % p] = stream_lowbyte(m)
# S5: single-cell corrections
m = dict(cell_cps)
m[62] = ["1FAC5", "1F3FF"]
streams["S5_pos62_emt"] = stream_lowbyte(m)
m = dict(cell_cps)
m[232] = ["1FAEB"]
streams["S5_pos232_crack"] = stream_lowbyte(m)
m = dict(cell_cps)
m[62] = ["1FAC5", "1F3FF"]
m[232] = ["1FAEB"]
streams["S5_both"] = stream_lowbyte(m)
# S6: coin byte variants on the two main streams
for tag, base in (("S1", streams["S1_cells256_low"]), ("S2", streams["S2_emt_low"])):
    for cb in (0x62, 0xBF, 0x03, 0x17):
        streams["S6_%s_pre%02x" % (tag, cb)] = bytes([cb]) + base
        streams["S6_%s_app%02x" % (tag, cb)] = base + bytes([cb])

print("streams:", len(streams))

# ---- window/stride generation ----
seen = set()
tested = 0
hits = []


def test_scalar(v, label):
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


def windows(data, w):
    for i in range(0, len(data) - w + 1):
        chunk = data[i:i + w]
        test_scalar(int.from_bytes(chunk, "big"), "%s w%d@%d BE" % (data_tag, w, i))
        if w in (8, 16, 32):
            test_scalar(int.from_bytes(chunk, "little"), "%s w%d@%d LE" % (data_tag, w, i))


for data_tag, data in streams.items():
    for w in (4, 8, 16, 32):
        windows(data, w)
    # byte strides
    for m in range(2, 17):
        s = data[::m]
        if len(s) >= 32:
            for i in range(0, len(s) - 31):
                test_scalar(int.from_bytes(s[i:i + 32], "big"), "%s str%d@%d" % (data_tag, m, i))

print("tested unique scalars:", tested)
print("HITS:", len(hits))
for label, v, h in hits:
    d = O.recover_d(v, h[0])
    ver = O.verify_d(d)
    print("  HIT", label, hex(v), h, "d=", hex(d) if d else None, "ok=", ver.get("ok"))
