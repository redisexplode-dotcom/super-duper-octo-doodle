"""Fresh angle 19: verify (a) EMT sel9 vs H, (b) exact coin offset, (c) H y-parity.

H is the ground-truth checkpoint: concatenation of low bytes of the 9 sel9
emojis' codepoints (cells256 reading). If EMT's sel9 reading differs, EMT is
wrong at validated positions => EMT is a weaker transcription, not ground truth.
"""
import io
import json
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
sys.path.insert(0, r"C:\Users\CCX\AppData\Local\Temp\opencode\phy-ci\tools")
import oracle as O

cells = json.load(open(r"C:\Users\CCX\AppData\Local\Temp\opencode\phy-ci\data\cells256.json"))
emt = json.load(open(r"C:\Users\CCX\AppData\Local\Temp\opencode\emt_project.json", encoding="utf-8"))
box_by_id = {b["id"]: b for b in emt["boxes"]}
bypos = {c["pos"]: c for c in cells}
SEL = [11, 41, 43, 91, 137, 161, 171, 177, 217]
H_expected = "1dffd7ff0d400f0afcc3fdcefc0d400f0da10f3a390f77ff0d400f68fe0d080f"


def lowbytes_from_cps(cps):
    return bytes(int(p, 16) & 0xFF for p in cps)


print("=== (a) sel9 low-byte streams: cells256 vs EMT vs H ===")
c256_stream = b""
emt_stream = b""
for p in SEL:
    c = bypos[p]
    cps256 = c["unicode"].split("-")
    b256 = lowbytes_from_cps(cps256)
    c256_stream += b256
    b = box_by_id.get(c["aid"])
    cps_emt = b["unified"].split("-") if b else []
    bemt = lowbytes_from_cps(cps_emt)
    emt_stream += bemt
    flag = "" if b256 == bemt else "   <-- EMT differs"
    print("pos=%3d cells256=%-46s -> %s | EMT(box %s)=%-40s -> %s%s" %
          (p, c["unicode"], b256.hex(), c["aid"], b["unified"] if b else "?", bemt.hex(), flag))
print("cells256 sel9 stream == H:", c256_stream.hex() == H_expected)
print("EMT      sel9 stream == H:", emt_stream.hex() == H_expected)
print("cells256 len=%d  EMT len=%d" % (len(c256_stream), len(emt_stream)))

print("\n=== (b) coin offset ===")
# from fresh4/5: gold centroid (1023.781,1028.587); all-colored centroid (1023.565,1029.502);
# edge profile north 80.1 / south 92.4 from (1023.5,1029) => circle center y ~1035, R~86
import numpy as np
from PIL import Image
im = Image.open(r"C:\Users\CCX\AppData\Local\Temp\opencode\phy_orig_check.png").convert("RGBA")
a = np.array(im).astype(np.int32)
R, G, B, A = a[..., 0], a[..., 1], a[..., 2], a[..., 3]
col = (A > 0) & ((R != G) | (G != B))
ys, xs = np.nonzero(col)
print("all-colored centroid: (%.3f, %.3f)  n=%d" % (xs.mean(), ys.mean(), len(xs)))
print("spiral center (cells256 angle/radius fit): (1024.0, 1024.0)")
print("coin offset from spiral center: dx=%.3f dy=%.3f" % (xs.mean() - 1024.0, ys.mean() - 1024.0))
# gold-only (exclude cream B-symbol) centroid
spread = rgb = a[col]
mint = rgb.min(axis=1)
cream = mint > 170
gold = ~cream
print("gold-only centroid: (%.3f, %.3f)" % (xs[gold].mean(), ys[gold].mean()))
print("cream-only centroid: (%.3f, %.3f)" % (xs[cream].mean(), ys[cream].mean()))

print("\n=== (c) H y-parity / on-curve ===")
Hx = int(H_expected, 16)
Hy = pow((Hx * Hx % O.P * Hx % O.P + 7) % O.P, (O.P + 1) // 4, O.P)
if Hy % 2 == 0:
    Hy = O.P - Hy
print("H x on-curve (x^3+7 is QR):", pow((Hx ** 3 + 7) % O.P, (O.P - 1) // 2, O.P) == 1)
print("H y parity (03 prefix => odd):", Hy % 2 == 1)
print("H compressed == 03||x:", O.comp((Hx, Hy)).hex() == "03" + H_expected)
print("H == R?", (Hx, Hy) == O.R, " H == Q?", (Hx, Hy) == O.Q)
