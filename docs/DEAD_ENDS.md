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

## Image / geometry — open (subagent tracks)
- Phyllotaxis CRACK confirmed (anomaly subagent, pixel-verified): 5 displaced
  pairs {100,101,102,108,109} = cells 185-190, 201-204. Structure: 3-cycle
  (185→187→190→185 on claimed slots) + transposition (201↔203) = ODD parity.
  Angular-only (radii fit √-law ±10px). Leading hypothesis: crack resolves the
  A/B arm gauge ambiguity (author: "does globally swapping the two arms
  preserve the answer?" + "two classes needing exactly one bit").
- Tone-crack correlation NEGATIVE: no crack cell is a local gray outlier
  (band 755-835 |z|>2 empty). Crack is positional, not tonal.
- cells256.json cx/cy are PHYSICAL (measured ink centroids), so radial
  (in-out) reading by position is unaffected by the slot mislabeling; the
  crack matters only for slot/lattice-site-based reading.
- sel9 (pos 11,41,43,91,137,161,171,177,217) all arm A; codepoint low bytes
  reproduce HS exactly. Not in crack set → H unaffected by crack.
- k_harness.py (committed): 7 bit-channels (arm, tone_med, tone_mean, zwj,
  tone_mod, has_mod, parity_pos) × 5 read-orders (pos, radius, radius_out,
  angle, pair) × head/tail 8/16/32/64/72B truncations × big/little endian.
  Baseline on CLAIMED geometry: 420 scalars, 0 hits. Re-run against
  cells256_physical.json when the geometry subagent delivers it.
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
