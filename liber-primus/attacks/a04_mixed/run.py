"""Attack 04: outer mixed alphabet around an additive key, with attack 01's text streams.

    c_i = sigma(p_i + m * k_{j_i} + b)   (mod 29)

pnotisdev STATUS left-item 1, run there with their library only. Their front-end (work/kscreen/relabel_export.py)
undoes sigma on the ciphertext windows; the ordinary kscreen screen then sees p + m*k. Sigmas: Atbash, the 17
Cicada keywords of their run, affine multipliers a = 2..27 (44 distinct settings, as in their gate).

    python run.py control     # plant under kw:DIVINITY, check recovery only after relabelling
    python run.py screen      # all sigmas x the 44 text streams, 8 LP2 sections, m = 1, 28
"""
import os
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
KS = HERE.parent.parent / 'repos' / 'lp' / 'pnotisdev__cicada3301' / 'work' / 'kscreen'
sys.path.insert(0, str(KS))
import relabel_export as rx  # noqa: E402

BIN = str(KS / 'target' / 'release' / 'kscreen')
FAM = 'file:' + str(HERE.parent / 'a01_texts' / 'out' / 'texts.ksb')
OUT = Path(os.environ.get('A04_OUT', HERE / 'out'))
KEYWORDS = ['DIVINITY', 'FIRFUMFERENFE', 'CIRCUMFERENCE', 'INSTAR', 'PRIMES', 'CICADA', 'LIBERPRIMUS', 'WELCOME',
            'KOAN', 'INTUS', 'PILGRIM', 'WISDOM', 'TRUTH', 'SACRED', 'DIVINE', 'EMERGE', 'SELF']
SIGMAS = ['atbash'] + [f'kw:{k}' for k in KEYWORDS] + [f'aff:{a}' for a in range(2, 28)]
THREADS = os.environ.get('THREADS', '3')


def screen(windows, tsv, extra=()):
    subprocess.run([BIN, 'screen', str(windows), FAM, str(tsv), 'mults=1,28', f'threads={THREADS}', *extra],
                   cwd=KS, check=True, capture_output=True)
    return [l for l in open(tsv, encoding='utf-8') if l.startswith('# best') or l.startswith('# window')]


def control():
    OUT.mkdir(exist_ok=True)
    item, off = 'LiberAL prefix sum primes', '5000'
    plain = KS.parent / 'phpmt' / 'data' / 'english.txt'
    p = OUT / 'ctl_plant.txt'
    subprocess.run([BIN, 'plant', str(plain), FAM, item, off, '1', '0', '0.18', '21', '1', str(p)], cwd=KS, check=True,
                   capture_output=True)
    clean = OUT / 'ctl_plant_clean.txt'   # drop the '#' truth lines: the relabeller accepts W/R/L/B lines only
    clean.write_text(''.join(l for l in open(p, encoding='utf-8') if not l.startswith('#')), encoding='utf-8')
    p = clean
    sigma = rx.parse_sigma('kw:DIVINITY')
    fwd = OUT / 'ctl_outer.txt'
    rx.relabel_windows_file(str(p), rx.sigma_inverse(sigma), str(fwd))   # applies sigma itself (outer layer)
    back = OUT / 'ctl_relabelled.txt'
    rx.relabel_windows_file(str(fwd), sigma, str(back))                  # the front-end: undo sigma
    raw = screen(fwd, OUT / 'ctl_raw.tsv', [f'only={item}'])
    rel = screen(back, OUT / 'ctl_rel.tsv', [f'only={item}'])
    print('outer kw:DIVINITY, screened as is:\n  ' + '  '.join(raw))
    print('after relabelling with kw:DIVINITY:\n  ' + '  '.join(rel))


def run_screen():
    OUT.mkdir(exist_ok=True)
    with open(OUT / 'summary.txt', 'a', encoding='utf-8') as log:
        for spec in SIGMAS:
            name = rx.sigma_name(spec)
            tsv = OUT / f'lp2_{name}.tsv'
            if tsv.exists():
                continue
            win = OUT / f'seg_{name}.txt'
            rx.relabel_windows_file(str(KS / 'data' / 'segments.txt'), rx.parse_sigma(spec), str(win))
            best = screen(win, tsv, ['items=0:44'])
            win.unlink()
            line = f'{spec:<20} {best[0].strip()}  | ' + ' '.join(b.split()[3] for b in best[1:])
            print(line, flush=True)
            log.write(line + '\n')


if __name__ == '__main__':
    {'control': control, 'screen': run_screen}[sys.argv[1]]()
