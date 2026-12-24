# kTimesG author canon (verified 2026-12-24 from raw thread HTML)

Correct extraction: `<a class="message_number">#N</a>` comes AFTER the
poster_info block, so author attribution must be "last profile link BEFORE the
supplier link". Earlier extractor used "first link after", which shifted every
attribution by one post. Everything in this file is re-derived verbatim from raw
message_number-tagged spans across thread_p0/check24/cc110/p120.

kTimesG (OP) posts: 5, 7, 16, 19, 22, 29, 35, 43, 51, 54, 64, 66, 83, 88, 96,
107, 123, 124, 130, 132.

## Verbatim summary (attributions corrected)

- #5 (Jun 21): missing char in the SECOND code, not yet fixed; "The rest ...
  all correct and complete"; "If you reach a state where you believe 'this
  cannot be solved', you are missing the direct and indirect clues";
  "A final useful sign (the password's already mentioned)." + PGP block
  (`jA0ECQMKVwglgSLxlRn/…`, decrypts to `.\n` with passphrase
  "already mentioned").
- #7: quoting someone's decode, "But it's not the missing character."
- #16 (Jul 23): "the hints are already inside-out, and everyone seems to be
  stuck at the ASCII 8 cat incident"  ← AUTHOR, previously logged correctly.
- #19 (Jul 29): "My cat … managed to create the J incident. I guess this is
  what happens when you spend 3 days to create and validate a puzzle and then
  fail to publish the artifacts correctly. Fixed first post. To progress before
  wasting any compute power, the data speaks for itself, which creates some
  immediate conclusions, so no idea where it was ever hinted anything about
  using Kangaroo."  ← both "no Kangaroo" AND "data speaks for itself" are #19.
- #22 (Aug 13): quotes AFTB re address/"signature verifies":"Why would you
  think the address is wrong, since the signature verifies?"
- #29 (Aug 22): "You got pretty close with 97% of the recoloring, nice, though
  a much easier and precise normalization than grayscale-to-tone exists, if
  some overall observations are made." + "I haven't deleted anything, but
  apparently some higher power decided that verbalizing via abstract symbols is
  against the forum rules."
- #35 (Aug 28): EXTRA-LF CONFIRMED: "If you're referring to the extra LF, no,
  but I can't fix that for obvious reasons." + "everything required to solve is
  in the first post … actually much easier to solve then I anticipated. I
  already gave too many hints as it is."
- #43 (Sep 5): meta-clue block exactly `gvonys fhelucrM kbZ`
  (rotation+reversal → "Mox Zephyrus flabit"). "meta-clue to either wake up or
  confuse even more your LLMs."
- #51 (Sep 18): "There's no 'useless' information added into the puzzle …
  LLMs can only understand data they were trained about … [i'm annoyed at]
  going completely crazy about the semantical meaning instead of noticing the
  actual structural things that a human brain would instantly see and wonder
  about."
- #54 (Sep ~18): "This is not an AI slop playground …"
- #64 (Sep 23): quoting clark "Only if you already know that the image was
  redrawn and requires to test the skin-tone to fix the image." — i.e. skin-
  tone testing is ONLY needed if you know ahead the image was redrawn.
- #66 (Sep 23): quotes detechs re meta-clue, then says flatly "It is not what
  it is." (i.e. dismissing the Latin-decoding reading) and repeats/admits the
  question "Does globally swapping the two arms preserve the answer?" — as the
  final unquoted line, reading as HIS OWN structural question to solvers.
  NOTE: #64/#66 make a verified pair: tone recovery requires already knowing
  the image redraw story; a global A↔B arm swap is currently a structural free
  variable ("two classes, one bit to separate them" thread lore).
- #83 (Sep 15, later moved date): "The third one helps as well. But anyway,
  all the clues I've given were already in the puzzle, since the puzzle is
  already self-explaining itself. The smart approach can find the correct
  solution in 4 milliseconds. The matrix coefficients probabilistic activation
  approach seems to be struggling for 3+ months so far."  ← "4 milliseconds" is
  AUTHOR, now verbatim-provenanced (#83), re: KarTonP's "This phrase provides
  two clues right away" on the meta-clue.
- #88 (Sep 23): "This is a hint." — standalone author reply; posted within a
  thread where detechs had spelled out the c-relation algebra (c*R = Q,
  k=e*(s-r*c)^-1, c=d*k^-1). PLAIN reading: endorsing that algebra as the
  fruitful path, and by extension that finding `c` is cheap ("4ms").
- #96 (Oct 7): "So what does everyone think about the cracking face emoji?"
- #107 (Nov 20): "Looks like actual progress has been made recently, so I'm no
  longer worried the difficulty was extreme. There's nothing weird you need to
  assume when solving, everything is very logical and self-contained. Though
  one needs to 🤔 out of the 📦."  ("think out of the box" via literal emoji)
- #123 (Dec 15): Mitokashi-style switchboard lock "Verified Deterministic Facts
  Summary" — 7-word hyphen key, scrypt n=2^19 r=8 p=1 dklen=64, HMAC tag,
  shake_256+zlib over a 5916-char B64 blob. A HUMAN-ABLE sub-puzzle, "a person
  can trace all 7 wires in ~2-4 minutes", explicitly a copy-paste-AI filter.
- #124 (Dec 17): "Pretty close until the LLM seems to have chewed some magic
  mushrooms… Hopefully whoever solves this manages to explain it in a few
  simple steps, not 17 million lines of Lean garbage."
- #130 (Dec 20): "⁉️" (reply to Ezkurdim's Klein-4-structure 3-part question —
  read as noise/ambiguity, not 3 answers).
- #132 (Dec 20): "Everything required to solve the puzzle and move the funds is
  in the first post. Hints are optional, not recovery steps. I think you guys
  are at around 70%. I'm still amazed on how no one noticed the obvious weird
  thing in the picture." + quotes arg about equinox/solstice timing.

Corrections to previously-held notes ("persistent memory fix list"):

- "This is a hint." lives at #88 and follows detechs's c-R-Q algebra post,
  NOT after "c = d"k one-liner. Interpretation "This is a hint" points at
  c-relation algebra stands; wording in old notes mapped it to a different
  quote-order.
- "4 milliseconds" quote is #83 (author), saying solutions require noticing
  structural things visible in plain-sight — NOT a compute-time claim about
  hashing.
- Post #66 "It is not what it is." overturns the stale belief that the
  meta-clue "gvonys fhelucrM kbZ" should be treated as solve-critical Latin.
  The author is explicitly dismissing that reading; keep it as flavor only.
- Author date-times: post 5 Jun 21, 16 Jul 23, 19 Jul 29, 29 Aug 22, 35 Aug
  28, 43 Sep 05, 51 Sep ~18, 54 Sep ~18, 64 Sep 23, 66 Sep 23, 83 Sep 15(quote
  context) / 88 Sep 23 12:05 AM, 96 Oct 07, 107 Nov 20, 123 Dec 15, 124 Dec 17,
  130 Dec 20, 132 Dec 20 20:04. (Full timestamps in posts_all_clean.txt.)
- New thread facts proven verbatim: the 53B base64 in a posted Aug "paper"
  decodes to 33B `10388ae43be39729e7265a822c556d3380cf102daf8afcc77b20992c3ef6b32519`
  — oracle-checked as d/k/c role → DEAD (verified 33B-first test in
  experiments/c_battery + local oracle).
- Verified text/z is CLOSED: z confirmed by `sR == zG + rQ`, so no text
  reconstruction ever yields new information. Only k (or c) remains.
- Verified GIF (author_gif.gif sha fa535fdf…) is 75 frames of 60/70ms
  period-3 cadence (70,60,70 repeat) — encryption-CADENCE artifact, NOT
  steganography. Bitflat decoder is a false lead (produces 0x5b6d… repeating
  011/100 pattern consistent with the 3-cycle, nothing else).
- #123's watermark {}()() byte signature in the unlock key hints about
  over/under crossing glyphs ("()()" = closely-curve-past, no crossing).
- Full corrected post-text: `posts_all_clean.txt`, `author_canon.txt` in
  session temp, re-extracted 2026-12-24 with correct attribution.
