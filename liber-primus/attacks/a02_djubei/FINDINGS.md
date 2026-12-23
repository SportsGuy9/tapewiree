# Attack 02 · DJU BEI and word-indexed keys

**Result: negative, with a working control.** I found no key that restarts at a structural point or repeats by word number and could produce both copies of ᛞᛄᚢ ᛒᛖᛁ. For word-indexed periodic keys this extends the excluded range from pnotisdev's period 7 or less to about 180.

## Why this test

The two copies match on whole words and nowhere else. Word 1 is preceded by ᛒᚠ and followed by ᚫᚠ. Word 2 is preceded by ᚳᛠᛁᛗᚳᛉ and followed by a stop. If identical plaintext was enciphered identically, the key was in the same phase at both sites. A key indexed by **word number** would produce exactly this kind of word-aligned repeat. pnotisdev had excluded per-word periodic keys only up to period 7.

## Part A · Offsets from restart points

| Restart unit | Copy 1 (runes, words, slots) | Copy 2 | Equal? |
|---|---|---|---|
| section | 28, 5, 33 | 3310, 733, 4043 | no |
| page | 28, 5, 33 | 80, 15, 95 | no |
| paragraph (&) | 28, 5, 33 | 302, 64, 366 | no |
| sentence (.) | 9, 2, 11 | 293, 62, 355 | no |
| line | 9, 2, 11 | 6, 1, 7 | no |

A key that restarts at any of these units, with one key value per rune or per word, cannot align the two copies. The word-index gap is 728 = 2³·7·13 counted within sections and 1,432 = 2³·179 counted globally.

## Part B · Word-indexed periodic key

**Hypothesis.** The key value depends on (word number mod P, position in word). The test pools the runes in each such cell. Because IoC is shift-invariant, the true P gives a plaintext-like coincidence rate. The four DJU BEI words are left out, so any prediction is tested on the rest of the book.

**Positive control** (`control.py`). The test refills LP2's exact word layout with English runes and enciphers them with a random key of this form, both with and without the 81% skip-on-repeat rule.

| Planted P | Rank of true P | z without skip | z with skip |
|---:|---:|---:|---:|
| 13 | 1 | +61.5 | +54.7 |
| 56 | 1 | +28.5 | +25.1 |
| 104 | 1 | +19.3 | +17.4 |
| 182 | 1 | +15.6 | +13.1 |
| 364 | 1 | +4.2 | +3.4 (no power) |

**Null control.** A fresh random key per word gives a best z of +3.07 to +3.28 over all P.

**LP2** (`djubei_out.txt`):

| Numbering | Best z over all P | Periods predicted by the repeat, z |
|---|---|---|
| global word index | +3.02 (P = 212) | 2, 4, 8, 179, 358, 716: −1.0 to +0.4 |
| section word index | +2.57 (P = 417) | 2, 4, 7, 8, 13, 14, 26, 28, 52, 56, 91, 104, 182, 364: −1.6 to +0.9 |
| page, sentence | ≤ +1.4 | all ≤ +1.4 |
| line | — | no period fits (offsets 2 and 1 words) |

Every LP2 value is within the null range. The control shows that a key of this form with P ≤ ~180 would score z ≥ 13.

## What this does not exclude

- Periods of about 360 or more under section numbering (364, 728). Too few words share a cell for this test to detect them.
- Global-numbering periods 358 and 716 for the same reason. Global numbering was not planted separately, but it uses the same statistic over a similar number of cells.
- Keys whose position within a word is not the rune's position, for example a pointer shifted by an insertion or by the skip rule more than once per word.
- A key that is not periodic by word but happens to repeat at these two sites, such as a stream key at two equal points. pnotisdev's library test covered that case for distances of 5,700 to 6,500.
- A plaintext that differs at the two sites, with the repeat a coincidence. Your report puts that at 1 in 28 once the word shapes are fixed.

## Reproduce

```bash
python3 attacks/a02_djubei/djubei.py repos/lp/krisyotam__cicada3301/liber-primus/runes-text.txt
python3 attacks/a02_djubei/control.py repos/lp/krisyotam__cicada3301/liber-primus/runes-text.txt <texts_dir with tao.txt>
```
