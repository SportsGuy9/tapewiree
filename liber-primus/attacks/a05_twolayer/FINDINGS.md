# Attack 05 · Two layers: solved-page keyword + text running key (H2)

**Result: negative.** On both screens LP2 sits inside the range of matched random streams. Not one top hit survives re-decoding.

## Hypothesis

H2 in `../../HYPOTHESES.md`: LP2 is the next step of LP1's escalation, combining the two kinds of key LP1 used one at a time:

    inner: q = p + s·K[φ mod m]    keyword Vigenère as on Welcome / Koan 2 (optional literal-F skip, optional Atbash)
    outer: c = q + mult·S_j        running key from a stream, under the anti-repeat skip / coin rule

pnotisdev's `work/layer2` engine already screened this with their 115 number streams as the outer layer, and every result was negative (their STATUS.md item 7 is out of date: the overnight log shows all slices finished). What is new here is the outer layer: attack 01's 44 streams from the texts Cicada pointed to (Liber AL, the Rune Poem, Blake's *Marriage of Heaven and Hell*, the Tao Te Ching; runes, primes, totients, prefix and word sums, reversed and Atbash forms). About 678k offsets in total.

Two screens, both over the 8 LP2 sections in 300-rune windows, mult ∈ {1, 28}, both anti-repeat models:

- **A. Solved keys** (DIVINITY, FIRFUMFERENFE, CIRCUMFERENCE), every phase, sign, literal-F and Atbash setting, scored by English rune-bigram log-odds per rune (a true decode scores about +7, random about −15).
- **B. Any keyword of period 2–14**, by column coincidence z. This covers keys that are not on any list, including disguised ones like FIRFUMFERENFE.

The null is the same screen on 34 random streams of 20,000 offsets each (about the same number of offsets). Top hits are re-decoded over the whole window by `verify.py`. A pass needs a score ≥ 2.0 and ≥ the matched-null maximum + 5.

## Controls (all PASS)

The independent planter (`plant_ref.py`) put a stream into held-out English, and the same screen recovered it:

| Plant | Best (3 windows) | Offsets |
|---|---|---|
| LiberAL prefix sum primes · DIVINITY · literal F | +7.46 / +8.21 / +7.16 | exact (5000, 5997, 6994) |
| TaoLegge runes · FIRFUMFERENFE · mult 28 · Atbash | +7.43 / +8.21 / +7.16 | exact (20000, 20997, 21994) |
| BlakeMHH word sum primes · CIRCUMFERENCE · coin model | +7.43 / +8.21 / +7.16 | exact (1000, 1997, 2) |
| RunePoem totients · **WISDOM disguised as FISFOM** (on no list) · periodic screen | z 11.48 / 18.13 / 11.54 | exact (400, 527, 646); keyword estimated and re-decoded |

## Results

| Screen | Decodes | LP2 best | Null best | Verify |
|---|---:|---:|---:|---|
| A. solved keys, bigram | 5.76 B | **−3.907** | −4.153 | 0 of 15 pass |
| B. any period 2–14 | 275 M | **10.06** | 11.20 | 0 of 100 pass |

Per window (LP2 / null):

| Section | A. bigram | B. periodic z |
|---|---|---|
| 0.7 | −4.69 / −4.68 | 9.87 / 10.13 |
| 0.8 | −4.32 / −4.28 | 9.63 / 11.20 |
| 0.9 | −4.89 / −4.54 | 9.43 / 9.91 |
| 0.11 | −4.78 / −4.63 | 9.47 / 10.48 |
| 0.12 | −4.23 / −4.15 | 9.53 / 9.76 |
| 0.13 | −3.91 / −4.58 | 9.91 / 9.69 |
| 0.14 | −4.50 / −4.30 | 10.06 / 10.12 |
| 0.15 | −4.59 / −4.60 | 9.65 / 9.73 |

LP2 beats the null in 2 of 8 windows on A and 1 of 8 on B, which is what noise looks like. The overall A best (section 0.13, TaoLegge runes reversed at offset 25822, CIRCUMFERENCE, Atbash) re-decodes over the whole window to −7.49 per rune with IoC 1.06. That is far below the +2 pass line, about 11 points below what the planted keys reach.

The screens agree with pnotisdev's own layer2 runs on their number streams (best −4.08 against a random-stream best of −4.52; periodic z 10.6).

## What this excludes, and what it does not

Excluded, at the strength the controls show (a true key is found at +7, about 11 points above anything in LP2):
- a solved-page keyword as the inner layer under any running key from these 44 text streams, either anti-repeat model, mult 1 or 28, with or without literal F or Atbash;
- **any** periodic keyword of period 2–14 under the same outer streams. This includes disguised forms of keys that appear on no list.

Not tested:
- keyword periods above 14, and keys that are not periodic (autokey, progressive keys);
- RAND streams (texts.ksb items 44–49, about 3.6M offsets; about 5 more CPU hours at this rate);
- texts outside the four (e.g. the *Self-Reliance* / Agrippa / *Book of the Law* variants, or other Cicada-quoted works);
- an inner layer other than Vigenère (an affine map or a mixed alphabet) combined with a running key; attack 04 covers only the mixed alphabet around single streams;
- windows other than each section's first 300 runes (the screen assumes the key starts at a section start, as it did on every solved page);
- a different order of operations (a transposition before or after either layer).

## Files

- `run.py`: controls, both LP2 screens, matched nulls, verification. `python run.py <outdir> [threads]`, about 2.5 h on 4 cores. Needs pnotisdev's `work/layer2` built (`cargo build --release`) and attack 01's `texts.ksb`.
- `out/run_log.txt`: the full log. `out/*_summary.txt`: per-window bests of each screen (the full TSVs are about 200 kB each and are not committed). `out/*_verify.txt`: re-decodes of the top hits.
