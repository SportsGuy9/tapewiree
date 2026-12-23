# Liber Primus 07 · The two words at the end

**I would follow the repeat on pages 27 and 55.** I found little support for a reset at rune 3,301. The last two words are a stronger lead because both copies have the same printed word divisions. The available evidence does not establish a translation, a key or an intentional signal.

## What the pages show

In the unsolved part of LP2 the last two words are **ᛞᛄᚢ ᛒᛖᛁ**. The conventional labels are **DJU BEI**. I checked both against the scans. The first is inside a line of text. The second ends the section.

| LP2 page | Line | Section | Start in section | Word numbers | Immediate surroundings |
|---|---:|---:|---:|---:|---|
| [27](https://github.com/Wulfic/Cicada3301-Liber_Primus/blob/main/pages/page_44/images/44.jpg) | 2 | 6 | 29 | 6–7 | ᛒᚠ **ᛞᛄᚢ ᛒᛖᛁ** ᚫᚠ |
| [55](https://github.com/Wulfic/Cicada3301-Liber_Primus/blob/main/pages/page_72/images/72.jpg) | 4 | 8 | 3,311 | 734–735 | ᚳᛠᛁᛗᚳᛉ **ᛞᛄᚢ ᛒᛖᛁ** followed by a stop |

I counted 12,956 runes in eight sections, including headings. I used one-based positions within each section, counted only runes and joined words split over lines. The image archive numbers are 17 higher than LP2 page numbers.

- Among 12,916 six-rune windows there is exactly one sequence that appears twice, ignoring separators but staying inside sections.
- Among 2,888 adjacent whole-word pairs exactly one pair occurs twice. Each of its component words occurs only in these two places.
- Both searches identify the same six runes. These are two descriptions of one event.

[Earlier research by pnotisdev, including work credited to Mike of CicadaSolvers](https://github.com/pnotisdev/cicada3301/blob/main/STATUS.md) already documents this repeat. That source reports 2,887 pairs. My count is the sum of the eight section word counts minus eight, with adjacency allowed across internal stops. The one-pair difference in the totals remains unresolved. The calculations below use the [specified transcription](https://raw.githubusercontent.com/krisyotam/cicada3301/main/liber-primus/runes-text.txt) throughout.

## How surprising is the match?

The answer depends on what we keep fixed. Each row tests a different question. The tests use the same evidence and their probabilities cannot be multiplied.

| What stays fixed | What changes | Event counted | Exact probability, rounded |
|---|---|---|---:|
| Words in each section and length at every position | Exchange equal-length words within each section | Any repeated adjacent word pair totaling at least six runes | 0.00313% · 1 in 31,953 |
| Words in each section | Shuffle each section freely | Same event | 0.00350% · 1 in 28,578 |
| All runes, section ends and word lengths in each section | Shuffle the order of lengths | The known two sites split into matching patterns of two or more complete words | 0.1273% · 1 in 786 |
| All runes, section ends, full stops and lengths between stops | Shuffle lengths only between consecutive stops | Same alignment event | 0.1441% · 1 in 694 |
| All word divisions, local repeats and the six-slot equation | Relabel each section independently under a symmetry of the local model | Any repeated adjacent word pair totaling at least six runes | 3.5714% · 1 in 28 |

**Why the first number is small.** Only 15 distinct three-rune words repeat, and no longer word repeats. A qualifying pair therefore has to be two three-rune words. Of 183 places with the right lengths, only ten ways of selecting labeled copies from the section inventories could give a duplicate. I counted their possible placements by inclusion–exclusion, checking overlaps and mutually incompatible arrangements. The test allows any location, including interior positions. It does not require the ending.

**Why the middle tests matter.** They condition on the six-rune repeat already existing and keep the last boundary exactly where it is. Each possible division of six runes has a calculable probability. For the earlier copy, the preceding lengths must sum to 28 from the section start or nine from the previous full stop. For the later copy the sequence must end with the chosen pattern. The code counts these possibilities using exact fractions. Including a single complete six-rune word as a match gives 0.2605% with section ends fixed, consistent with the earlier community estimate.

**Why the last number is larger.** The last test already preserves almost everything about the shapes of the words. With the 29 runes numbered 0 through 28, replace every label x in a section by 8 + a(x − 8) modulo 29. Here a can be any of 1 through 28. The map preserves equalities and the rule y = 24 − 2x modulo 29 because 8 is its fixed point. It also preserves the likelihood of all five models below. The code verifies that invariance directly.

Among 2,489 consecutive pairs totaling six or more runes, only the two known copies can be made identical by such relabeling. Once we condition on that compatibility, exactly one of 28 relative labelings gives equality. This test asks how much information remains in the labels after preserving the unusual shapes. It assumes independent section labelings, which a shared alphabet or key might violate.

These checks were chosen after seeing the repeat. None measures the odds of deliberate placement. A repeated six-rune string somewhere is a wider event than a repeated two-word phrase. The numbers also do not account for every other curiosity explored in the book.

## Does anything start at 3,301?

The closing words of section eight are **ᛖᛋᛇᚦᚦᛖᛋ ᚦᛟ ᚳᛠᛁᛗᚳᛉ ᛞᛄᚢ ᛒᛖᛁ**.

| Position | Reading |
|---|---|
| 3,296–3,297 | ᛖᛋ starts a seven-rune word |
| 3,301–3,302 | ᛖᛋ closes the same word |
| 3,303–3,316 | Four complete words remain |

Cutting immediately after 3,301 leaves 15 runes and separates ᛖ from ᛋ. The first printed gap follows 3,302. The 3,301 alignment depends on counting from page 40, including headings and omitting the number grid.

I trained a next-rune frequency table on 1,370 verified plaintext runes in four LP1 passages from the [comparison data](https://raw.githubusercontent.com/RiskAverseTech/cicada-ioc/main/data/processed/pages.json). I added half a count to every transition. The comparisons use all earlier same-length windows of section eight that share no runes with the ending. They overlap each other, so the percentages describe rank.

| Cut after | Suffix length | Earlier windows scoring at least as well directly | Earlier windows scoring at least as well after each gets its best shift or reflection |
|---|---:|---:|---:|
| 3,300 | 16 | 36.3% | 75.0% |
| 3,301 | 15 | 56.6% | 73.1% |
| 3,302 | 14 | 58.1% | 78.5% |

The second comparison tries all 29 shifts in both alphabet directions for every window. As a positive control, 145 of 152 fifteen-rune plaintext windows from solved LP2 pages 56–57 beat the 95th percentile of the direct comparison. The test can recognize many short passages of this style. It cannot exclude other encodings.

A second check used the local copying model fitted to sections one through seven. Carrying the history over 3,301 gains 1.41 bits over resetting it. The first rune alone contributes 1.43 bits because it completes the repeated pair. Moving the cut one place to the printed gap reduces the advantage to 0.014 bits. The apparent change is concentrated in one symbol.

## How much does short copying explain?

The baseline starts with a uniform provisional rune. It sometimes redirects an immediate duplicate toward the six-slot target above, or to a random different rune. A word gap counts as one slot. The target is used on redirection inside a word, sometimes across one gap, and never across two. The new variants can copy a rune five places back in the same word. A copy can start during redirection or independently. In the run variants, a true copy can trigger another. The likelihood sums over possible hidden copy states.

Each section was scored using parameters fitted on the other seven. The model families were chosen during exploration of this same book. These comparisons test prediction within the book and do not constitute independent validation.

| Copy option | Gain over baseline across 12,948 predicted runes |
|---|---:|
| Only during redirection, single symbol | 5.31 bits |
| Only during redirection, with continuation | 9.32 bits |
| Independent start, single symbol | 7.70 bits |
| Independent start, with continuation | 11.00 bits |

The strongest version gains just 0.00085 bits per rune. Its full-data fit starts a copy at 1.27% of eligible locations and continues with probability 27.45%. The following are averages over 3,000 simulated books per fitted model with the printed word lengths.

| Count | Observed | Baseline | Copy on redirection with continuation | Independent copy with continuation |
|---|---:|---:|---:|---:|
| Immediate duplicates | 86 | 87.0 | 85.6 | 87.5 |
| Within-word six-slot hits | 80 | 79.2 | 68.1 | 78.7 |
| Five-place matches | 104 | 72.8 | 95.7 | 103.5 |
| Consecutive five-place matches | 9 | 1.6 | 7.2 | 8.1 |
| Five-place matches of ᛋ | 11 | 2.6 | 3.3 | 3.6 |

All five fitted models make a longer repeated phrase unusual. With parameters and layout fixed, the probability of any identical span of at least two complete words and at least six runes, with matching word lengths, is at most **0.00756%** in each. For each start the code takes the shortest qualifying whole-word prefix. It compares only identical length patterns, giving 75,427 comparisons. For each, it multiplies upper bounds on the conditional chance of the required next rune at every later position. Summing gives a conservative upper bound even if windows overlap. This is a check of those five specific models. Other mechanisms could make phrase repeats far more common.

## Is ᛋ special?

The rune ᛋ returns five places later in the same word **11 times in 74 opportunities**. Other runes together return 93 times in 2,031. The apparent excess depends heavily on section eight.

- In sections one through seven, ᛋ and ᛈ tie for first with six matches in 55 opportunities each. In section eight, ᛋ has five in 19 and ᛈ has one in 13.
- Among 3,000 simulations of the independent copy model, only two reach 11 for ᛋ specifically. Allow any of the 29 runes to stand out and 107 simulations reach 11.
- In 200,000 independent section relabelings under the symmetry above, 6.16% produce some rune with at least 11 matches. Using the highest match rate gives 5.33%. Dropping each rune’s strongest section before comparing counts gives 33.99%.

The local copying model explains much of the short repetition. The choice of ᛋ as a special marker is fragile. A stronger next test for a proposed key would be to derive it without the two six-rune spans and predict both locations and their neighboring words before inspecting the result. No candidate here passes that standard.
