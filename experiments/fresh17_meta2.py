"""Fresh angle 17: meta-clue meaningful-hit sweep (len>=4 only) + wind-name checks."""
import io
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

META = "gvonys fhelucrM kbZ"
WORDS = META.split()

DICT = set()
with open(r"C:\Users\CCX\AppData\Local\Temp\opencode\wordlist.txt", encoding="utf-8", errors="ignore") as f:
    for line in f:
        w = line.strip()
        if 3 <= len(w) <= 12 and w.isalpha() and w.isascii():
            DICT.add(w.lower())
print("dict:", len(DICT))


def caesar(s, k):
    out = []
    for ch in s:
        if ch.isalpha():
            base = ord("A") if ch.isupper() else ord("a")
            out.append(chr((ord(ch) - base + k) % 26 + base))
        else:
            out.append(ch)
    return "".join(out)


def vig(key, word, beaufort=False):
    ks = [ord(c.lower()) - 97 for c in key]
    out = []
    j = 0
    for ch in word:
        if ch.isalpha():
            base = ord("A") if ch.isupper() else ord("a")
            v = ord(ch) - base
            kv = ks[j % len(ks)]
            j += 1
            p = (kv - v) % 26 if beaufort else (v - kv) % 26
            out.append(chr(p + base))
        else:
            out.append(ch)
    return "".join(out)


def atbash(s):
    out = []
    for ch in s:
        if ch.isalpha():
            base = ord("A") if ch.isupper() else ord("a")
            out.append(chr(25 - (ord(ch) - base) + base))
        else:
            out.append(ch)
    return "".join(out)


orders = {
    "as-is": WORDS,
    "char-rev": [w[::-1] for w in WORDS],
    "word-rev": WORDS[::-1],
    "word-rev+char-rev": [w[::-1] for w in WORDS[::-1]],
}
KEYS = ["kTimesG", "phy", "coin", "bitcoin", "spiral", "emoji", "sats", "secret", "admirere",
        "aftb", "artur", "notatether", "kartonp", "detechs", "alreadymentioned", "mentioned",
        "puzzle", "challenge", "hint", "token", "gold", "cat", "ascii", "zephyrus", "boreas",
        "notus", "eurus", "anemoi", "wind", "west", "north", "south", "east", "insideout",
        "mirror", "shuffle", "rotate", "data", "speaks", "itself", "greyscale", "tones",
        "skintone", "normalization", "cracking", "face", "distorted", "four", "milliseconds",
        "smart", "approach", "loose", "ends", "hashing", "phyllotaxis", "golden", "angle",
        "aeolus", "notus", "boreas", "zephyrs", "westwinds", "anemoi"]
seen = set()
for tag, ws in orders.items():
    for wi, w in enumerate(ws):
        for k in range(1, 26):
            d = caesar(w, k)
            if len(d) >= 4 and d.lower() in DICT and d.lower() not in seen:
                seen.add(d.lower())
                print("CAESAR %-16s w%d+%2d  %-9s -> %s" % (tag, wi, k, w, d))
        d = atbash(w)
        if len(d) >= 4 and d.lower() in DICT and d.lower() not in seen:
            seen.add(d.lower())
            print("ATBASH %-14s w%d       %-9s -> %s" % (tag, wi, w, d))
        for key in KEYS:
            for bf in (False, True):
                d = vig(key, w, bf)
                if len(d) >= 4 and d.lower() in DICT and d.lower() not in seen:
                    seen.add(d.lower())
                    print("VIG/BEOF %-9s w%d %-16s %-5s %-9s -> %s" %
                          (tag, wi, key, "beauf" if bf else "vig", w, d))

# explicit wind-name checks
WINDS = ["zephyrus", "boreas", "notus", "eurus", "aeolus", "anemoi", "west", "north", "south", "east"]
print("\nwind-name direct presence in any order/shift:")
for tag, ws in orders.items():
    for wi, w in enumerate(ws):
        for k in range(26):
            d = caesar(w, k).lower()
            if d in WINDS:
                print("  ", tag, "w%d+%d" % (wi, k), w, "->", d)

print("\nmeaningful hits:", len(seen))
