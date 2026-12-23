# Liber Primus workspace

A workspace for working on the unsolved Liber Primus pages (LP2 pages 0–55). It holds about 30 community repos, general cryptanalysis tools and a Python environment. Your Liber Primus 07 report and scripts are in `analysis/07`.

## Getting started

```bash
cd liber-primus && ./setup.sh          # in a fresh container: clones the repos, builds .venv, installs apt tools
source .venv/bin/activate
```

The clones in `repos/` and the `.venv` folder are gitignored. Only `repos.txt` and `setup.sh` are committed, so `setup.sh` recreates the workspace.

## Rune transcriptions (start here)

| File | Notes |
|---|---|
| `repos/lp/krisyotam__cicada3301/liber-primus/runes-text.txt` | The transcription your LP07 scripts check by SHA-256 |
| `repos/lp/Wulfic__Cicada3301-Liber_Primus/data/canonical/liber_primus_master.txt` | Canonical master, with keys, translation and an index alongside. Page scans are in `pages/page_NN/images/` (scan number = LP2 page + 17) |
| `repos/lp/RiskAverseTech__cicada-ioc/data/raw/lps__unsolved.txt` | Unsolved section only. `data/processed/pages.json` is your LP1 training set |
| `repos/lp/Taiiwo__cicada/cicada/liber_primus.txt` | Bundled with the `cicada` Python library (installed in the venv) |

## Liber Primus repositories (`repos/lp/`)

| Repo | What it is useful for |
|---|---|
| relikd/LiberPrayground | Solver playground. `PYTHONPATH=. python solver.py -s` reprints every solved page. Includes Vigenère/affine breakers, totient sequences, interrupt detection and an OEIS checker |
| pnotisdev/cicada3301 | The STATUS.md cited in your report. Large set of tested hypotheses, plus Rust walkers in `work/` |
| Dukotah/cicada3301 | "Verifiable source of truth" corpus for the 12,956 unsolved runes, with many fetched sources |
| RiskAverseTech/cicada-ioc | Pre-registered tests and planted controls. Your LP1 comparison data comes from here |
| krisyotam/cicada3301 | Largest archive (2.8 GB): puzzles, solver tools, documentation |
| Wulfic/Cicada3301-Liber_Primus | Page scans and canonical text |
| mortlach/Liber-Primus-Crib-Assist | Qt/C++ crib-dragging tool (5 GB with data) |
| localavaster/cadrypt, rtkd/idkfa, Taiiwo/cicada, cicada-solvers/cicada-library | Solver tools and libraries |
| cicada-solvers/GematriaPrimusTool, lipeeeee/gematria, LiberPrimus/GematriaTranslator | Gematria Primus translators |
| cijhho123/cicada3301, scream314/cicada3301, iBotPeaches/cicada_3301 | Original puzzle files from 2012–2014, logs and tools (iBotPeaches has wordlists) |
| cicada-solvers/isitcicada | Checks PGP signatures against Cicada's key |
| dude123124144/Liber-Primus-Runes-OCR | OCR for rune images |
| others in `repos.txt` | Independent research logs (ZzNible, Kadantte, TheronEagle, IlliaCode, FlareZ123, open-liber-primus) |

## General cryptanalysis tools (`repos/tools/`)

| Tool | Status |
|---|---|
| RsaCtfTool | Requirements are installed in the venv |
| pycipher, secretpy | Installed in the venv. Classical ciphers |
| jvdsn/crypto-attacks, Crypton, featherduster | Cloned as source and references |
| CyberChef | Source only. It needs `npm install && npx grunt prod` to build |
| john, hashcat | Installed system-wide through apt. The repos are cloned for reference |
| Ares (Rust successor to Ciphey) | **Build fails**: the `candle-core` dependency does not compile with this container's Rust toolchain |
| Ciphey (Python) | Cloned only. It needs Python 3.8 or 3.9, and the venv uses 3.13 |

**System tools installed via apt:** steghide, outguess (used in the original Cicada puzzles), exiftool, binwalk, foremost, tesseract, gpg, PARI/GP (`gp`), xxd.

**Python venv:** numpy, scipy, sympy, mpmath, gmpy2, numba, pandas, scikit-learn, z3-solver, pycryptodome, cryptography, pgpy, nltk, pyenchant, opencv, pytesseract, PyMuPDF, networkx, jupyterlab.

## Web references

- CicadaSolvers wiki: https://www.cicadasolvers.com/wiki/liber-primus/ (one page per LP2 page, 0.jpg–57.jpg. 56 and 57 are solved)
- Uncovering Cicada wiki: https://uncovering-cicada.fandom.com/wiki/Liber_Primus (includes "How the solved pages were solved")
- pnotisdev STATUS: https://github.com/pnotisdev/cicada3301/blob/main/STATUS.md
- r/cicada: https://www.reddit.com/r/cicada/

## Known solved methods (for building positive controls)

Atbash and shifted Atbash. Vigenère with keys DIVINITY, FIRFUMFERENFE and CIRCUMFERENCE, with ᚠ as an interrupt. Direct translation. For pages 56–57, a shift by φ(prime(n)), where n is the rune index, also with ᚠ interrupts. The "Gematria Primus" maps 29 runes to the first 29 primes.
