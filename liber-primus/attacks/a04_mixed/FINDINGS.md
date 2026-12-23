# Attack 04 · Outer mixed alphabet around attack 01's key streams

**Result: negative.** With any of 44 outer alphabets, none of the 44 text streams decodes any LP2 section above the random-key range.

## Hypothesis

c_i = σ(p_i + m·k_j + b) mod 29. A running key is added, then the result is relabelled through a mixed alphabet σ before it reaches the page. The ciphertext IoC does not change under σ, so every earlier screen was blind to this family. This is the first "left to do" item in pnotisdev's STATUS. They ran it with their own key library only.

pnotisdev's front-end (`relabel_export.py`) undoes σ on the ciphertext, and the ordinary kscreen screen then sees p + m·k. The 44 σ are their distinct settings:
- Atbash
- keyword-mixed alphabets for 17 Cicada keywords (DIVINITY, FIRFUMFERENFE, CIRCUMFERENCE, INSTAR, PRIMES, CICADA, LIBERPRIMUS, WELCOME, KOAN, INTUS, PILGRIM, WISDOM, TRUTH, SACRED, DIVINE, EMERGE, SELF)
- affine maps x → a·x for a = 2..27

The keys are attack 01's 44 text streams (Liber AL, Rune Poem, Blake, Tao Te Ching). The screen used m = 1 and 28 and both anti-repeat models, on the 8 LP2 sections in 300-rune windows.

## Control

A Liber AL stream (prefix sum of primes, offset 5,000) was planted into held-out English with a random inner substitution. Then the DIVINITY keyword alphabet was applied to the output as the outer layer.

| Screened | Best IoC | Offsets found |
|---|---:|---|
| as is | 1.236 | wrong (5898, 11533, 127) |
| after undoing σ = kw:DIVINITY | 1.749 / 2.056 / 1.624 | exact (5000, 5997, 6994), m = 1, skip model |

## Results

| | Value |
|---|---|
| Decodes | 931,529,984 (21,171,136 per σ) |
| Best IoC | **1.3242** (aff:10 and aff:19, section 0.8, TaoLegge, offset 19) |
| Worst σ's best | 1.2693 |
| Threshold | 1.40 (pnotisdev's rule; random keys reach about 1.37 at 10¹⁰ decodes) |
| Attack 01's random null | 1.331 at 3.5 × 10⁸ decodes |

The top hit is the same section-0.8 Tao Te Ching window at offset 19 that topped attack 01, at the same IoC. An affine relabel x → a·x can be absorbed into the key multiplier and shift, so the affine settings partly repeat attack 01's all-multiplier search. The keyword alphabets and Atbash are the genuinely new part. Their best is 1.3229 (kw:DIVINE).

Every σ's best per section is in `out/lp2_all_sigmas.txt`.

## Not excluded

- Alphabets mixed by keywords outside the 17 tested, or by other keyword conventions (digraph runes kept, reversed fill order).
- Outer σ combined with RAND's digit streams. They were not run here, to save CPU.
- Outer σ combined with the extra key advance at word and line breaks (advsep), or with the coin model's variants beyond the two tested.
