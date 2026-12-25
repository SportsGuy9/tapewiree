"""Attack 05: two layers (hypothesis H2 in HYPOTHESES.md).

    inner: q = p + s * K[phi mod m]   (Vigenere with a solved-page key, as Welcome / Koan 2; optional literal F)
    outer: c = q + mult * S_j          (a running key from a text, under the anti-repeat skip / coin rule)

pnotisdev's work/layer2 engine already screened this with their 115 number streams as the outer layer (all
negative). New here: the outer layer is a stream from the texts Cicada pointed to (attack 01's texts.ksb, items 0-43:
Liber AL, the Rune Poem, Blake's MHH, the Tao), with
  A. the three solved-page keys (DIVINITY, FIRFUMFERENFE, CIRCUMFERENCE), English rune-bigram score, and
  B. ANY keyword of period 2-14 (column coincidences): this covers disguised keys such as FIRFUMFERENFE.
Controls: plants with the independent planter (plant_ref.py) on texts.ksb streams, recovered by the same screen;
null: matched random streams (34 x 20000 offsets ~ the 678k offsets of items 0-43).

Usage: python run.py <outdir> [threads]
"""
import os
import re
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
LP = os.path.dirname(os.path.dirname(HERE))
L2 = os.path.join(LP, "repos", "lp", "pnotisdev__cicada3301", "work", "layer2")
sys.path.insert(0, L2)
import plant_ref  # noqa: E402

BIN = os.path.join(L2, "target", "release", "layer2")
KSB = os.path.join(LP, "attacks", "a01_texts", "out", "texts.ksb")
SEG = "../kscreen/data/segments.txt"
OUT = os.path.abspath(sys.argv[1])
T = sys.argv[2] if len(sys.argv) > 2 else "4"
THRESH = 2.0


def rel(p):
    return os.path.relpath(p, L2)


FAM = "file:" + rel(KSB)
KW = {"DIVINITY": [23, 10, 1, 10, 9, 10, 16, 26],
      "FIRFUMFERENFE": [0, 10, 4, 0, 1, 19, 0, 18, 4, 18, 9, 0, 18],
      "CIRCUMFERENCE": [5, 10, 4, 5, 1, 19, 0, 18, 4, 18, 9, 5, 18]}
# (item, offset, mult, model, keyword, phase, isign, litf, atb)
PLANTS = [("LiberAL prefix sum primes", 5000, 1, 0, "DIVINITY", 3, 1, 1, 0),
          ("TaoLegge runes", 20000, 28, 1, "FIRFUMFERENFE", 0, 28, 0, 1),
          ("BlakeMHH word sum primes", 1000, 1, 1, "CIRCUMFERENCE", 5, 1, 0, 0)]
# a disguised keyword outside every list: WISDOM with W, D -> F (period 6), for the periodic screen
PERIODIC = ("RunePoem totient primes mod 29", 400, 1, 0, [0, 10, 15, 0, 3, 19], 2, 1, 0, 0)


def run(args):
    t = time.time()
    r = subprocess.run([BIN] + args, cwd=L2, capture_output=True, text=True)
    if r.returncode:
        raise RuntimeError(r.stderr)
    log(f"  [{time.time() - t:.0f} s] {(r.stdout + r.stderr).strip().splitlines()[-1]}")
    return r.stdout


def log(s):
    print(s, flush=True)
    with open(os.path.join(OUT, "run_log.txt"), "a", encoding="utf-8") as f:
        f.write(s + "\n")


def bests(tsv):
    out = {}
    for line in open(tsv, encoding="utf-8"):
        m = re.match(r"# window (\S+) best (\S+) item=(.*) offset=(\d+) mult=(\d+) model=(\d+) (.*)$", line)
        if m:
            out[m.group(1)] = (float(m.group(2)), m.group(3), int(m.group(4)), m.group(7))
    return out


def truths(p):
    return {m.group(1): int(m.group(2)) for m in (re.match(r"# truth (\S+) item=.* offset=(\d+) ", l) for l in open(p, encoding="utf-8")) if m}


def plant(path, item, off, mult, model, seed, kw, ph, isign, litf, atb):
    txt = plant_ref.plant(os.path.join(L2, "data", "plain.txt"), KSB, item, off, mult, model, 0.18, seed, kw, ph, isign, litf, atb)
    open(path, "w", newline="\n", encoding="utf-8").write(txt)


def verify(tsv, top, controls):
    r = subprocess.run([sys.executable, os.path.join(L2, "verify.py"), tsv, "--top", str(top), "--controls", str(controls)],
                       cwd=L2, capture_output=True, text=True)
    return r.stdout


def main():
    os.makedirs(OUT, exist_ok=True)
    kwf = os.path.join(OUT, "kw_solved.txt")
    open(kwf, "w", newline="\n").write("".join(f"{k} {' '.join(map(str, v))}\n" for k, v in KW.items()))
    ok = True
    log("== controls")
    for i, (item, off, mult, model, kw, ph, isign, litf, atb) in enumerate(PLANTS):
        p, tsv = os.path.join(OUT, f"plant{i}.txt"), os.path.join(OUT, f"plant{i}.tsv")
        plant(p, item, off, mult, model, 50 + i, KW[kw], ph, isign, litf, atb)
        run(["screen", rel(p), FAM, rel(tsv), "mode=bigram", f"kw={rel(kwf)}", f"only={item}",
             f"offs={max(0, off - 1500)}:{off + 3500}", f"threads={T}"])
        b = bests(tsv)
        for w, toff in truths(p).items():
            sc, bi, bo, inner = b[w]
            good = bi == item and abs(bo - toff) <= 2 and f"kw={kw} " in inner + " " and sc >= THRESH
            ok &= good
            log(f"{'PASS' if good else 'FAIL'}  plant {item!r} kw={kw} litf={litf} atb={atb} mult={mult} model={model} {w}: "
                f"best {sc:+.3f} at {bo} (truth {toff}) [{inner}]")
    item, off, mult, model, kwv, ph, isign, litf, atb = PERIODIC
    p, tsv = os.path.join(OUT, "plant_periodic.txt"), os.path.join(OUT, "plant_periodic.tsv")
    plant(p, item, off, mult, model, 77, kwv, ph, isign, litf, atb)
    run(["screen", rel(p), FAM, rel(tsv), "mode=periodic", f"only={item}", "ms=2:14", "litf=0", "offs=0:2533", f"threads={T}"])
    b, vr = bests(tsv), verify(tsv, 3, 10)
    for w, toff in truths(p).items():
        sc, bi, bo, inner = b[w]
        cand = any(l.startswith("CANDIDATE") and f" {w} " in f" {l} " and f"offset={bo}" in l for l in vr.splitlines())
        good = abs(bo - toff) <= 2 and cand
        ok &= good
        log(f"{'PASS' if good else 'FAIL'}  periodic plant (disguised WISDOM -> FISFOM, m=6) {w}: best z {sc:.2f} at {bo} "
            f"(truth {toff}) [{inner}]; keyword estimate + re-decode: {'candidate' if cand else 'not recovered'}")
    log("controls " + ("PASSED" if ok else "FAILED"))
    if not ok:
        sys.exit(1)

    log("== LP2 screens (texts.ksb items 0-43) and matched nulls (rand:34)")
    jobs = [("lp2_bigram_solved.tsv", FAM, ["mode=bigram", f"kw={rel(kwf)}", "items=0:44"]),
            ("lp2_periodic.tsv", FAM, ["mode=periodic", "ms=2:14", "litf=0", "items=0:44"]),
            ("null_bigram_solved.tsv", "rand:34:3301", ["mode=bigram", f"kw={rel(kwf)}"]),
            ("null_periodic.tsv", "rand:34:3301", ["mode=periodic", "ms=2:14", "litf=0"])]
    for name, fam, extra in jobs:
        tsv = os.path.join(OUT, name)
        run(["screen", SEG, fam, rel(tsv), *extra, f"threads={T}"])
        best = max(v[0] for v in bests(tsv).values())
        log(f"{name}: best {best:.4f}")
        if name.startswith("lp2"):
            vtxt = verify(tsv, 100 if "periodic" in name else 15, 10 if "periodic" in name else 20)
            open(tsv.replace(".tsv", "_verify.txt"), "w", encoding="utf-8").write(vtxt)
            log("  verify: " + (vtxt.strip().splitlines()[-1] if vtxt.strip() else "(no output)"))
    log("done")


if __name__ == "__main__":
    main()
