# Phy Challenge — Corrected Physical Geometry & Crack Analysis

Subagent deliverable. All numbers below are pixel-measured from
`phy_orig_check.png` and reproducible from the scripts in `experiments/`.

## Bottom line
- The community transcription (`data/cells256.json`, from SecretAdmirere/lembang)
  is **wrong at exactly 10 cells (5 pairs)**: pairs {100,101,102,108,109} =
  pos 185-190 and 201-204. Every other cell (246) is on-lattice as claimed.
- Corrected geometry: **`data/cells256_physical.json`** (same schema; `pair_n`/`side`
  overwritten with the PHYSICAL slot; originals kept as `claimed_pair_n`/`claimed_side`).
- The crack permutation = **one 6-cycle + two transpositions, ODD parity**.
  - Cluster 1 (185-190) is **NOT a clean 3-cycle** — it is a single 6-cycle.
  - Red heart (pos 189) is physically at slot **100B** (claimed 102A).
  - Cluster 2 (201-204) is **201↔203 AND 202↔204** (two transpositions), not just one.
- **sel9 → H is UNAFFECTED**: HS is byte-identical computed from the claimed and the
  physical file; sel9 ∩ crack = ∅.
- **No oracle hit** from any physical-order / fold / arm-swap "1-bit-per-emoji"
  reading tested (k_harness 420 scalars on each file; phys_sweep 153 unique).
  Honest negative — the physical reassignment by itself does not yield d/k/c.
- The crack is **NOT at a radius shell boundary**: the radial law is a smooth
  `r = B0 + C0·√(kk+½)` with monotonic spacing; the crack pairs have the same
  ~3.8 px spacing as their clean neighbours.

## 1. Lattice model (robustly refit from pixels, not the stale hardcoded constants)
Center (1024,1024); `bear = atan2(dx,-dy)` (0°=N, cw); kk = pair_n − 8.

| arm | b0 (°) | step (°/pair) | B0 | C0 | angular std | radius std |
|---|---|---|---|---|---|---|
| A | 0.0777 | 49.74100 | 50.3756 | 75.4231 | 0.605° | 4.46 px |
| B | 179.7476 | 49.73750 | 49.6335 | 75.5772 | 0.669° | 4.57 px |

(The earlier scripts' hardcoded B-offset 177.384 / fitted 170.05 were both wrong;
the true B-arm start is 179.75°, i.e. B ≈ A + 179.67°, near-antipodal.)
Validation: 246/256 glyphs land on their claimed slot; the only 10 that don't are
the crack. Independent connected-component re-segmentation (no cx/cy input) agrees
with the transcription centroids to a **median 2.87 px**.

## 2. Corrected crack table (pos → claimed → physical → displacement)
The other 246 cells are unchanged (physical == claimed). Margins = distance from
the glyph to the 2nd-nearest slot, so every assignment is unambiguous.

| pos | glyph | claimed | physical | disp (px) | margin (px) |
|---|---|---|---|---|---|
| 185 | rightwards pushing hand | 100A | 101A | 660 | 89 |
| 186 | person, light skin, curly hair | 100B | 101B | 648 | 87 |
| 187 | person in suit levitating | 101A | 102A | 660 | 85 |
| 188 | boy, medium-dark | 101B | 102B | 655 | 82 |
| 189 | **red heart** | 102A | **100B** | 1006 | 81 |
| 190 | deaf person, medium-dark | 102B | 100A | 1023 | 80 |
| 201 | mage, dark | 108A | 109A | 683 | 89 |
| 202 | leftwards pushing hand | 108B | 109B | 678 | 84 |
| 203 | person biking, light | 109A | 108A | 676 | 88 |
| 204 | hand with fingers splayed | 109B | 108B | 695 | 64 |

Slot census (which glyph physically sits in each crack slot), from raw ink:
100A←190, 100B←189(red heart), 101A←185, 101B←186, 102A←187, 102B←188,
108A←203, 108B←204, 109A←201, 109B←202. (Nearest-blob distances 1.8–18.4 px.)

## 3. Complete crack permutation
`π(slot)` = the slot now holding the glyph *claimed* for `slot`:

- **6-cycle (ODD):** `100A → 101A → 102A → 100B → 101B → 102B → 100A`
- **2-cycle (ODD):** `108A ↔ 109A`
- **2-cycle (ODD):** `108B ↔ 109B`
- total = 7 transpositions → **overall ODD parity**.

Reading of cluster 1: at the *pair* level it is a 3-cycle 100→101→102→100, but the
102→100 leg **flips the sides** (189: 102A→100B, 190: 102B→100A), which fuses the
would-be A-triple and B-triple 3-cycles into ONE 6-cycle. So it is not "clean".
Cluster 2 is the A-arm swap (201↔203) **plus** the mirrored B-arm swap (202↔204).

This supersedes the earlier coarse estimate ("3-cycle 185→187→190→185 + 201↔203"):
that tracking missed glyphs 186/188 and the B-arm transposition 202↔204 (the old
B-offset was wrong). Parity (ODD) is unchanged.

## 4. sel9 → H  (CONFIRMED unaffected)
sel9 = {11,41,43,91,137,161,171,177,217}. sel9 ∩ crack = ∅; all nine sit at their
claimed slots (all arm A). HS recomputed from `cells256_physical.json` is
**byte-identical** to the claimed-file HS:
`1dffd7ff0d400f0afcc3fdcefc0d400f0da10f3a390f77ff0d400f68fe0d080f`.
HS-as-scalar still hits no role (matches the standing "H role unknown" dead-end).
The derivation keys on *draw position → codepoint low byte*, which the slot
relabeling does not touch.

## 5. Oracle tests (tasks 4 & 5) — honest negatives
- `k_harness.py` on `cells256_physical.json`: 420 scalars, **0 hits** (same as the
  claimed baseline). The 7 channels × {pos, radius in/out, angle, pair} × truncations
  × endian family is dead for the physical geometry too.
- `phys_sweep.py` (new): arm channel (physical / claimed / **arm-swap gauge**) ×
  17 orders (radius in/out, angle from N/E/S/W cw+ccw, physical pair, arm-separated,
  and 5 fold variants anchored at the crack radius) × {msb, lsb, bitrev, comp}, plus
  the other channels under natural orders: 153 unique scalars, **0 hits**.
- **Fold / shell question:** the crack is NOT at a radius shell boundary. Radial
  spacing is smooth (≈3.9 px/pair through pairs 100-109, matching neighbours 96-99
  and 110-113); there is no discontinuity or special radius. The crack is TWO
  interleaved clusters (100-102 at r≈776-784 and 108-109 at r≈806-810) separated by
  clean pairs 103-107 (r≈787-803) at the same spacing — not one contiguous band.
  Angular winding at the crack is 12.71-13.96 turns (non-integer). So "folding the
  spiral at the crack radius" has no radial-shell justification, and no fold ordering
  tested produced a scalar.

## 6. What the crack provably encodes (and what it doesn't)
Provably (pixel-measured):
- A positional, not tonal, anomaly in exactly 5 pairs; ODD-parity permutation;
  cluster 1 is an arm-crossing 6-cycle, cluster 2 is two within-arm transpositions.
- It is a faithful **anti-transcription checksum**: trusting `cells256.json` yields a
  geometry that is wrong at 10 slots; measuring pixels yields the truth. This matches
  the author's "the data speaks for itself."

Not established (do not over-claim):
- The crack does **not** by itself yield d/k/c under any reading tested here.
- Its exact cryptographic role is unresolved. Two structural hypotheses remain open
  and are consistent with the author's hints ("two classes needing exactly one bit",
  "does globally swapping the two arms preserve the answer?"):
  (a) the arm-crossing 6-cycle may **break the A/B arm gauge symmetry** (i.e. fix which
  arm is "A"), and (b) the ODD parity / red-heart placement may be a marker. Neither
  is proven; both would need the correct read order + bit channel to cash out, which
  the sweeps here did not find.

## Files
- `data/cells256_physical.json` — corrected 256-cell physical geometry (deliverable).
- `results/crack_permutation.json` — cycles + per-cell crack rows + model.
- `results/lattice_model.json`, `results/phys_sweep.json` — fit + sweep record.
- `experiments/lattice_physical.py`, `make_physical.py`, `verify_pixels.py`,
  `phys_sweep.py`, `radius_analysis.py` — all reproducible scripts.