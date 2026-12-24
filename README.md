# Phy Challenge — CI verification workspace

GitHub Actions is the **only submission / verification channel** for answer
candidates on this repo.

Target: kTimesG's **Phy Challenge** (0.008 BTC, unsolved since 2026-06-05)

- address: `bc1qrpn28qa82uyjg37dvsz3w7wpm3kpdea957nm9p`
- pubkey:  `02425afdd1716149faf414b6fdb96d5e7afc8ce42496042f4df559c80a7c6650eb`
- hash160: `1866a383a757092447cd64051779c1dc6c16e7a5`
- signature (BIP137 header 39, P2WPKH):
  - `r = 4775bc7c8b5905e441664185f426656bbc8e05c0e780e02f1f9b3c940d06b2f8`
  - `s = 5b890b292ba1abd9b1` (9 nonzero bytes, every byte odd)
  - `z = bc4fda25213e0528c531760d82529fd2ac59570ee028f9909f1c83915e481d3f`

## How to submit an answer (CI only)

Actions → **phy-ci** → *Run workflow* and fill the `candidate` input with a
32-byte scalar in hex (with or without `0x`) or base64. The `submit` job checks
the candidate in all three roles and, on a hit, algebraically recovers the
private key and verifies it end-to-end (pubkey, hash160, bech32 address, WIF):

| role | test | recovered key |
|---|---|---|
| `d` | `c·G == Q` | `d = c` |
| `k` | `x(c·G) == r` | `d = (s·c − z)/r mod n` |
| `c` | `c·R == Q` | `d = c·z/(s − c·r) mod n` |

`R` is the ECDSA point with `x(R) = r` (`R = s⁻¹(zG + rQ)`).
A run without a candidate simply executes the oracle, integrity check and the
four sweeps below on every push.

## Layout

- `tools/oracle.py` — constants, pure-Python EC math, coincurve-accelerated
  `check_int`, algebraic `recover_d`, full `verify_d` (with pure-Python
  RIPEMD-160 and BIP-173 bech32 so it works on OpenSSL 3 runners).
- `tools/integrity.py` — oracle + dataset self-checks (including the exact
  32-byte HS reconstruction from the nine s-selected emojis).
- `data/cells256.json` — 256 cells in draw order (pos 1..256):
  pair_n, side, AFTB angular id, Unicode codepoints, name, pixel centroid,
  angle, radius, mean grayscale luminance. Derived from the public
  `SecretAdmirere/kTimesG-PhyChallenge` final CSV + AFTB angular map +
  the public 2048×2048 puzzle image.
- `experiments/torus_fold.py` — torus / fold sweep (see below).
- `experiments/klein4.py` — 64 Klein-4 square nibble/pair-XOR sweep.
- `experiments/hs_transforms.py` — structured byte/bit transforms of HS and
  algebraic combinations with `r, z, s`.
- `experiments/nine_orders.py` — all 9! orders of the nine s-selected emoji
  low-byte blocks (canonical, block-reversed, reverse order) plus natural
  angular/radius/west-wind orders with full-codepoint byte windows.

## Sweep coverage (latest CI run)

- **torus_fold**: 16×16 grids from draw order and angular order; dihedral
  rotations/mirrors, snake rows/cols, skew/twist folds `(r,c)→(r,(c+k·r) mod 16)`,
  diagonal/anti-diagonal walks, all 16×16 torus translations; 25 one-bit
  channels; MSB/LSB-first × BE/LE bytes × complement variants; fold-pair
  XOR channels for 7 fold pairings (A/B pairs, k↔k+64 ring, mirror rows/cols,
  grid antipodes, twisted fold, grid half-shift).
- **klein4**: 6 groupings into 64 groups of 4 (ring k/k+64, same-side ring,
  consecutive pairs, stride 64, angular quadruples, angular blocks); all 24
  cell→bit orders, both nibble orders, both byte orders, cyclic nibble
  rotations; 4 pair-XOR code bits per channel; two-channel 2-bit XOR codes.
- **hs_transforms**: 32-byte HS stream (`1dffd7ff0d400f0afcc3fdcefc0d400f0da10f3a390f77ff0d400f68fe0d080f`):
  cyclic byte/bit rotations, word reversals/swaps, faro in/out, deinterleave,
  nibble swap, bit reverses, complement, XOR patterns, cumulative xor/add,
  byte sorts, byte/bit matrix transposes, 16/8-byte slices, and ~50 algebraic
  combinations with `r, z, s` per transform.
- **nine_orders**: 9! orders × 3 block variants (1,088,640 streams) plus
  natural orders (position, s-byte, angle, radius, pair, west/east/north/south
  circular starts) × 6 stream modes with all 32-byte windows.

## Status

**No private key recovered. No public solve exists.** Every sweep in CI ends
with `hits=0`. Claims of a solve are only valid if the `submit` job (or a
sweep hit) reports `verified=true` with the target pubkey, hash160 and address.

Earlier dead ends (kept for context, do not re-run blindly): small d/k/c
±2⁴⁰ (BSGS), 9! block permutations of HS (re-checked here), exhaustive 5⁷
skin-tone sweep on the HS stream, natural orders of HS, PGP hint and meta-clue
bait checked, 160 community CI experiments with 0 key hits.
