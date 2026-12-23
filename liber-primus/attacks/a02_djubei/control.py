"""Positive and null controls for djubei.py Part B (the word-indexed periodic key screen).

LP2's exact layout (every section's word lengths) is refilled with English runes (the Legge Tao Te Ching,
transliterated by attacks/a01_texts) and enciphered with a random key K[section][w mod P][position], words
numbered from the section start. Variant 'skip' adds the anti-repeat rule at 81%: if a rune would repeat
the previous one, the next key value of the row is used. The screen must put the true P at or near the top;
the null (fresh random key per word) must not.

    python control.py <runes-text.txt> <texts_dir>
"""
import random
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / 'a01_texts'))
import djubei  # noqa: E402
from make_streams import words_to_runes  # noqa: E402

ABC = djubei.ABC


def plant(words, eng, P, skip, rng, null=False):
    out, j, prev = [], 0, None
    keys = {}
    for w in words:
        s = w['sec']
        n = w['gw'] - min(x['gw'] for x in words if x['sec'] == s) if 'secn' not in w else w['secn']
        row = keys.setdefault((s, n % P), [rng.randrange(29) for _ in range(40)]) if not null else \
            [rng.randrange(29) for _ in range(40)]
        cw, ptr = '', 0
        for _ in w['runes']:
            p = eng[j % len(eng)]
            j += 1
            c = (p + row[ptr]) % 29
            if skip and prev is not None and c == prev and rng.random() < 0.81:
                ptr += 1
                c = (p + row[ptr]) % 29
            ptr += 1
            cw += ABC[c]
            prev = c
        out.append(dict(w, runes=cw))
    return out


def screen_rank(words, P_true, maxP=400):
    keep = np.ones(len(words), bool)
    num = djubei.numberings(words)['section']
    res = []
    for P in range(2, maxP + 1):
        k, tot = djubei.pooled(words, num, P, keep, True)
        if tot >= 200:
            res.append((P, (k - 1 / 29) / np.sqrt((1 / 29) * (28 / 29) / tot)))
    res.sort(key=lambda r: -r[1])
    rank = next((i + 1 for i, r in enumerate(res) if r[0] == P_true), None)
    return rank, res[0], dict(res).get(P_true)


def main(path, texts):
    raw = open(path, encoding='utf-8').read().replace('\r', '').strip() + '\n'
    words = djubei.parse(raw)
    first = {}
    for w in words:
        first.setdefault(w['sec'], w['gw'])
        w['secn'] = w['gw'] - first[w['sec']]
    tao = (Path(texts) / 'tao.txt').read_text(encoding='utf-8')
    tao = tao[tao.find('*** START'):tao.find('*** END')].split('\n', 1)[1]
    eng = [x for w in words_to_runes(tao) for x in w]
    rng = random.Random(3301)
    print('control  P   skip  rank-of-true-P  z(true)  best')
    for P in (13, 56, 104, 182, 364):
        for skip in (False, True):
            rank, best, zt = screen_rank(plant(words, eng, P, skip, rng), P, maxP=max(400, P + 50))
            print(f'plant   {P:4d}  {str(skip):5}  {rank!s:>6}  {zt:+7.2f}   P={best[0]} z={best[1]:+.2f}')
    for t in range(3):
        rank, best, _ = screen_rank(plant(words, eng, 2, True, rng, null=True), 2)
        print(f'null    -     True   -       -        P={best[0]} z={best[1]:+.2f}')


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
