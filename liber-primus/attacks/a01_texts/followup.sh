#!/usr/bin/env bash
# Attack 01 follow-up: summarize screens, verify top hits over their whole section, run the advsep variants.
set -u
HERE="$(cd "$(dirname "$0")" && pwd)"
KS="$HERE/../../repos/lp/pnotisdev__cicada3301/work/kscreen"
K="$KS/target/release/kscreen"
OUT="$HERE/out"
F="file:$OUT/texts.ksb"
cd "$KS"

best() { grep '^# best' "$1" | head -1; grep '^# window' "$1"; }
for t in lp2_texts lp2_rand null; do echo "== $t"; best "$OUT/$t.tsv"; done

# advsep: one extra key value per word boundary (1), plus one per line/page break (2). Text streams only.
for a in 1 2; do
  [ -f "$OUT/lp2_texts_advsep$a.tsv" ] || "$K" screen data/segments.txt "$F" "$OUT/lp2_texts_advsep$a.tsv" \
    items=0:44 mults=1,28 advsep=$a threads=4 2>&1 | grep -v '%' | tail -1
  echo "== advsep=$a"; best "$OUT/lp2_texts_advsep$a.tsv"
done
