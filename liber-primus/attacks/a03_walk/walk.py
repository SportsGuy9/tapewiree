"""Attack 03: evolving-alphabet walk, tested by its own prediction.

Model (a testable member of pnotisdev's 'walk-evolving' family, registry gap "relations at lags d and
d + 5 are powers of one permutation" not checked):

    inside word w, rune i:  c_i = pi^phase(i) ( A_w(p_i) )

A_w is any alphabet, fresh for every word; pi is ONE fixed permutation of the 29 runes; the phase starts
anywhere, steps by 1 per rune, and by 1 more when the anti-repeat rule (q = 0.81) rejects a doublet.
Whenever the plaintext repeats a letter d runes later inside a word, the ciphertext pair is (x, pi^d(x))
(or pi^(d+1) after a skip). A_w drops out, so within-word pair tables at lags 1..6 carry an excess on the
graphs of pi, pi^2, ..., pi^6. The statistic is the best total standardized excess over those graphs,
found by annealing over permutations.

Controls: plant = English in LP2's exact word layout under this model with a random pi; null = English
under an additive running key with the same anti-repeat rule (pnotisdev's best-fitting simple family).

    python walk.py <runes-text.txt> <texts_dir> [replicates]
"""
import random
import sys
from pathlib import Path

import numpy as np
from numba import njit

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / 'a02_djubei'))
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / 'a01_texts'))
import djubei  # noqa: E402
from make_streams import words_to_runes  # noqa: E402

import os
N, LAGS, Q = 29, 6, 0.81
ITERS, RESTARTS = int(os.environ.get('WALK_ITERS', 60000)), int(os.environ.get('WALK_RESTARTS', 12))
ABC = djubei.ABC


def residuals(words):
    """Standardized residuals R[d-1][x, y] of within-word pairs (c_i, c_{i+d}) against independence."""
    R = np.zeros((LAGS, N, N))
    for d in range(1, LAGS + 1):
        M = np.zeros((N, N))
        for w in words:
            for i in range(len(w) - d):
                M[w[i], w[i + d]] += 1
        E = np.outer(M.sum(1), M.sum(0)) / M.sum()
        R[d - 1] = (M - E) / np.sqrt(np.maximum(E, 1e-9))
    return R


@njit(cache=True)
def score(pi, R):
    s, cur = 0.0, np.arange(N)
    for d in range(R.shape[0]):
        cur = pi[cur]          # cur = pi^(d+1)
        for x in range(N):
            s += R[d, x, cur[x]]
    return s


@njit(cache=True)
def anneal_(R, seed, iters, restarts):
    np.random.seed(seed)
    best_s, best = -1e18, np.arange(N)
    for _ in range(restarts):
        pi = np.random.permutation(N)
        s = score(pi, R)
        for t in range(iters):
            T = 3.0 * (1 - t / iters) + 0.02
            a, b = np.random.randint(N), np.random.randint(N)
            pi[a], pi[b] = pi[b], pi[a]
            s2 = score(pi, R)
            if s2 >= s or np.random.random() < np.exp((s2 - s) / T):
                s = s2
                if s > best_s:
                    best_s, best = s, pi.copy()
            else:
                pi[a], pi[b] = pi[b], pi[a]
    return best_s, best


@njit(cache=True)
def polish(R, init, seed, iters, restarts, T0, kick):
    """Low-temperature annealing from init; each restart first applies `kick` random swaps (0 on the first)."""
    np.random.seed(seed)
    best_s, best = score(init, R), init.copy()
    for r in range(restarts):
        pi = init.copy()
        for _ in range(kick if r > 0 else 0):
            a, b = np.random.randint(N), np.random.randint(N)
            pi[a], pi[b] = pi[b], pi[a]
        s = score(pi, R)
        for t in range(iters):
            T = T0 * (1 - t / iters) + 0.02
            a, b = np.random.randint(N), np.random.randint(N)
            pi[a], pi[b] = pi[b], pi[a]
            s2 = score(pi, R)
            if s2 >= s or np.random.random() < np.exp((s2 - s) / T):
                s = s2
                if s > best_s:
                    best_s, best = s, pi.copy()
            else:
                pi[a], pi[b] = pi[b], pi[a]
    return best_s, best


SEEDED = os.environ.get('WALK_SEEDED', '0') == '1'


def anneal(R, seed):
    """Best permutation found. WALK_SEEDED=1 adds starts from the lag-1 assignment (Hungarian on R[0])."""
    best = anneal_(R, seed, ITERS, RESTARTS)
    if SEEDED:
        from scipy.optimize import linear_sum_assignment
        _, col = linear_sum_assignment(-R[0])
        cand = polish(R, col.astype(np.int64), seed + 1, ITERS, RESTARTS, 1.0, 4)
        if cand[0] > best[0]:
            best = cand
    return best


def encipher(layout, eng, rng, pi=None, frac=1.0):
    """English runes in LP2's word layout; pi given: the walk model, else an additive running key. Skip rule q."""
    out, j, prev = [], 0, -1
    pows = None
    if pi is not None:
        pows = [np.arange(N)]
        for _ in range(80):
            pows.append(pi[pows[-1]])
    for L in layout:
        walk = pi is not None and rng.random() < frac
        A = rng.permutation(N) if walk else None
        phase = int(rng.integers(N))
        w = []
        for _ in range(L):
            p = eng[j % len(eng)]
            j += 1
            for _try in range(8):
                c = int(pows[phase % 80][A[p]]) if walk else (p + int(rng.integers(N))) % N
                if c == prev and rng.random() < Q:
                    phase += 1
                    continue
                break
            phase += 1
            w.append(c)
            prev = c
        out.append(w)
    return out


def cycles(pi):
    seen, out = set(), []
    for x in range(N):
        if x not in seen:
            c, y = [], x
            while y not in seen:
                seen.add(y)
                c.append(y)
                y = int(pi[y])
            out.append(c)
    return sorted(out, key=len, reverse=True)


def main(path, texts, reps=20):
    raw = open(path, encoding='utf-8').read().replace('\r', '').strip() + '\n'
    lp2 = [[ABC.index(ch) for ch in w['runes']] for w in djubei.parse(raw)]
    layout = [len(w) for w in lp2]
    tao = (Path(texts) / 'tao.txt').read_text(encoding='utf-8')
    tao = tao[tao.find('*** START'):tao.find('*** END')].split('\n', 1)[1]
    eng = [x for w in words_to_runes(tao) for x in w]
    rng = np.random.default_rng(3301)

    null = []
    for r in range(reps):
        start = int(rng.integers(len(eng)))
        null.append(anneal(residuals(encipher(layout, eng[start:] + eng[:start], rng)), r)[0])
    null = np.array(null)
    print(f'null (running key, skip 0.81): best score mean {null.mean():.1f} sd {null.std():.1f} max {null.max():.1f}')

    def order5():
        # five 5-cycles and four fixed points: pi^5 = identity (period-5 alphabets inside a word)
        x = rng.permutation(N)
        pi = np.arange(N)
        for k in range(5):
            c = x[5 * k:5 * k + 5]
            pi[c] = np.roll(c, -1)
        return pi
    print('plant kind        frac  score   z vs null  pi recovered')
    for kind in ('random', 'order5'):
        for frac in (1.0, 0.75, 0.6, 0.5):
            for r in range(3):
                pi = rng.permutation(N) if kind == 'random' else order5()
                start = int(rng.integers(len(eng)))
                s, est = anneal(residuals(encipher(layout, eng[start:] + eng[:start], rng, pi, frac)), 100 + r)
                acc = int((est == pi).sum())
                print(f'plant {kind:<10} {frac:5.2f}  {s:6.1f}  {(s - null.mean()) / null.std():+8.1f}   {acc}/29')

    s, est = anneal(residuals(lp2), 7)
    z = (s - null.mean()) / null.std()
    print(f'\nLP2: best score {s:.1f}, z vs null {z:+.1f}, above null max: {s > null.max()}')
    print('fitted pi:', ' '.join(f'{ABC[x]}>{ABC[est[x]]}' for x in range(N)))
    print('cycles:', [''.join(ABC[x] for x in c) for c in cycles(est)])
    p5 = est.copy()
    for _ in range(4):
        p5 = est[p5]
    print('fixed points of pi^5:', ''.join(ABC[x] for x in range(N) if p5[x] == x) or 'none',
          '| S is', 'fixed' if p5[15] == 15 else 'not fixed')
    p6 = est[p5]
    agree = sum(int(p6[x]) == (24 - 2 * x) % N for x in range(N))
    print(f'pi^6 agrees with x -> 24 - 2x on {agree}/29 runes (chance about 1)')


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 20)
