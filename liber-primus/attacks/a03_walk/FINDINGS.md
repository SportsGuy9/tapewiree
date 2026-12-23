# Attack 03 · Evolving-alphabet walk

**Result: negative where the test has power.** A walk with one fixed permutation driving the alphabets is excluded when it covers all of LP2's words, and probably when it covers 75%. Below that the test cannot see it.

## The model

pnotisdev's registry calls the evolving-alphabet walk "the one family the fingerprint leaves standing, and no test has power for it". The gap they recorded: *"relations at lags d and d + 5 are powers of one permutation" is not checked.* This attack checks it.

Inside word w, at rune i, the ciphertext is c_i = π^phase(i)(A_w(p_i)). The rules:

- A_w is any alphabet, fresh for every word.
- π is one fixed permutation for the whole book.
- The phase steps once per rune, and once more whenever the 81% anti-repeat rule rejects a doublet.

When the plaintext repeats a letter d runes later inside a word, the ciphertext pair is (x, π^d(x)), and A_w cancels out. So the within-word pair tables at lags 1–6 must show excess pairs on the graphs of π, π², …, π⁶. The statistic is the total standardized excess over those graphs for the best π. It is found by simulated annealing over permutations (40 restarts × 200k steps).

If this model were behind LP2's signals:
- the lag-5 echo concentrated on ᛋ would mean ᛋ is a fixed point of π⁵
- the lag-6 relation 24 − 2x would be π⁶

## Controls

- **Null:** 200 English texts in LP2's exact word layout, enciphered with an additive running key and the same 81% skip rule. That is pnotisdev's best-fitting simple family. Best score: mean 139.4, sd 5.1, max 157.7.
- **Plants:** the same English, enciphered with the walk for a random π or a period-5 π (π⁵ = identity), on all words or a fraction of them. The other words get a running key.

| Plant | Words on the walk | z vs null | Mappings of π recovered |
|---|---:|---|---|
| random π | 100% | +20.8, +20.9, +26.3 | 26–29 of 29 |
| random π | 75% | +1.1, +4.1, +8.7 | 5–14 of 29 |
| random π | 60% | +1.5 to +2.0 | 5–10 |
| random π | 50% | +0.4 to +1.1 | 0–4 |
| period-5 π | 100% | +15.1 to +20.7 | 15–26 |
| period-5 π | 75% | +2.7 to +3.7 | 5–6 |
| period-5 π | 60% | +1.0 to +4.2 | 6–13 |
| period-5 π | 50% | −0.2 to +3.5 | 2–12 |

A separate check scored the true π directly, with no search, on 4 plants per fraction. Mean scores were 240 at 100%, 195 at 75%, 168 at 60% (minimum 159) and 132 at 50%. The strong search also lifts the null: its maximum is 157.7, against 146.5 for the weaker search. At 60% the true π is therefore only just above the noise ceiling.

**Seeded search** (`WALK_SEEDED=1`, `walk_seeded_result.txt`). The search also started from the lag-1 assignment (Hungarian algorithm), which alone gets 11–17 of 29 mappings right on 60% plants. It changed almost nothing: 60% plants still scored z +0.9 to +4.2, and LP2 scored z +0.9. **The limit at 60% is the statistic, not the search.** This corrects my earlier note, written before the null was rerun at the stronger setting.

## LP2

| Search | LP2 score | z vs null | Above null max? |
|---|---:|---:|---|
| 12 restarts × 60k steps, 200 nulls | 127.8 | −0.4 | no |
| 40 restarts × 200k steps, 200 nulls | 144.5 | +1.0 | no |
| same, plus starts from the lag-1 assignment | 144.5 | +0.9 | no |

The best-fitting π differs between the two searches, so it is noise.
- In the stronger search ᛋ falls in a 5-cycle and is therefore fixed by π⁵. A given rune lands in a cycle of length 1 or 5 about 7% of the time by chance, and the total score is at null level.
- π⁶ matches 24 − 2x on 0 of 29 runes.

## Not excluded

- Walks covering less than about 75% of words. At 60% the true π scores barely above the noise ceiling. Reweighting the lags would not help: on 60% plants each lag carries a similar share (true-graph residual sums +15 to +42, against 0 ± 5.4 for a fixed random graph). The ceiling comes from maximizing over all 29! permutations. Only an extra constraint, such as a crib or a fixed rune, would lower it.
- Walks where π changes, for example per section or per page.
- Walks whose phase does not step once per rune, such as clocked or length-dependent steps (aldegonde's length-clocked walk).
- pnotisdev's original version, with independent random alphabets per phase. It leaves no lag relation, so no keyless test can see it.

## Reproduce

```bash
WALK_ITERS=200000 WALK_RESTARTS=40 .venv/bin/python attacks/a03_walk/walk.py \
  repos/lp/krisyotam__cicada3301/liber-primus/runes-text.txt <texts_dir with tao.txt> 200
```
