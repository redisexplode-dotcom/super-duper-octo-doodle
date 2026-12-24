"""Fresh angle 7: the EMT project file (257 boxes) — third transcription + aid provenance."""
import json
import io
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

d = json.load(open(r"C:\Users\CCX\AppData\Local\Temp\opencode\emt_project.json", encoding="utf-8"))
print("top-level keys:", list(d.keys()))
print("natW/natH:", d.get("natW"), d.get("natH"))
boxes = d["boxes"]
print("n boxes:", len(boxes))
print("box[0] keys:", list(boxes[0].keys()))
print("box[0]:", json.dumps(boxes[0], ensure_ascii=False)[:400])

# index by id
byid = {}
for b in boxes:
    byid[b.get("id")] = b
ids = sorted(byid.keys())
print("id range:", ids[0], "..", ids[-1], "count:", len(ids))
missing_ids = sorted(set(range(ids[0], ids[-1] + 1)) - set(ids))
print("ids missing in file:", missing_ids)

# compare with cells256
cells = json.load(open(r"C:\Users\CCX\AppData\Local\Temp\opencode\phy-ci\data\cells256.json"))
bypos = {c["pos"]: c for c in cells}

# try to match boxes to cells by center proximity
import math
matched = 0
cell_of_box = {}
box_of_cell = {}
for b in boxes:
    bx = b.get("cx") or (b.get("x", 0) + b.get("w", 0) / 2)
    by = b.get("cy") or (b.get("y", 0) + b.get("h", 0) / 2)
    best, bd = None, 1e9
    for c in cells:
        dd = math.hypot(c["cx"] - bx, c["cy"] - by)
        if dd < bd:
            best, bd = c, dd
    if bd < 30:
        matched += 1
        cell_of_box[b.get("id")] = best["pos"]
        box_of_cell[best["pos"]] = b.get("id")
print("boxes matched to a cell (center<30px):", matched)

# which box ids have no cell / which cells have no box
unmatched_boxes = [b.get("id") for b in boxes if b.get("id") not in cell_of_box]
print("box ids with no cell:", unmatched_boxes)
for bid in unmatched_boxes:
    b = byid[bid]
    print("   box", bid, json.dumps(b, ensure_ascii=False)[:300])

# aid provenance: is aid == EMT box id?
aid_of_pos = {c["pos"]: c["aid"] for c in cells}
agree = sum(1 for p, b in box_of_cell.items() if aid_of_pos.get(p) == b)
print("cells where aid == EMT box id:", agree, "/", len(box_of_cell))
mism = [(p, box_of_cell[p], aid_of_pos.get(p)) for p in box_of_cell if aid_of_cell.get(p) if False] if False else None
mism = [(p, box_of_cell[p], aid_of_pos.get(p)) for p in sorted(box_of_cell) if aid_of_pos.get(p) != box_of_cell[p]]
print("mismatches (pos, emt_id, aid): first 30:")
for t in mism[:30]:
    print("   ", t)

# emoji comparison: EMT assigned emoji vs cells256 unicode
def norm_cp(s):
    if not s:
        return ""
    # extract codepoints
    return "-".join("%X" % ord(ch) for ch in s)

diffs = []
for p, bid in sorted(box_of_cell.items()):
    b = byid[bid]
    ch = b.get("char") or b.get("emoji") or ""
    cps = norm_cp(ch)
    cu = bypos[p]["unicode"].replace("-", "-")
    # cells256 unicode uses uppercase hex with dashes
    if cps.upper() != cu.upper():
        diffs.append((p, bid, cps, cu, bypos[p]["name"], b.get("name")))
print("\nemoji mismatches EMT vs cells256:", len(diffs))
for t in diffs[:40]:
    print("   pos=%d box=%d emt=%s cells=%s | %s / %s" % t)
