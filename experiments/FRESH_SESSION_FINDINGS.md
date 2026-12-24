# Fresh-session findings — Phy Challenge attack (subagent report)

**Bottom line: NO verified hit.** ~341,000 genuinely-fresh unique scalars were
generated and oracle-checked (`check_int`, all three roles d/k/c) across 23
experiment scripts (`fresh1_*.py` … `fresh23_*.py` in this directory). Zero hits.
`verify_d` was never reached because no candidate ever hit. Nothing below is
claimed as the key.

Per-script unique-scalar counts (dedup within script):
fresh1 ≈65.6k (H multiples/ints) · fresh6 626 · fresh14 170 · fresh15 81,176 ·
fresh18 101,312 · fresh20 91,892 · fresh21 76. Total ≈ 341.3k.

---

## 1. Precise characterization of H (task deliverable, alternative output)

H = `031dffd7ff0d400f0afcc3fdcefc0d400f0da10f3a390f77ff0d400f68fe0d080f`.

PROVEN this session:
- H body == exact concatenation of the LOW BYTES of every codepoint of the nine
  s-selected emojis (positions 11,41,43,91,137,161,171,177,217; cells256
  reading; ascending position order): 2+5+2+2+8+1+2+5+5 = 32 bytes. (fresh1)
- H is on-curve (x^3+7 is a QR mod P); recovered y is ODD, consistent with the
  `03` prefix; `comp((x,Hy)) == 03||x`. (fresh19)
- H != R and H != Q. (fresh19)
- H != m*G for m in 26 known scalars {s, r, z, s±r, z±r, z±s, z*r, z*s, r*s,
  z+r+s, -s, -r, -z, 2s, 2r, 2z, Qx, R.x, z/s, r/s, s/r, z/r} and for all
  m in [1, 2^16) (coincurve scan). (fresh1)
- H is NOT a d/k/c scalar in any of 12 integer interpretations: body BE/LE,
  x, y, n-x, n-y, P-x, byte-reversed BE/LE, full-33-byte BE/LE. (fresh1)
- H's discrete-log role remains untestable locally: author rejected Kangaroo;
  NotATether's ~80-bit scan found nothing (ANALYSIS dead-list).

CONCLUSION: H is a reading-rule checkpoint only (the author sampled the nine
positions until the concatenation landed on-curve, ~35 expected tries per
seat 030). It carries no recoverable algebraic relation to {G, Q, R, r, s, z}
within any bounded/known-scalar neighborhood, and it is not a scalar itself in
any encoding tested. H validates the cells256 sel9 transcription (see §3).

## 2. Image forensics — exhaustive negative on hidden channels

- Image is 83.8% fully transparent (alpha=0), 10.4% opaque. RGB under
  alpha=0 is EXACTLY (0,0,0) for all 3,515,629 such pixels — no hidden color
  data under transparency. (fresh22)
- Ink (alpha>128): 551,545 px, 328 connected components; EVERY component lies
  within 45 px of a cells256 centroid or is the coin; ZERO ink beyond r=960
  from (1024,1024). => The image contains exactly the 256 spiral glyphs + the
  coin. NO hidden 257th glyph. (fresh9)
- Faint alpha (1..128): 127,130 px. The 11,216 px farther than 6 px from any
  ink are: 9,350 = coin soft-edge halo (r<100), remainder = glyph glow spread
  radially over the spiral (r 300–900) and uniform angularly; alpha-vs-distance
  gradient is monotone (alpha 1–2 mean dist 20.1 px … alpha 13–128 mean 10.1 px)
  => rendering residue, NOT an embedded layer. Component sizes: coin 9,338;
  next 236; median 4. (fresh22/23)
- Solid (alpha=255) colored pixels: 11,668, bbox x[965,1082] y[965,1122] —
  entirely the coin. No solid hidden marks elsewhere. (fresh22)
- Coin: the ONLY colored element (22,250 colored px, all in bbox x[939,1108]
  y[950,1122]). Filled disk, edge radius ~85–88 px (profile N 80.1 / S 92.4).
  Colored centroid (1023.500, 1033.255); gold-only (1023.769, 1032.472);
  cream ₿-symbol (1020.692, 1041.438). Spiral center fits EXACTLY
  (1024.00, 1024.00) (mean err 0.003). => coin offset dx=-0.5, dy=+9.26 px
  (south), and the ₿ sits ~9 px lower still inside the disk. Real, precise —
  but no scalar meaning found (coin geometry/offset/RGB tested, fresh6 F5).
- SecretAdmirere's overlay constants (theta_k = 90.0501 + 49.73946k,
  R_k = 50.6057 + 75.4179*sqrt(k+0.5), em 66.1, ink-center (1023.90,1017.96))
  are fit artifacts of a DIFFERENT center convention; his "true geometric
  centre = coin" claim is WRONG by ~9 px (measured). (fresh4/5/19)

## 3. Third transcription (EMT) — provenance AND reliability verdict

NEW FACT: `cells256.aid` ("AFTB angular id") == box id of
`arturfromtheblock/emoji-mapping-tool` (GitHub) project file, 256/256 exact.
- "AFTB" (Bitcointalk, msg 67039508, 2026-08-13) == "arturfromtheblock"
  (repo committed 2026-08-13, same day; initials match).
- The tool's project holds 257 boxes: ids 1..258 MINUS 23 (deleted by AFTB;
  nextId=259; unrecoverable — repo has a single commit, wayback has one
  capture). Box 258 = THE COIN: (962,963,123,123), char "b", name "CUSTOM
  INPUT", unified 0062.
- => aid is workflow metadata (hand-drawn box numbering, roughly outside-in
  with jitter; spearman(aid,angle)=-0.14, (aid,radius)=-0.23), NOT angular
  data and NOT author data. Any "aid meaning" theory is misdirected. (fresh7/8)

RELIABILITY VERDICT (fresh19): EMT's sel9 codepoint sequence yields a 25-byte
low-byte stream != H (32 bytes). AFTB dropped tones at positions 43, 91, 217
and tone+27A1-arrow at 137. H is ground truth (on-curve, derived by NotATether
from the image BEFORE any transcription existed; byte-exact from cells256).
=> cells256's sel9 reading is VALIDATED; EMT is demonstrably wrong at 4 of 9
validated positions. EMT totals vs cells256: 49 base-glyph diffs + 82 tone
diffs (fresh10) — EMT is the weaker transcription, NOT ground truth.

Unresolved genuine disputes (need the author's actual glyph source):
- pos 62: cells256 `1F934-1F3FD` (prince, E3.0) vs EMT `1FAC5-1F3FF`
  (person with crown, E14.0) — confusable crowned figures; AFTB typed it
  manually ("CUSTOM INPUT").
- pos 201/203: mage(1F9D9) <-> cyclist(1F6B4) appear SWAPPED between the two
  transcriptions.
- pos 185/187/189: levitating-person / black-heart / pushing-hand shuffled.

## 4. Cracking-face resolution (author hint 2026-10-07)

- pos 232 = U+1FAEA "distorted face" (E17.0) — BOTH transcriptions agree;
  AFTB typed it manually (his Apple-based picker lacked it).
- U+1FAEB "cracking face" is E18.0. Unicode 17.0 = Sep 2025; the annual cycle
  puts 18.0 at ~Sep 2026 — AFTER the puzzle image (2026-06-05). Corroboration:
  jdecked/twemoji@latest (Dec 2026) serves `1faea.png` but 404s on
  `1faeb.png`; npm emoji-datasource-* stable packages are all v16.0.0 (pre-E17).
- => The image cannot contain an official 1FAEB glyph. The author's "cracking
  face" is a nickname/misnomer for the distorted face (or a deliberate pointer
  at the adjacent-codepoint relation). Seat 136's "cracking face forms" were
  therefore built on the right cell but possibly the wrong semantics; the
  codepoint-adjacency itself (EA/EB, 129770/129771) was oracle-tested as a
  scalar (fresh6 F9) — dead as d/k/c.

## 5. Meta-clue `gvonys fhelucrM kbZ` — one real decode, inert payload

NEW FACT: word 2 reversed + ROT13 decodes:
  "fhelucrM" -> reverse "Mrculehf" -> ROT13 -> **ZEPHYRUS** (west wind).
- This was the ONLY meaningful dictionary hit across ~5k decryptions
  (4 reading orders x 3 words x 25 Caesars + Atbash + 54-key Vigenere/Beaufort
  + QWERTY<->Dvorak/AZERTY/Colemak layout conversions; Openwall dict 2.67M
  words, len>=4 scored). Expected false-positive count for 8-letter strings at
  this attempt volume ~1e-4 => the decode is very likely intentional.
- Capital correspondence is consistent: ciphertext word-final capital M maps
  to plaintext-initial capital Z under reverse+ROT13.
- Words 1 ("gvonys") and 3 ("kbZ") do NOT decode under any tested operation
  (best: "flabit", "Mox" — non-words). Consistent with the author's framing
  ("to either wake up or confuse even more your LLMs"): word 2 is real, the
  rest is noise/bait.
- Payload is inert: no wind-related emoji exists anywhere in the transcription
  (fresh18 W5); the west-pointing cell is pos 230 "man superhero" (270.07°);
  west-start circular orders are dead for sel9 (fork nine_orders, 1.09M
  scalars) AND for the full 256-cell spiral in 6 stream modes x 2 directions
  (fresh18, 101,312 scalars); "zephyrus"/"zephyr"/"west"/A1Z26/compass-cell
  scalars dead (fresh18 W4, fresh21, 76 scalars).
- KarTonP's "two clues right away" + author's "The third one helps as well"
  (three step-clues) remains unsatisfied by a single decodable word; the
  referent of "the third one" stays open (fork Q10b, unposted).
- VERDICT: meta-clue remains closed as a scalar source; ZEPHYRUS is recorded
  as the one verified linguistic artifact.

## 6. Emoji-source identification — Twemoji ELIMINATED

bbox-normalized luminance NCC of cell glyphs vs Twemoji 72x72 templates on
cells where both transcriptions agree (fresh11/12): pos177 0.77, pos161 0.53,
pos41 0.36, pos256 0.35, pos1 0.32, pos232 0.21, pos11 **0.03**; mean 0.37.
A true source yields >0.8 uniformly; pos 11 (validated by H) at 0.03 is
decisive. => The author's render source is NOT Twemoji. npm emoji-datasource
packages (apple/google/facebook/twitter/openmoji/messenger) all stale at
v16.0.0 (no E17 glyphs); noto-emoji path guesses 404'd. The source remains
UNIDENTIFIED — seat 081's unblock path ("derive templates.json from pinned
Twemoji/Noto set") is only half-executable: Twemoji is now ruled out; the
actual source (or Noto at the right version) is still missing, which is why
the 49 base-glyph disputes and the ~8 residual tone errors in cells256
(author's own "97% of the recoloring") cannot be adjudicated.

## 7. Blocked analysis — what this session ruled out (with counts)

All below: oracle `check_int` over roles d (c*G==Q), k (x(c*G)==r), c (c*R==Q);
0 hits everywhere.

1. H as scalar: 12 integer interpretations + 26 known-scalar point equalities
   + full m in [1,2^16) scan. (~65.6k)
2. Artifact-derived scalars: sha1/sha256/md5/sha512 (BE+LE) of image bytes,
   corrected/as-posted signature b64, raw 65-byte signature, PGP block/body,
   meta-clue string, address, pubkey, hash160, title, author; funding txid
   (2ba79d0b...5964d3) BE/LE/reversed/halves. (within fresh6's 626)
3. sel9 geometry as scalars: positions/k/pair_n/aid/angles(int,round)/radii —
   concat, reversed-concat, sum, product, pairwise mixes, in position order,
   s-byte order, angle-sorted, radius-sorted. (fresh6 F3)
4. Spiral-fit constants (90.0501 / 49.73946 / 50.6057 / 75.4179 / 66.1 and
   scalings/combos). (fresh6 F4)
5. Coin geometry scalars: centroids, offsets, radii, scaled variants.
   (fresh6 F5)
6. H transforms as scalars: H>>shift for ALL 256 shifts, H mod 2^b for b in
   {64,96,128,160,192,224,248,252,255}, H//2, H*{3,r,z,s}, H±{r,z,s}.
   (fresh6 F6)
7. Meta-clue letter arithmetic: sums, index concatenations, per-word
   concat/2-digit, M*Z combos. (fresh6 F7)
8. aid-gap-23 relatives (23, 257, 23*256, 2^23, ...). (fresh6 F8)
9. Cracking-face fields: pos 232, aid 143, pair 123, angle*100, radius*100,
   cx*2, cy, pos*256+aid, 1FAEA/1FAEB codepoint combos. (fresh6 F9)
10. Raw signature constants as role scalars: r, s, z, Qx, Qy, Rx, Ry, n and
    negations; pairwise +/-/*// over (r,s,z); triples; s^2..s^64; s*i;
    XOR/AND/OR; shifts. (170)
11. EMT-transcription streams: 74 stream variants — cells256 baseline, EMT
    full-sequence, EMT base-only, cells256 base-only, UTF-8 streams (both
    transcriptions), per-cell EMT substitution at each of the 49 base-diff
    cells, single-cell corrections (pos62->1FAC5-1F3FF, pos232->1FAEB, both),
    coin-byte 0x62/0xBF/0x03/0x17 prepended+appended to both main streams —
    x contiguous windows {4,8,16,32} x BE/LE x byte strides 2..16. (81,176)
    => The "cells256 has wrong glyphs at EMT-disputed rows" revival lane is
    DEAD for every single-row and whole-stream EMT variant.
12. West-order full-spiral streams: angular order starting from west (270°,
    both rotational senses) x 6 stream modes (lowbytes, cp4be, cp4le, utf8,
    cp2be, hexascii) x all windows x BE/LE + 8/16-byte windows +
    modifier-dropped variant. (101,312 incl. W4/W5)
13. Single-row tone/gender substitution variants (MITM lane completion):
    for EVERY row: tone replace (x5), tone remove, tone add (append + insert
    after base), gender flip 2640<->2642 — 1,917 rebuilt streams x all
    32-byte windows x BE/LE. (91,892)
    => Seat 047's error-tolerant MITM lane (previously sel9 + suspect rows
    only) is now CLOSED UNCONDITIONALLY for all single-row tone/gender errors
    within low-byte-stream windows. Combined with the author's "97%
    recoloring" (~8 tone errors), no single-tone-error stream window can be
    the key under this extraction rule.
14. ZEPHYRUS-derived scalars: A1Z26 digits/bytes/sums, letter->cell-position
    low-byte streams, west/east/north/south-pointing cell fields. (76)

Also verified-negative this session (context): raw constants, artifact hashes,
txid — all dead; no hidden glyph; no hidden alpha/RGB layer; no wind emoji.

## 8. What remains open (input-shaped, per seat 160's synthesis)

1. The author's answer. Unposted pack questions still live: Q10b (referent of
   "the third one"), Q11 ("This is a hint." semantics), Q7 (P1 "elsewhere"
   location), Q5, Q9 (shuffle/rotate pointer). No author post after
   2026-11-18 in the obtainable record.
2. The author's actual emoji render source (NOT Twemoji — eliminated; npm
   datasources stale; Noto unresolved). Until templates from the true source
   exist: the 49 base-glyph disputes (pos 62, 201/203, 185/187/189, ...) and
   the ~8 unknown tone-error rows in cells256 cannot be adjudicated, and the
   "precise normalization" of skin tones (author: "easier than
   grayscale-to-tone ... if some overall observations are made") cannot be
   executed as glyph-matching. NOTE: tone-vs-grey remains at chance level
   under per-cell statistics (fork seats 016/029) — the author's "overall
   observations" have NOT been identified; this session found no new candidate
   for what they are.
3. The extraction rule for k (or d/c). ~160 fork families + ~341k fresh
   scalars are dead. The bottleneck is the rule, not the data: every plausible
   byte/geometry/tone/point channel of the image has now been converted to
   scalars under every reading order known to us, and the oracle says no.
   The author's "4 milliseconds" solution remains undiscovered; by
   elimination it is NOT: any emoji low-byte/codepoint/UTF-8 stream window
   (cells256 or EMT), any single-row tone/gender variant thereof, any
   H-interpretation, any known-scalar relation of H, any sel9 geometry
   combination, any west/east/north/south-start spiral order, any coin/aid/
   meta/cracking-face field scalar, any artifact hash, or any signature
   constant combination.

## Files

Scripts: phy-ci/experiments/fresh1_h_aid.py, fresh2_image.py, fresh3_image2.py,
fresh4_coin_spiral.py, fresh5_coin_bottom.py, fresh6_battery.py, fresh7_emt.py,
fresh8_emt2.py, fresh9_extra_glyph.py, fresh10_adjudicate.py,
fresh11_poc_match.py, fresh12_match2.py, fresh13_sources.py,
fresh14_constants.py, fresh15_emt_streams.py, fresh16_meta.py,
fresh17_meta2.py, fresh18_west.py, fresh19_verify.py, fresh20_tonevars.py,
fresh21_zephyrus.py, fresh22_faint_alpha.py, fresh23_faint_map.py.
Local data copies: emt_project.json (= repo project_file.json, sha-identical),
emt_README.md, emt_phy_emoji_data.csv (fetched from
arturfromtheblock/emoji-mapping-tool@main).
