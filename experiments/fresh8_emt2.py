"""Fresh angle 8: EMT deep-dive — nextId, ordering, id<->geometry, key rows, base-glyph diffs."""
import json
import io
import math
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

d = json.load(open(r"C:\Users\CCX\AppData\Local\Temp\opencode\emt_project.json", encoding="utf-8"))
boxes = d["boxes"]
print("nextId:", d.get("nextId"))
print("file order of ids (first 30):", [b["id"] for b in boxes][:30])
print("file order sorted?", [b["id"] for b in boxes] == sorted(b["id"] for b in boxes))

byid = {b["id"]: b for b in boxes}
cells = json.load(open(r"C:\Users\CCX\AppData\Local\Temp\opencode\phy-ci\data\cells256.json"))
bypos = {c["pos"]: c for c in cells}

# box center vs cell centroid; box size distribution
sizes = {}
for b in boxes:
    sizes.setdefault((b["w"], b["h"]), 0)
    sizes[(b["w"], b["h"])] += 1
print("box size counts (top):", sorted(sizes.items(), key=lambda t: -t[1])[:8])

# id vs angle rank / radius rank
cell_of_id = {}
for b in boxes:
    bx = b["x"] + b["w"] / 2
    by = b["y"] + b["h"] / 2
    if b["id"] == 258:
        continue
    best, bd = None, 1e9
    for c in cells:
        dd = math.hypot(c["cx"] - bx, c["cy"] - by)
        if dd < bd:
            best, bd = c, dd
    if bd < 30:
        cell_of_id[b["id"]] = best

rows = []
for bid, c in sorted(cell_of_id.items()):
    rows.append((bid, c["pos"], c["angle_deg"], c["radius"]))
# rank correlations
import statistics
angs = [r[2] for r in rows]
rads = [r[3] for r in rows]
aids = [r[0] for r in rows]
def spearman(x, y):
    def rank(v):
        s = sorted(range(len(v)), key=lambda i: v[i])
        rk = [0] * len(v)
        for r, i in enumerate(s):
            rk[i] = r
        return rk
    rx, ry = rank(x), rank(y)
    mx, my = statistics.mean(rx), statistics.mean(ry)
    num = sum((a - mx) * (b - my) for a, b in zip(rx, ry))
    den = math.sqrt(sum((a - mx) ** 2 for a in rx) * sum((b - my) ** 2 for b in ry))
    return num / den
print("spearman(aid, angle):", round(spearman(aids, angs), 4))
print("spearman(aid, radius):", round(spearman(aids, rads), 4))
# angle-sorted aid sequence: show first 40
byang = sorted(rows, key=lambda r: r[2])
print("angle-sorted (angle, aid, pos):", [(round(r[2], 1), r[0], r[1]) for r in byang[:40]])

# --- key rows: 232, 62, sel9 ---
sel = [11, 41, 43, 91, 137, 161, 171, 177, 217]
print("\n=== key rows: EMT vs cells256 ===")
for p in sel + [232, 62, 9, 52, 244, 171]:
    c = bypos[p]
    # find its box id
    bid = None
    for b in boxes:
        bx = b["x"] + b["w"] / 2
        by = b["y"] + b["h"] / 2
        if math.hypot(c["cx"] - bx, c["cy"] - by) < 30:
            bid = b["id"]
            bb = b
            break
    if bid is None:
        print("pos=%3d: NO BOX" % p)
        continue
    print("pos=%3d box=%3d | EMT: %-42s %-28s | cells: %-46s %s" %
          (p, bid, bb["unified"], bb["name"][:28], c["unicode"], c["name"][:44]))

# --- base-glyph diffs (ignore tone/FE0F differences) ---
def base(cps):
    parts = cps.split("-")
    out = []
    for p in parts:
        if p in ("1F3FB", "1F3FC", "1F3FD", "1F3FE", "1F3FF", "FE0F"):
            continue
        out.append(p)
    return "-".join(out)

print("\n=== base-glyph diffs (tone/FE0F ignored) ===")
n = 0
for b in boxes:
    if b["id"] == 258:
        continue
    bx = b["x"] + b["w"] / 2
    by = b["y"] + b["h"] / 2
    best, bd = None, 1e9
    for c in cells:
        dd = math.hypot(c["cx"] - bx, c["cy"] - by)
        if dd < bd:
            best, bd = c, dd
    if bd >= 30:
        continue
    if base(b["unified"]) != base(c["unicode"]):
        n += 1
        print("pos=%3d box=%3d EMT=%-30s cells=%-46s (%s / %s)" %
              (best["pos"], b["id"], b["unified"], c["unicode"], b["name"][:24], best["name"][:30]))
print("total base-glyph diffs:", n)
