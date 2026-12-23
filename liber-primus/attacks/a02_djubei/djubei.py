"""Attack 02: what does the DJU BEI repeat predict about the key, and does the rest of LP2 agree?

The two copies (section 6 words 6-7, section 8 words 734-735, one-based) match exactly on whole words and
nowhere else. If identical plaintext was enciphered identically, the key phase was the same at both sites.

Part A  offsets of each copy from every candidate restart point, in runes, words and slots.
Part B  word-indexed periodic key: runes sharing (word number mod P, position in word) were enciphered with
        the same key value. IoC is shift-invariant, so for the true P those cells pool to plaintext-like
        coincidence. The four DJU BEI words are excluded from the statistic (the prediction is tested on the
        rest of the book). P runs 2..1000 under several numberings; the distribution over all P is the null.

    python djubei.py <runes-text.txt>
Uses the user's lp6 conventions: '-' and '.' separate words; line, page and paragraph marks do not.
"""
import hashlib
import sys
from math import comb

import numpy as np

ABC = 'ᚠᚢᚦᚩᚱᚳᚷᚹᚻᚾᛁᛄᛇᛈᛉᛋᛏᛒᛖᛗᛚᛝᛟᛞᚪᚫᚣᛡᛠ'
SHA = '271264373da781b503aad5fee094e47cbfb937d7882c7898ea9c456b75f9ab3c'
REP = ['ᛞᛄᚢ', 'ᛒᛖᛁ']


def parse(raw):
    """Words of the eight unsolved sections, each with its runes and the restart counters in force at its start."""
    words = []
    gw = 0
    for s, sec in enumerate(raw.split('$')[:8]):
        cnt = dict(page=0, para=0, sent=0, line=0)
        since = dict(section=[0, 0, 0], page=[0, 0, 0], para=[0, 0, 0], sent=[0, 0, 0], line=[0, 0, 0])
        cur, start = '', None

        def close():
            nonlocal cur, start, gw
            if cur:
                words.append(dict(sec=s, runes=cur, gw=gw, at=start))
                gw += 1
                for k in since:
                    since[k][0] += len(cur)
                    since[k][1] += 1
                    since[k][2] += len(cur) + 1
            cur, start = '', None

        for ch in sec:
            if ch in ABC:
                if start is None:
                    start = {k: tuple(v) for k, v in since.items()}
                cur += ch
            elif ch in '-.':
                close()
                if ch == '.':
                    since['sent'] = [0, 0, 0]
            elif ch == '%':
                since['page'] = [0, 0, 0]
            elif ch == '&':
                since['para'] = [0, 0, 0]
            elif ch == '\n':
                since['line'] = [0, 0, 0]
        close()
    return words


def sites(words):
    out = []
    for i in range(len(words) - 1):
        if words[i]['runes'] == REP[0] and words[i + 1]['runes'] == REP[1]:
            out.append(i)
    return out


def part_a(words, st):
    print('Part A: offset of each copy from the last restart point (runes, words, slots)')
    print(f"{'restart unit':<14}" + ''.join(f"{'copy ' + str(j + 1):>22}" for j in range(len(st))) + '   equal?')
    for unit in ['section', 'page', 'para', 'sent', 'line']:
        vals = [words[i]['at'][unit] for i in st]
        eq = [k for k, name in enumerate(['runes', 'words', 'slots']) if len({v[k] for v in vals}) == 1]
        flag = ', '.join(['runes', 'words', 'slots'][k] for k in eq) or '-'
        print(f'{unit:<14}' + ''.join(f'{str(v):>22}' for v in vals) + f'   {flag}')
    g = [words[i]['gw'] for i in st]
    w_sec = [g[j] - min(w['gw'] for w in words if w['sec'] == words[st[j]]['sec']) for j in range(len(st))]
    print(f'global word index {g}, difference {g[1] - g[0]}; section word index {w_sec}, difference {w_sec[1] - w_sec[0]}')
    return dict(glob=g[1] - g[0], sec=w_sec[1] - w_sec[0])


def numberings(words):
    """Word numbers under each scheme (same order as words)."""
    sec_first = {}
    for w in words:
        sec_first.setdefault(w['sec'], w['gw'])
    return {
        'global': np.array([w['gw'] for w in words]),
        'section': np.array([w['gw'] - sec_first[w['sec']] for w in words]),
        'page': np.array([w['at']['page'][1] for w in words]),
        'sentence': np.array([w['at']['sent'][1] for w in words]),
        'line': np.array([w['at']['line'][1] for w in words]),
    }


def pooled(words, num, P, keep, by_section):
    """Coincidence rate pooled over cells (section?, word number mod P, position in word)."""
    key = {}
    for i, w in enumerate(words):
        if not keep[i]:
            continue
        r = num[i] % P
        for pos, ch in enumerate(w['runes']):
            c = (w['sec'] if by_section else 0, r, pos)
            key.setdefault(c, np.zeros(29, int))[ABC.index(ch)] += 1
    same = tot = 0
    for h in key.values():
        n = h.sum()
        same += sum(comb(int(x), 2) for x in h)
        tot += comb(int(n), 2)
    return same / tot if tot else float('nan'), tot


def part_b(words, st, diffs, maxP=1000):
    keep = np.ones(len(words), bool)
    for i in st:
        keep[i] = keep[i + 1] = False
    nums = numberings(words)
    print('\nPart B: word-indexed periodic key, pooled coincidence rate (random 1/29 = 0.0345; English runes ~0.06)')
    print('DJU BEI excluded. z uses the binomial sd; rank is among all P = 2..%d in the same scheme.' % maxP)
    rows = []
    for name, num in nums.items():
        by_sec = name != 'global'
        if name in ('global', 'section'):
            d = diffs['glob'] if name == 'global' else diffs['sec']
            pred = {P for P in range(2, maxP + 1) if d % P == 0}
        else:
            a, b = (num[i] for i in st)
            pred = {P for P in range(2, maxP + 1) if (a - b) % P == 0}
        res = []
        for P in range(2, maxP + 1):
            k, tot = pooled(words, num, P, keep, by_sec)
            if tot < 200:  # too few pairs left in the cells for a rate (large P under a short numbering)
                continue
            z = (k - 1 / 29) / np.sqrt((1 / 29) * (28 / 29) / tot)
            res.append((P, k, tot, z))
        byP = {r[0]: r for r in res}
        zs = np.array([r[3] for r in res])
        order = np.argsort(-zs)
        rank = {res[j][0]: n + 1 for n, j in enumerate(order)}
        top = [res[j] for j in order[:5]]
        print(f'\n[{name}] {len(res)} periods with >= 200 pairs; z: mean {zs.mean():+.2f}, sd {zs.std():.2f}, max {zs.max():+.2f} at P={res[order[0]][0]}')
        print('  top 5:', ', '.join(f'P={P} k={k:.4f} z={z:+.2f}' for P, k, _, z in top))
        pr = sorted(P for P in pred if P in byP)
        if pr:
            print(f'  {len(pr)} periods the repeat predicts:', ', '.join(
                f'P={P} z={byP[P][3]:+.2f} (rank {rank[P]})' for P in pr[:16]) + (' ...' if len(pr) > 16 else ''))
        else:
            print('  no period fits: the copies have different offsets and no P >= 2 divides the difference')
        rows.append((name, zs.max(), res[order[0]][0], [(P, byP[P][3], rank[P]) for P in pr]))
    return rows


def main(path):
    raw = open(path, encoding='utf-8').read().replace('\r', '').strip() + '\n'
    assert hashlib.sha256(raw.encode()).hexdigest() == SHA, 'transcription changed'
    words = parse(raw)
    assert sum(len(w['runes']) for w in words) == 12956, sum(len(w['runes']) for w in words)
    st = sites(words)
    assert len(st) == 2, st
    diffs = part_a(words, st)
    part_b(words, st, diffs)


if __name__ == '__main__':
    main(sys.argv[1])
