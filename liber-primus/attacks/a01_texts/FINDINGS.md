# Attack 01 · Key streams from texts Cicada referenced

**Result: negative.** None of the 50 new key streams decodes any LP2 section above the random-key null. This closes pnotisdev's open item 13 for these texts and transforms.

## What was screened

`make_streams.py` builds 50 streams. The texts were transliterated to Gematria Primus with greedy digraphs, the same way the solved pages are spelled.

| Source | Length | Streams |
|---|---:|---|
| Liber AL vel Legis (all three chapters, verse numbers removed) | 21,762 runes, 5,908 words | runes, reversed, Atbash, prime values, totients, prefix sums of runes and primes, word sums of runes and primes, word lengths, prefix word sums |
| Old English Rune Poem (transliteration in Dukotah's repo) | 2,533 runes | same; the word-level streams are too short for a 300-rune window |
| Blake, *The Marriage of Heaven and Hell* | 18,685 runes | same |
| Tao Te Ching, Legge translation | 41,622 runes | same |
| RAND, *A Million Random Digits* | 10⁶ digits | digits, digit prefix sums, pairs mod 29, pairs < 87 // 3, triples mod 29, triples < 986 // 34 |

The engine is pnotisdev's `kscreen`. It tests c = D(p) + m·k + b for any substitution D, any shift b and any language, with both anti-repeat models (skip and coin), on 300-rune windows of the eight LP2 sections. The text streams were run with all 28 multipliers m and RAND with m = 1 and 28.

## Controls

- **Positive:** two of the new streams were planted into held-out English with a random substitution: Liber AL prefix sum of primes at offset 5,000 (m = 1, skip model) and RAND pairs < 87 at offset 300,000 (m = 28, coin model). Both were recovered at the exact offset, multiplier and model, with IoC 1.749 on the window.
- **Null:** 40 i.i.d. random streams under the same settings as the text screen.

## Results

| Screen | Decodes | Best IoC | Section bests |
|---|---:|---:|---|
| Text streams, all multipliers | 296,395,904 | 1.324 | 1.285 to 1.324 |
| RAND streams, m = 1, 28 | 115,044,992 | 1.307 | 1.278 to 1.307 |
| Text streams, one extra key value per word boundary (advsep = 1), m = 1, 28 | 21,071,168 | 1.274 | |
| Text streams, also one per line or page break (advsep = 2), m = 1, 28 | 21,051,456 | 1.288 | |
| **Null**, 40 random streams, all multipliers | 351,554,560 | **1.331** | 1.286 to 1.331 |

The pass threshold is 1.40; English plaintext gives about 1.75. Both real screens stay at or below the null, and each section's best hit comes from a different stream and offset.

## Not excluded

- Other transliterations of the texts (letter-by-letter instead of digraphs, other editions of Liber AL, the Rune Poem in modern English).
- Other number transforms (decimation, products, hashing of these texts).
- Keys from these texts combined with a second layer (keyword Vigenère, mixed outer alphabet).
- Extra key advance at word boundaries of more than one value (advsep = 3 to 5), or with all 28 multipliers. The advsep runs used m = 1 and 28 only, with no planted control of their own; the engine's advsep code path has pnotisdev's controls (ADVSEP.md).
