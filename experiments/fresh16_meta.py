"""Fresh angle 16: meta-clue sweep with ops outside the fork's declared 25-op set.

"gvonys fhelucrM kbZ" — 17 letters, ALL DISTINCT, words 6-8-3, capitals M/Z word-final.
Author: "to either wake up or confuse even more your LLMs"; KarTonP: phrase provides
two clues right away; author: "The third one helps as well" => three step-clues.

Ops here (structural novelty vs seat 121's declared set):
  - per-word Caesar + dictionary
  - Vigenere/Beaufort with large puzzle-relevant key pool (both directions)
  - QWERTY<->Dvorak/AZERTY/QWERTZ/Colemak layout conversions (both directions)
  - inside-out orders: word reversal, char reversal, whole-string reversal
  - combinations of the above
Every decryption candidate is dictionary-checked (Openwall, len 2-12).
"""
import io
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

META = "gvonys fhelucrM kbZ"
WORDS = META.split()
assert [len(w) for w in WORDS] == [6, 8, 3]

# ---- dictionary ----
DICT = set()
with open(r"C:\Users\CCX\AppData\Local\Temp\opencode\wordlist.txt", encoding="utf-8", errors="ignore") as f:
    for line in f:
        w = line.strip()
        if 2 <= len(w) <= 12 and w.isalpha() and w.isascii():
            DICT.add(w.lower())
print("dictionary size:", len(DICT))

HITS = []


def note(op, word, dec):
    d = dec.lower()
    if d in DICT:
        HITS.append((op, word, dec))
        print("DICT-HIT [%s] %s -> %s" % (op, word, dec))


# ---- caesar ----
def caesar(s, k):
    out = []
    for ch in s:
        if ch.isalpha():
            base = ord("A") if ch.isupper() else ord("a")
            out.append(chr((ord(ch) - base + k) % 26 + base))
        else:
            out.append(ch)
    return "".join(out)


for wi, w in enumerate(WORDS):
    for k in range(1, 26):
        note("caesar-w%d+%d" % (wi, k), w, caesar(w, k))

# ---- vigenere / beaufort with key pool ----
KEYS = [
    "kTimesG", "ktimesg", "KTIMESG", "phy", "Phy", "PHY", "phyllotaxis", "phylotaxis",
    "coin", "bitcoin", "sats", "satoshi", "secret", "admirere", "SecretAdmirere",
    "aftb", "artur", "arturfromtheblock", "notatether", "kartonp", "detechs",
    "curiousnoone", "whanau", "alreadymentioned", "already", "mentioned",
    "puzzle", "challenge", "hint", "hints", "emoji", "spiral", "token", "gold",
    "2026", "0605", "20260605", "800000", "cat", "ascii", "backspace",
    "5b890b292ba1abd9b1", "gvonys", "fhelucr", "kbz", "four", "milliseconds",
    "insideout", "inside", "outside", "box", "think", "smart", "approach",
    "data", "speaks", "itself", "loose", "ends", "hashing", "normalization",
    "tone", "tones", "skintone", "greyscale", "gray", "redrawn", "fix",
    "cracking", "face", "distorted", "seed", "seeded", "order", "shuffle",
    "rotate", "repeat", "reverse", "mirror", "flip", "swap", "transpose",
]
KEYS = [k for k in KEYS if k.isalpha()]


def vig(dec, key, word, beaufort=False):
    ks = [ord(c.lower()) - 97 for c in key]
    out = []
    j = 0
    for ch in word:
        if ch.isalpha():
            base = ord("A") if ch.isupper() else ord("a")
            v = ord(ch) - base
            kv = ks[j % len(ks)]
            j += 1
            if beaufort:
                p = (kv - v) % 26
            else:
                p = (v - kv) % 26
            out.append(chr(p + base))
        else:
            out.append(ch)
    return "".join(out)


def vigenere_enc(key, word):
    ks = [ord(c.lower()) - 97 for c in key]
    out = []
    j = 0
    for ch in word:
        if ch.isalpha():
            base = ord("A") if ch.isupper() else ord("a")
            out.append(chr((ord(ch) - base + ks[j % len(ks)]) % 26 + base))
            j += 1
        else:
            out.append(ch)
    return "".join(out)


for key in KEYS:
    for wi, w in enumerate(WORDS):
        note("vig-w%d-%s" % (wi, key), w, vig(False, key, w))
        note("beauf-w%d-%s" % (wi, key), w, vig(True, key, w))
        note("vigencrev-w%d-%s" % (wi, key), w, vigenere_enc(key, w))
        # reversed word
        rw = w[::-1]
        note("vigrev-w%d-%s" % (wi, key), rw, vig(False, key, rw))

# ---- layout ciphers ----
QW = "qwertyuiopasdfghjklzxcvbnm"
DV = r"',.pyfgcrlaoeuidhtnsqjkl;'".replace("'", "")  # placeholder, build properly below
# Dvorak lowercase rows mapped onto QWERTY physical positions:
# physical key order (qwerty): q w e r t y u i o p / a s d f g h j k l ; / z x c v b n m , . /
DV_MAP = {
    "q": "'", "w": ",", "e": ".", "r": "p", "t": "y", "y": "f", "u": "g", "i": "c", "o": "r", "p": "l",
    "a": "a", "s": "o", "d": "e", "f": "u", "g": "i", "h": "d", "j": "h", "k": "t", "l": "n", ";": "s",
    "z": ";", "x": "q", "c": "j", "v": "k", "b": "x", "n": "b", "m": "m", ",": "w", ".": "v", "/": "z",
}
DV_INV = {v: k for k, v in DV_MAP.items()}
AZ_MAP = {"a": "q", "q": "a", "z": "w", "w": "z", "m": ","}  # minimal azerty deltas for letters present
COLEMAK = {
    "q": "q", "w": "w", "e": "f", "r": "p", "t": "g", "y": "j", "u": "l", "i": ";", "o": "/", "p": "=",
    "a": "a", "s": "r", "d": "s", "f": "t", "g": "d", "h": "h", "j": "n", "k": "e", "l": "i",
    "z": "z", "x": "x", "c": "c", "v": "v", "b": "b", "n": "k", "m": "m",
}
COLEMAK_INV = {v: k for k, v in COLEMAK.items() if len(k) == 1 and k.isalpha()}


def layout(s, mapping):
    return "".join(mapping.get(c.lower(), c) if c.isalpha() else c for c in s)


for wi, w in enumerate(WORDS):
    note("dvorak-w%d" % wi, w, layout(w, DV_MAP))
    note("dvorakinv-w%d" % wi, w, layout(w, DV_INV))
    note("colemak-w%d" % wi, w, layout(w, COLEMAK))
    note("colemakinv-w%d" % wi, w, layout(w, COLEMAK_INV))
    note("azerty-w%d" % wi, w, layout(w, AZ_MAP))

# ---- inside-out orders ----
rev_words = [w[::-1] for w in WORDS]
rev_all = META[::-1]
swap_orders = {
    "wordrev": " ".join(rev_words),
    "wordorder": " ".join(reversed(WORDS)),
    "wordorder+charrev": " ".join(w[::-1] for w in reversed(WORDS)),
    "allrev": rev_all,
}
for tag, s in swap_orders.items():
    ws = s.split()
    for wi, w in enumerate(ws):
        for k in range(1, 26):
            note("%s-caesar-w%d+%d" % (tag, wi, k), w, caesar(w, k))
        for key in ("kTimesG", "phy", "coin", "spiral", "emoji", "alreadymentioned", "artur", "aftb"):
            note("%s-vig-w%d-%s" % (tag, wi, key), w, vig(False, key, w))
            note("%s-beauf-w%d-%s" % (tag, wi, key), w, vig(True, key, w))
        note("%s-dvorak-w%d" % (tag, wi), w, layout(w, DV_MAP))
        note("%s-dvorakinv-w%d" % (tag, wi), w, layout(w, DV_INV))

print("\ntotal dict-hits:", len(HITS))
# also: letter-position arithmetic curiosities
idx = [ord(c.lower()) - 96 for c in META if c.isalpha()]
print("letter indices:", idx)
print("all distinct:", len(set(idx)) == len(idx))
