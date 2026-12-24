"""Fresh angle 20: exhaustive single-row tone/gender substitution variants.

cells256 is the best transcription (sel9-validated by H; author: community
recoloring '97%' => ~8 tone errors somewhere). Seat 047 MITM covered sel9
(all tone/gender patterns) and suspect-row neighbourhoods only. This completes
the lane: EVERY row x EVERY single-tone substitution (replace/add/remove) and
gender-marker flip (2640<->2642), rebuilt low-byte stream, all 32-byte windows,
BE+LE, dedup vs previously seen scalars.
"""
import io
import json
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
sys.path.insert(0, r"C:\Users\CCX\AppData\Local\Temp\opencode\phy-ci\tools")
import oracle as O

n = O.N
cells = json.load(open(r"C:\Users\CCX\AppData\Local\Temp\opencode\phy-ci\data\cells256.json"))
TONES = ["1F3FB", "1F3FC", "1F3FD", "1F3FE", "1F3FF"]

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


def cps(c):
    return [x.upper() for x in c["unicode"].split("-")]


def stream_from(cps_list):
    return bytes(int(p, 16) & 0xFF for seq in cps_list for p in seq)


base_cps = [cps(c) for c in cells]
base_stream = stream_from(base_cps)
print("baseline stream bytes:", len(base_stream))

# baseline windows first
for off in range(0, len(base_stream) - 31):
    chunk = base_stream[off:off + 32]
    test(int.from_bytes(chunk, "big"), "base w%d BE" % off)
    test(int.from_bytes(chunk, "little"), "base w%d LE" % off)
print("baseline done; unique so far:", tested)

# per-row variants
count = 0
for i, c in enumerate(cells):
    seq = base_cps[i]
    has_tone = any(p in TONES for p in seq)
    variants = []
    if has_tone:
        # replace existing tone(s) with each tone: simplest = remove all tones, add one
        stripped = [p for p in seq if p not in TONES]
        for t in TONES:
            # insert tone where first tone was (keep position)
            idx = next(j for j, p in enumerate(seq) if p in TONES)
            v = list(seq)
            v[idx] = t
            variants.append(v)
        variants.append(stripped)  # remove tone
    else:
        # add tone at end of base codepoint run (before ZWJ extras if any) -- simplest: append
        for t in TONES:
            variants.append(seq + [t])
            # also insert after first codepoint
            variants.append([seq[0], t] + seq[1:])
    # gender flips
    for j, p in enumerate(seq):
        if p == "2640":
            v = list(seq)
            v[j] = "2642"
            variants.append(v)
        elif p == "2642":
            v = list(seq)
            v[j] = "2640"
            variants.append(v)
    for v in variants:
        s = stream_from(base_cps[:i] + [v] + base_cps[i + 1:])
        count += 1
        for off in range(0, max(0, len(s) - 31)):
            chunk = s[off:off + 32]
            test(int.from_bytes(chunk, "big"), "row%d var w%d BE" % (c["pos"], off))
            test(int.from_bytes(chunk, "little"), "row%d var w%d LE" % (c["pos"], off))

print("variant streams built:", count)
print("tested unique:", tested)
print("HITS:", len(hits))
for label, v, h in hits:
    d = O.recover_d(v, h[0])
    ver = O.verify_d(d)
    print("  HIT", label, hex(v), h, "ok=", ver.get("ok"))
