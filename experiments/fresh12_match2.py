"""Fresh angle 12: robust glyph source ID.

Uses AFTB EMT boxes (cell.aid == box id) + bbox normalization.
Tests candidate sources on cells where BOTH transcriptions agree.
"""
import io
import os
import sys
import math
import json
import urllib.request

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
import numpy as np
from PIL import Image

CELLS = json.load(open(r"C:\Users\CCX\AppData\Local\Temp\opencode\phy-ci\data\cells256.json"))
bypos = {c["pos"]: c for c in CELLS}
EMT = json.load(open(r"C:\Users\CCX\AppData\Local\Temp\opencode\emt_project.json", encoding="utf-8"))
box_by_id = {b["id"]: b for b in EMT["boxes"]}
im = Image.open(r"C:\Users\CCX\AppData\Local\Temp\opencode\phy_orig_check.png").convert("RGBA")
A = np.array(im).astype(np.float64)

SOURCES = {
    "twemoji": "https://cdn.jsdelivr.net/gh/jdecked/twemoji@latest/assets/72x72/{}",
    "twitter": "https://cdn.jsdelivr.net/gh/jdecked/twemoji@latest/assets/72x72/{}",
}
CACHE = r"C:\Users\CCX\AppData\Local\Temp\opencode\phy-ci\experiments\twemoji72"
os.makedirs(CACHE, exist_ok=True)


def fetch(src, name):
    p = os.path.join(CACHE, src + "_" + name + ".png")
    old = os.path.join(CACHE, name + ".png")
    if os.path.exists(old):
        p = old
    if not os.path.exists(p):
        url = SOURCES[src].format(name)
        try:
            d = urllib.request.urlopen(url, timeout=20).read()
            if d[:4] != b"\x89PNG":
                return None
            open(p, "wb").write(d)
        except Exception as e:
            print("   fetch fail", name, e)
            return None
    try:
        return Image.open(p).convert("RGBA")
    except Exception:
        return None


def sig_from_array(arr, size=56):
    """arr: HxWx4 float. bbox-normalize ink to size x size."""
    alpha = arr[..., 3] / 255.0
    ys, xs = np.nonzero(alpha > 0.4)
    if len(xs) < 20:
        return None
    y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    sub = arr[y0:y1, x0:x1]
    rgba = Image.fromarray(sub.astype(np.uint8), "RGBA").resize((size, size), Image.LANCZOS)
    t = np.array(rgba).astype(np.float64)
    a = t[..., 3] / 255.0
    lum = (t[..., 0] * 0.299 + t[..., 1] * 0.587 + t[..., 2] * 0.114) / 255.0
    return a, lum


def sig_cell(pos, pad=6):
    c = bypos[pos]
    b = box_by_id.get(c["aid"])
    if b is None:
        return None
    x, y, w, h = b["x"] - pad, b["y"] - pad, b["w"] + 2 * pad, b["h"] + 2 * pad
    crop = A[max(0, y):y + h, max(0, x):x + w]
    return sig_from_array(crop)


def ncc(x, y, mask):
    n = mask.sum()
    if n < 50:
        return -2
    xm, ym = (x * mask).sum() / n, (y * mask).sum() / n
    xd, yd = x - xm, y - ym
    num = (xd * yd * mask).sum()
    den = math.sqrt((xd * xd * mask).sum() * (yd * yd * mask).sum()) + 1e-12
    return num / den


def match(pos, name, src="twemoji"):
    cs = sig_cell(pos)
    img = fetch(src, name)
    if cs is None or img is None:
        return None
    ta, tl = sig_from_array(np.array(img).astype(np.float64))
    if ta is None:
        return None
    mask = (cs[0] > 0.5) & (ta > 0.5)
    return round(ncc(np.nan_to_num(cs[1]), np.nan_to_num(tl), mask), 4)


# cells where both transcriptions agree on the exact codepoint sequence
agree = {
    161: "1f63a", 171: "2639-fe0f", 1: "1f443", 256: "1f44f",
    11: "261d-1f3ff", 41: "1f9d7-1f3ff-200d-2640-fe0f",
    177: "1f477-1f3ff-200d-2640-fe0f", 232: "1faea",
    162: "1f600",  # placeholder won't match; skip
}
agree.pop(162)
print("=== Twemoji match on agreed cells (bbox-normalized) ===")
vals = []
for pos, name in agree.items():
    m = match(pos, name)
    print("pos=%3d %-34s NCC=%s" % (pos, bypos[pos]["name"][:34], m))
    if m is not None and m > -1:
        vals.append(m)
if vals:
    print("mean NCC:", round(sum(vals) / len(vals), 4), "n=", len(vals))
