"""Fresh angle 13: which emoji source did the author use?

Batch-test candidate sources on cells where the transcription is certain.
"""
import io
import os
import sys
import json
import math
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
CACHE = r"C:\Users\CCX\AppData\Local\Temp\opencode\phy-ci\experiments\sources"
os.makedirs(CACHE, exist_ok=True)

TEST_CELLS = {11: "261d-1f3ff", 161: "1f63a", 177: "1f477-1f3ff-200d-2640-fe0f", 232: "1faea"}


def get(url, timeout=25):
    req = urllib.request.Request(url, headers={"User-Agent": "phy-research"})
    return urllib.request.urlopen(req, timeout=timeout).read()


def fetch_img(cache_key, url):
    p = os.path.join(CACHE, cache_key.replace("/", "_").replace(":", "_") + ".png")
    if os.path.exists(p):
        try:
            return Image.open(p).convert("RGBA")
        except Exception:
            pass
    try:
        d = get(url)
        if d[:4] != b"\x89PNG":
            return None
        open(p, "wb").write(d)
        return Image.open(p).convert("RGBA")
    except Exception:
        return None


def sig_from_array(arr, size=56):
    alpha = arr[..., 3] / 255.0
    ys, xs = np.nonzero(alpha > 0.4)
    if len(xs) < 20:
        return None
    y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    sub = arr[y0:y1, x0:x1]
    rgba = Image.fromarray(sub.astype(np.uint8), "RGBA").resize((size, size), Image.LANCZOS)
    t = np.array(rgba).astype(np.float64)
    return t[..., 3] / 255.0, (t[..., 0] * 0.299 + t[..., 1] * 0.587 + t[..., 2] * 0.114) / 255.0


def sig_cell(pos, pad=6):
    c = bypos[pos]
    b = box_by_id.get(c["aid"])
    if b is None:
        return None
    x, y, w, h = b["x"] - pad, b["y"] - pad, b["w"] + 2 * pad, b["h"] + 2 * pad
    return sig_from_array(A[max(0, y):y + h, max(0, x):x + w])


def ncc(x, y, mask):
    n = mask.sum()
    if n < 50:
        return -2
    xm, ym = (x * mask).sum() / n, (y * mask).sum() / n
    xd, yd = x - xm, y - ym
    num = (xd * yd * mask).sum()
    den = math.sqrt((xd * xd * mask).sum() * (yd * yd * mask).sum()) + 1e-12
    return num / den


def match_cell(pos, img):
    cs = sig_cell(pos)
    if cs is None or img is None:
        return None
    ts = sig_from_array(np.array(img).astype(np.float64))
    if ts is None:
        return None
    mask = (cs[0] > 0.5) & (ts[0] > 0.5)
    return round(ncc(np.nan_to_num(cs[1]), np.nan_to_num(ts[1]), mask), 4)


# ---- discover sources ----
sources = {}  # name -> (url_template, size_dir_guesses)
PKGS = ["apple", "google", "facebook", "twitter", "samsung", "lg", "whatsapp",
        "microsoft", "mozilla", "joypixels", "openmoji", "emojipedia", "messenger"]
for pkg in PKGS:
    try:
        meta = json.loads(get("https://registry.npmjs.org/emoji-datasource-" + pkg + "/latest"))
        ver = meta["version"]
        sources["npm-" + pkg] = ("https://cdn.jsdelivr.net/npm/emoji-datasource-%s@%s/" % (pkg, ver), ver)
        print("pkg", pkg, "ver", ver)
    except Exception as e:
        print("pkg", pkg, "FAIL", e)

# noto-emoji github
try:
    t = json.loads(get("https://api.github.com/repos/googlefonts/noto-emoji/contents/emoji?ref=main"))
    names = [e["name"] for e in t][:5]
    print("noto emoji/ dir sample:", names, "n=", len(t))
except Exception as e:
    print("noto FAIL", e)

# For npm packages: find an image path via jsDelivr data API (first flat list)
def npm_img_url(pkg, ver, cp):
    # try common size dirs
    for sz in ("64", "160", "136", "128", "96", "72", "32", "48", "256"):
        for plat in (pkg,):
            u = "https://cdn.jsdelivr.net/npm/emoji-datasource-%s@%s/img/%s-%s/%s.png" % (pkg, ver, plat, sz, cp)
            yield u


results = {}
for name, (base, ver) in sources.items():
    pkg = name.split("-", 1)[1]
    scores = []
    for pos, cp in TEST_CELLS.items():
        img = None
        for u in npm_img_url(pkg, ver, cp):
            img = fetch_img("%s_%s_%s" % (pkg, cp, u.split("/img/")[1]), u)
            if img is not None:
                break
        m = match_cell(pos, img)
        scores.append(m)
    ok = [s for s in scores if s is not None and s > -1]
    avg = sum(ok) / len(ok) if ok else None
    results[name] = (scores, avg)
    print("%-18s scores=%s avg=%s" % (name, scores, round(avg, 4) if avg else avg))

# noto
try:
    scores = []
    for pos, cp in TEST_CELLS.items():
        u = "https://raw.githubusercontent.com/googlefonts/noto-emoji/main/emoji/U%s.png" % cp.upper().replace("-", "+U+")
        # noto naming might differ; try simple
        u2 = "https://raw.githubusercontent.com/googlefonts/noto-emoji/main/emoji/%s.png" % cp
        img = fetch_img("noto_" + cp, u) or fetch_img("noto2_" + cp, u2)
        scores.append(match_cell(pos, img))
    ok = [s for s in scores if s is not None and s > -1]
    print("noto-github        scores=%s avg=%s" % (scores, round(sum(ok) / len(ok), 4) if ok else None))
except Exception as e:
    print("noto FAIL", e)
