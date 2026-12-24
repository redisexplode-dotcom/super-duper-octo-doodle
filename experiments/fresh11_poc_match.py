"""Fresh angle 11 POC: identify the author's emoji source by template matching.

Test unambiguous cells (both transcriptions agree) against Twemoji 72x72.
If correlation is high, the source is identified -> full re-ID + tone recovery possible.
"""
import io
import sys
import math
import json
import urllib.request

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
import numpy as np
from PIL import Image

CELLS = json.load(open(r"C:\Users\CCX\AppData\Local\Temp\opencode\phy-ci\data\cells256.json"))
bypos = {c["pos"]: c for c in CELLS}
im = Image.open(r"C:\Users\CCX\AppData\Local\Temp\opencode\phy_orig_check.png").convert("RGBA")
A = np.array(im).astype(np.float64)

CACHE = r"C:\Users\CCX\AppData\Local\Temp\opencode\phy-ci\experiments\twemoji72"
import os
os.makedirs(CACHE, exist_ok=True)


def fetch(name):
    p = os.path.join(CACHE, name + ".png")
    if not os.path.exists(p):
        url = "https://cdn.jsdelivr.net/gh/jdecked/twemoji@latest/assets/72x72/" + name + ".png"
        try:
            d = urllib.request.urlopen(url, timeout=20).read()
            open(p, "wb").write(d)
        except Exception as e:
            return None
    return Image.open(p).convert("RGBA")


def cell_signature(pos, half=36):
    c = bypos[pos]
    x0, y0 = int(round(c["cx"])) - half, int(round(c["cy"])) - half
    crop = A[y0:y0 + 2 * half, x0:x0 + 2 * half]
    alpha = crop[..., 3] / 255.0
    lum = (crop[..., 0] * 0.299 + crop[..., 1] * 0.587 + crop[..., 2] * 0.114) / 255.0
    return alpha, lum


def tmpl_signature(img, size=72):
    a = np.array(img.resize((size, size), Image.LANCZOS)).astype(np.float64)
    alpha = a[..., 3] / 255.0
    lum = (a[..., 0] * 0.299 + a[..., 1] * 0.587 + a[..., 2] * 0.114) / 255.0
    return alpha, lum


def ncc(x, y, mask):
    """normalized correlation over mask"""
    n = mask.sum()
    if n < 50:
        return -2
    xm = (x * mask).sum() / n
    ym = (y * mask).sum() / n
    xd = x - xm
    yd = y - ym
    num = (xd * yd * mask).sum()
    den = math.sqrt((xd * xd * mask).sum() * (yd * yd * mask).sum()) + 1e-12
    return num / den


def match_cell(pos, names, half=36):
    ca, cl = cell_signature(pos, half)
    # cell mask: alpha>0.5; also require template alpha>0.5 overlap
    results = []
    for nm in names:
        img = fetch(nm)
        if img is None:
            results.append((nm, None))
            continue
        ta, tl = tmpl_signature(img)
        # resize template sig to cell sig shape (RGBA: rgb=lum, a=alpha)
        rgba = np.zeros(ta.shape + (4,), dtype=np.float64)
        rgba[..., 0] = tl
        rgba[..., 1] = tl
        rgba[..., 2] = tl
        rgba[..., 3] = ta
        t_img = Image.fromarray((rgba * 255).clip(0, 255).astype(np.uint8), "RGBA").resize(
            (ca.shape[1], ca.shape[0]), Image.LANCZOS)
        tarr = np.array(t_img).astype(np.float64)
        ta2 = tarr[..., 3] / 255.0
        tl2 = tarr[..., 0] / 255.0
        mask = (ca > 0.5) & (ta2 > 0.5)
        s_alpha = ncc(ca, ta2, mask)
        s_lum = ncc(np.nan_to_num(cl), np.nan_to_num(tl2), mask)
        results.append((nm, (round(s_lum, 4), round(s_alpha, 4), int(mask.sum()))))
    return results


# unambiguous test cells (both transcriptions agree on codepoints)
tests = {
    161: ["1f63a"],                                   # grinning cat
    171: ["2639-fe0f", "2639"],                       # frowning face
    1: ["1f443"],                                     # nose
    256: ["1f44f"],                                   # clapping hands
    11: ["261d-1f3ff"],                               # index pointing up: dark
    41: ["1f9d7-1f3ff-200d-2640-fe0f"],               # woman climbing: dark
    177: ["1f477-1f3ff-200d-2640-fe0f"],              # woman construction worker: dark
    232: ["1faea"],                                   # distorted face (disputed identity)
}
for pos, names in tests.items():
    print("pos", pos, bypos[pos]["name"], "->", match_cell(pos, names))
