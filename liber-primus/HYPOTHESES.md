# How the solved pages were solved, and what that suggests for LP2

Sources: [Uncovering Cicada, "How the solved pages of the Liber Primus were solved"](https://uncovering-cicada.fandom.com/wiki/How_the_solved_pages_of_the_Liber_Primus_were_solved), the [CicadaSolvers wiki](https://www.cicadasolvers.com/wiki/liber-primus/) and LiberPrayground's solver, which reproduces every solved page here.

## The solved pages

| Page | Method | Where the key came from |
|---|---|---|
| A Warning | Atbash (x → 28 − x) | none |
| Welcome | Vigenère, key DIVINITY; some plaintext ᚠ left unenciphered and not consuming a key letter | a word the book itself uses ("The Loss of Divinity") |
| Some Wisdom | plaintext; states "THE PRIMES ARE SACRED / THE TOTIENT FUNCTION IS SACRED" | — |
| Koan 1 | Atbash, then shift +3 | none |
| The Loss of Divinity | plaintext; uses the word CIRCUMFERENCE | — |
| Koan 2 | Vigenère, key FIRFUMFERENFE (CIRCUMFERENCE with C → F); ᚠ skips | CIRCUMFERENCE, disguised: ᚠ = shift 0, so those key positions leave the rune unchanged |
| An Instruction | plaintext plus a number square | — |
| An End (LP2 page 56) | subtract φ(pₙ) = pₙ − 1 for the n-th prime; one ᚠ skip | "the primes / the totient function are sacred" |
| Parable (page 57) | plaintext | — |

Patterns:
1. **The difficulty escalates one step at a time:** plaintext → Atbash → Atbash + shift → Vigenère → Vigenère with a disguised key → a non-repeating number stream.
2. **Every key is announced in earlier plaintext:** DIVINITY, CIRCUMFERENCE, primes and the totient function.
3. **Each solved page uses its own method.**
4. **ᚠ is an interrupter:** some plaintext ᚠ are left as they are and do not advance the key.

## New check: doubled runes on the solved pages (this session)

| Text | Runes | Adjacent identical runes |
|---|---:|---:|
| A Warning (Atbash) | 184 | 2.73% |
| Koan 1 (Atbash + 3) | 780 | 1.80% |
| Welcome (Vigenère) | 515 | 3.11% |
| Koan 2 (Vigenère) | 319 | 2.83% |
| An End (φ of primes) | 89 | 3.41% |
| Loss of Divinity (plaintext) | 755 | 2.39% |
| **LP2, sections 1–8** | 12,956 | **0.66%** (0.52–1.08% per section) |
| random text | | 3.45% |

None of Cicada's documented methods suppresses doubled runes. LP2 has five times fewer, and the deficit is the same in all eight sections. At Welcome's 515 runes, LP2's rate would predict about 3 doublets; the page has 16.

## Hypotheses

**H1 · LP2 is one mechanism, not a page-by-page sequence like LP1.** The doublet deficit (and pnotisdev's lag-6 relation, positive in all eight sections) is uniform. *Consequence:* pooled statistics over all of LP2 are justified, and a method found for one section should open the others.

**H2 · LP2 is the next step of the escalation: a solved-page key and a number stream combined, inside an anti-doublet rule.** The last solved step was a non-repeating stream (φ of primes); the step before was a keyword. Combining the two layers is the obvious next step. The anti-doublet rule is the one feature LP1 never had. *Status:* single layers under the skip rule are excluded (pnotisdev's library, attacks 01 and 04 here). The two-layer combination is now tested and negative: pnotisdev's overnight layer2 runs (their 115 number streams × solved keys, 20 streams × 30 keywords, any period 2–14; their STATUS.md item 7 is out of date) and attack 05 here (the 44 text streams × solved keys and × any period 2–14). LP2 stays inside the matched-null range in both, while planted keys come back at +7 (see `attacks/a05_twolayer/FINDINGS.md`). Still open: keyword periods above 14, non-periodic inner keys, RAND streams, and other texts.

**H3 · The anti-doublet rule is LP2's version of the ᚠ interrupter.** In LP1 a rule exempted some runes from encryption without consuming key. In LP2 the encryptor appears to skip a key value whenever the output would double its predecessor (about 81% of the time). Both rules break the alignment between rune and key, which is why simple key searches fail without modelling them. *Status:* this is pnotisdev's skip/coin model, built into kscreen and used in every screen here. LP2 does not keep LP1's literal-ᚠ convention in the visible layer (458 ᚠ against 447 ± 21 expected).

**H4 · The key is announced somewhere in the solved plaintext, as in LP1.** Candidates are words and numbers from the solved pages that have not been used as keys yet. *Status:* pnotisdev's library already holds 801 solved-text keywords. Under the skip rule they are excluded as single additive keys, The three solved keys as H2's keyword layer are excluded under pnotisdev's number streams and attack 05's text streams. Of the rest, pnotisdev bigram-scored 30 against 20 streams. The periodic screens (pnotisdev's and attack 05's) cover any keyword of length 2–14, listed or not, under the streams they used. Longer keywords remain open.

**H5 · The key is disguised the way FIRFUMFERENFE was.** A real word with some letters swapped for ᚠ (shift 0) defeats dictionary search and leaves some runes unchanged. *Prediction:* a keyword search must allow ᚠ substitutions. *Status:* covered for periods 2–14 under the outer streams screened so far. The periodic screen finds any keyword of that length, disguised or not (attack 05 recovered a planted WISDOM → FISFOM). Not covered as a single-layer key over longer periods.

## What H1–H5 must also explain

Any solution has to reproduce LP2's fingerprint, which pnotisdev lists in STATUS.md:
- the doublet deficit
- the within-word lag-5 echo concentrated on ᛋ
- the lag-6 relation 24 − 2x
- the DJU BEI repeat
- a flat IoC at every lag
