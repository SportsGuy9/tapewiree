#!/usr/bin/env bash
# Rebuild the Liber Primus workspace in a fresh container: clones, Python venv, system tools.
# Clones are shallow and gitignored (about 13 GB in total; mortlach's crib assist alone is 5 GB).
set -u
cd "$(dirname "$0")"
mkdir -p repos/lp repos/tools
grep -v '^#' repos.txt | while read -r dir repo; do
  [ -z "$repo" ] && continue
  dest="repos/$dir/${repo//\//__}"
  [ -d "$dest" ] || git clone -q --depth 1 "https://github.com/$repo.git" "$dest" || echo "clone failed: $repo"
done
[ -d .venv ] || python3 -m venv .venv
.venv/bin/pip install -q --upgrade pip
.venv/bin/pip install -q numpy scipy sympy pandas matplotlib numba gmpy2 mpmath pycryptodome cryptography \
  z3-solver pycipher secretpy nltk pyenchant python-Levenshtein tqdm jupyterlab pillow opencv-python-headless \
  pytesseract networkx scikit-learn PyMuPDF pgpy pytest psutil requests factordb-pycli
.venv/bin/pip install -q -e repos/lp/Taiiwo__cicada
if command -v apt-get >/dev/null; then
  apt-get update -qq && DEBIAN_FRONTEND=noninteractive apt-get install -y -qq john hashcat steghide outguess \
    exiftool binwalk foremost tesseract-ocr libenchant-2-2 hunspell-en-us gnupg pari-gp xxd
fi
echo "done. activate with: source $(pwd)/.venv/bin/activate"
