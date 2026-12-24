# Dead-end ledger — Phy Challenge (verified negatives, do NOT re-run)

Every family below was oracle-checked (phy-ci/tools/oracle.py check_int →
d/k/c roles; verify_d end-to-end). All NEGATIVE as of 2026-12-24. The only
remaining path is image-derived k/c extraction (subagent tracks) or the
switchboard scrypt lock (sweep_three running).

## Crypto / algebraic shortcuts — ALL DEAD
- Small scalars 1..2000 for c-role (c*R==Q): 0 hits (experiments/c_battery.py).
- Structured scalars (powers of 2, puzzle constants 39/74/77/2026/4084, H
  fragments, s as int): 0 hits.
- k-role x(vG)==r for v in 1..500 + structured: 0 hits.
- Algebraic ratios over {r,s,z}: all pairwise/triple products, quotients,
  diffs, small-constant combos, squares, byte-extracts (332 candidates):
  0 hits (experiments/c_ratio_battery.py).
- H-derived scalars (Hx, Hy, reverses, full03, ±1): 0 hits (h_probe.py).
- H linear combos a*H+b*Q for a,b in -6..6 landing on x==r or ==Q: none.
- 9 s-bytes → 9 emojis → inside-out low bytes reproduces H exactly
  (031dffd7…0d080f) — construction CONFIRMED, but H is not d/k/c and no
  small aH+bQ relation. H's algebraic role remains UNKNOWN.
- 66-byte ZWJ assembly (positions 137/177/217) in 20 encodings
  (min/24/16-bit BE+LE, UTF-8/16/32, + reverses): 0 hits.
- Aug "paper" 33-byte blob 10388ae4…b32519 (post #34): decodes clean, not a
  role hit.
- J-less base64 slabs (r=d1dd6f…, s1=16e242…, s2=134b7d…): no role hit.
- detechs-2 index set (22,226,66,202,74,232,106,246,108) low bytes: reverse
  read makes an on-curve point but no scalar match.
- Meta-clue "gvonys fhelucrM kbZ" (→ "Mox Zephyrus flabit") as scalar/bytes
  in all rotations/reverses/rot13/spacings: 0 hits. Author (#66): "It is not
  what it is." — flavor only.
- Author GIF (sha fa535fdf…): 75 frames, durations are pure 3-cycle
  (70,60,70)×25 — encoder cadence, NOT stego. Frame-diff bbox = full spinning
  disc; no static glyph; no frame-level hidden data.
- Text/z reconstruction track CLOSED: z is locked by sR == zG + rQ; no signed-
  message byte layout can leak d. 7 CRLF/noLF/block variants of post#1 block1
  all fail to reproduce z (and needn't).

## Switchboard scrypt lock — exhaustively closed for ≤2 wrong slots
- Traced key + all 5040 orderings: 0 hits (sweep_perm.py).
- Any single-word replacement (119): 0 hits (sweep_one.py).
- Any two-word replacement, fixed socket order (5712 = C(7,2)×17×16): 0 hits
  (sweep_two.py, 1829s, 10 workers).
- 32-key ambiguity matrix (subagent overturns at slots 1,2,3,5,7): 0 hits.
- Format variants (hyphen/space/concat/comma/underscore/UPPER/Capitalized/
  reverse-word/reverse-chars): all rejected.
- IN PROGRESS: sweep_three.py — any 3-word replacement (142,800 =
  C(7,3)×17×16×15), ~12h, 10 workers. Covers ≥3-wrong-slot space.
- Best trace (2 independent + subagent re-trace): socket4=EMBER (high conf,
  over/under gap under band-Q @(1011,640)), socket6=VELVET (med-high, forced),
  others low-med/ambiguous. Prior "marble/lantern" for slots 3/7 overturned to
  timber/copper by subagent but those specific fixes are dead (covered by
  sweep_two + 32-matrix).

## Image / geometry — crack REFINED + exhaustively swept (NEGATIVE for d/k/c)
- Phyllotaxis CRACK confirmed + pixel-refined (geometry subagent, 2026-12-24):
  5 displaced pairs {100,101,102,108,109} = cells 185-190, 201-204. TRUE
  B-arm offset = 179.748° (old scripts' 177.38/170.05 were WRONG). Refined
  permutation (supersedes coarse 3-cycle estimate): cluster 1 is ONE 6-CYCLE
  100A→101A→102A→100B→101B→102B→100A (the 102→100 leg flips sides), cluster 2
  is TWO 2-cycles 108A↔109A AND 108B↔109B. Total ODD parity. Red heart
  (pos189) physically at slot 100B (claimed 102A), displaced 1006px.
  246/256 glyphs on claimed slots; exactly the 10 crack cells aren't.
  disp_px ~660-695px = one 49.74° lattice site (arc len at r~780).
- CONCLUSION: crack is a positional ANTI-TRANSCRIPTION CHECKSUM ("the data
  speaks for itself"), NOT a scalar source. Does not yield d/k/c under any
  tested reading. Open-but-unproven: arm-crossing 6-cycle may break A/B gauge;
  odd-parity / red-heart placement as marker. Would need correct read order +
  bit channel to cash out — sweeps did not find one.
- k_harness.py on PHYSICAL table (cells256_physical.json): 420 scalars, 0 hits
  (same as claimed baseline).
- phys_sweep.py: arm channel (physical/claimed/arm-swap gauge) × 17 read
  orders (radius in/out, angle N/E/S/W cw+ccw, physical pair, arm-separated,
  5 fold variants) × {msb,lsb,bitrev,comp} + other channels = 153 unique
  scalars, 0 hits.
- Fold/shell: crack is NOT at a radius shell boundary — two interleaved
  clusters (100-102 @ r~776-784, 108-109 @ r~806-810) separated by clean
  pairs 103-107 at same ~3.9px/pair spacing. Winding at crack 12.71-13.96
  turns (non-integer). No fold ordering yielded a scalar.
- sel9→H CONFIRMED unaffected: sel9 ∩ crack = ∅, HS byte-identical from
  physical file (1dffd7ff…0d080f). H-as-scalar still hits no role.
- Tone-crack correlation NEGATIVE: no crack cell is a local gray outlier
  (band 755-835 |z|>2 empty). Crack is positional, not tonal.
- cells256.json cx/cy are PHYSICAL (measured ink centroids), so radial
  (in-out) reading by position is unaffected by the slot mislabeling; the
  crack matters only for slot/lattice-site-based reading.
- k_harness.py channel/order space: 7 bit-channels (arm, tone_med, tone_mean,
  zwj, tone_mod, has_mod, parity_pos) × 5 read-orders (pos, radius,
  radius_out, angle, pair) × head/tail 8/16/32/64/72B truncations × big/little
  endian. Claimed baseline 420/0; physical table 420/0 (see above).
- Community 160-seat phy-fork: 0 hits (ANALYSIS.md). Their "lattice" hits are
  unrelated math. The crack is NOVEL relative to all public work.
- Community repos quiet: SecretAdmirere last commit Dec 4; agntn/puzzles
  unrelated; no public solve. lembang78/turjaun/floflo777 repos 404.
- Pos 232 "cracking face" = U+1FAEA distorted face, ON-lattice, not anomalous;
  literal "cracking face" U+1FAEB is Emoji 18.0 (Sept 2026, AFTER the June
  image) and ABSENT. Pointer/flavour, not data.
- Central coin: only colored object, symmetric alpha, no right-edge anomaly;
  34 edge divisions = phyllotaxis flavour (Phy). Retired.

## Bottom line
Prize live: bc1qrpn28qa82uyjg37dvsz3w7wpm3kpdea957nm9p, 800,000 sats, unspent
(block 954728). Solve requires image-derived k (or c). Algebra is exhausted;
the answer is in the pixels. Two subagent tracks (geometry/crack, H/k) +
sweep_three are the only live compute.

## Crack-derived scalar/order families — DEAD (2026-12-24, crack-candidates subagent)
Complements CRACK_REPORT.md (geometry track: k_harness-physical 420 +
phys_sweep 153, also 0 hits). This track enumerated every scalar/order family
derivable from the crack itself; 2,270 unique scalars through check_int
(d/k/c), ALL NEGATIVE. Scripts: experiments/crack_scalars.py,
crack_orders.py, crack_orders2.py; records: results/crack_scalars.json,
crack_orders.json, crack_orders2.json.
- F1 index sets: crack pos {185-190,201-204} (+0-based), pair_n {100,101,102,
  108,109}, k=pair_n-8 {92,93,94,100,101}, aids, codepoints (full/low, per
  glyph/concat BE+LE), singles/sums/prods/XORs, dec+hex concatenations
  (fwd/rev), per-pair and per-cell products, sigma-cycle-ordered streams
  (6-cycle, transpositions, variants). 0 hits.
- F2 read orders: slot orders C (claimed==pos), P (physical occupants),
  S (sigma applied to labels) x 28 channels x 10 int variants (whole/head8/
  head16/tail8/tail16 bytes BE+LE) + geometry orders pos/radius_in/radius_out/
  angle x same. Supplement: channel-pair XOR, 2-bit interleaves (512-bit mod
  N), 4-channel XOR. 0 hits.
- F3 angles: fitted model b0/step/B0/C0 both arms, task constants (90.05,
  49.73946, 50.6057, 75.4179, 177, 49.74), crack angle_deg/bear, dang/disp/
  margin px, scales x1..x1e8, round; LCG-seed expansions (8B/32B) from 5
  seeds. 0 hits.
- F4 arm gauge: ALL 2^5=32 local A/B assignments at pairs {100,101,102,108,
  109}: arm-bit flip on 7 orders + within-pair glyph swap on C/P/S (primary
  channels) + combined flip&swap; global arm complement (7 orders), global
  128-pair swap (3 slot orders x 4 channels), global complement+swap combo.
  0 hits.
- F5 radii/counts: crack radii x{1,10,100,1000}, squares, phys-vs-claimed
  deltas, sqrt-law residuals, sum/prod/XOR/concat of radius*100, shell counts
  (256/128/5/10/6/2/3/...). 0 hits.
- F6 bounded crack x {r,s,z} algebra: 12 crack bases x 10 ops (x_s, x_r, x_z,
  +/-z, x_s+z, x_r+z, x_s-z, neg, inv). 0 hits.
- Bonus: crack-only 10-bit reads (4 primary channels) + 16/32-bit padded
  variants + all 32 gauges. 0 hits.
NOT covered (honest boundary): interleaves/XORs beyond the 4 primary channels;
permutations applied to geometry-order reads (label-independent by
construction); non-crack radii/angles as scalars; pixel stego beyond the
crack structure; red-heart-as-marker hypothesis (no scalar mapping specified).
Combined with CRACK_REPORT + phys_sweep, the one-bit-per-emoji reading space
around the crack (all single channels x natural orders x gauge resolutions)
is now thoroughly covered and negative.

## Crack NEW families (a)-(d) — DEAD (2026-12-24, crack-newfam subagent)
Re-anchored on the REFINED crack (results/crack_permutation.json: cluster 1 =
ONE 6-cycle 100A→101A→102A→100B→101B→102B→100A with the 102→100 side-flip
leg, cluster 2 = two 2-cycles, ODD parity; true B-offset 179.748°). Does NOT
re-run k_harness/phys_sweep/crack_scalars/crack_orders/crack_orders2.
Script: experiments/crack_newfam.py; record: results/crack_newfam.json
(family_counts GA=150, GB=140, GC=134, GD=196). 620 unique scalars through
check_int (d/k/c) + 126 geometry POINT tests. ALL NEGATIVE (0 hits).
- GA (6-cycle as group-theoretic object, non-bit assemblies): order/sign/
  cycle-type invariants (7 transpositions, 6^6, 6!/7!/10!, C(10,6), sign −1),
  permutation-matrix trace/det/permanent + charpoly digits, Lehmer codes
  (factorial number system) of the 6-cycle, its inverse, and the full 10-slot
  permutation, slot-index displacement invariants (sum=0, abs=24, sq=66,
  prod=3840, ±12 split; pair-level abs=12/prod=4), string+byte hash
  assemblies (6 digest fns × cycle/permutation strings), σ^i rotations
  (i=0..5, both directions) of the cycle glyph order, sha256 of the
  full-permutation-reordered 256-glyph streams (C/P/S orders × 4 byte
  encodings, + crack-only P/S). Hashing of reordered streams is new here
  (earlier tracks only packed ints directly). 0 hits.
- GB (red heart @ 100B marker): pos/slot-linear-index/kk/aid/disp/margin/
  cx/cy/dx/dy/rad/bear/codepoint scalars (0x2764, 0xFE0F, 0x2764FE0F; note
  100B→185 and 102A→188 linear indices coincide with pos 185/pos0 188 —
  flagged, no cash-out), ranks among the 10 displaced cells (disp/margin/
  |dang|, asc+desc; heart = 2nd by disp, behind pos 190 @1023px), string
  hashes ("red heart", "❤", "100B", "102A", "189", "1006", "1005.5"…),
  LCG 8B/32B from 13 marker seeds, NEW side-FLIP channel (claimed side ≠
  physical side; exactly 2 ones = the 102→100 leg) as 256-bit MSB/LSB and
  10-bit reads, heart claimed→physical displacement vector (−814,+595). 0 hits.
- GC (crack geometry as POINTS, not scalars): 126 candidate points — (cx,cy)
  and (dx,dy) of all 10 crack cells at scales ×1/2/4/256/65536, negated
  (dx,dy), cluster centroids + centroid deltas (cluster1/cluster2/all-10),
  (kk,side) lattice points of the 5 crack pairs — NONE on secp256k1
  (0/126), so no R/Q equality or small-multiple (m·G/m·R/m·Q ≤ 65535)
  structure exists in any of these constructions; plus raw cx/cy/dx/dy
  scalar assemblies (singles, negations, abs, dec concat, 8+8-byte pair
  BE/LE) which no earlier track had tested. 0 hits.
- GD (corrected offsets as scalars/seeds): round(f·10^k), k∈{0..8}, of all 8
  lattice-model floats (F3 only truncated with int(); round yields the
  refined 179748 vs truncation 179747 etc.), refined rounded constants
  (179.748, 49.738, 49.741, 0.078, ang std 0.605/0.669, rad std 4.46/4.57,
  antipodal defect 0.33018, arm sum 179.8253 / midpoint 89.9127, winding
  12.71/13.96), arcsec (647091/647092) + radian/grad conversions, LCG seeds
  + sha256 of "179.748"/"49.738"/full-precision model strings. 0 hits.
Boundary honesty: hash families = 6 standard digests only (sha256/sha512/
sha1/md5/blake2b/blake2s); non-integer scalars tested at decimal scales
1..10^8 only; points tested only at integer pixel/centroid constructions
(no curve-lifting, which is measure-zero anyway). Full-coverage negative
for the four specified families; combined with the ledger above, every
crack-derived reading family tried to date is exhausted and negative.
