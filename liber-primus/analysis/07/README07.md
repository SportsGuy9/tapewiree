# Reproducing Liber Primus 07

Use Python 3.11 or later with NumPy and SciPy. Run the commands from the folder containing the extracted files. With no arguments the scripts fetch the two public inputs linked in the report as needed. They check the normalized transcription and the training sequence against SHA-256 digests. No files are uploaded. A changed upstream transcription will cause a check to fail.

```sh
python lp7.py
python lp7_exact.py
python lp7_boundaries.py
python lp7_checks.py
python lp7_labels.py
python lp7_orbits.py
```

For local inputs, pass the path to runes-text.txt as the first argument to each command. The checks script accepts pages.json as its second argument. The raw scans and public inputs are linked in the report and are not bundled.

| Script | Saved output | Purpose |
|---|---|---|
| lp6.py | Imported by the others | Alphabet, layout, input checks and previous model helpers |
| lp7.py | results7.txt | Fits, scoring, conservative phrase bounds and word permutations |
| lp7_exact.py | exact7.txt | Exact probabilities from the word inventories, with exhaustive small tests |
| lp7_boundaries.py | boundaries07.txt | Exact length shuffles with exhaustive small tests |
| lp7_checks.py | checks07.txt | Suffix controls and simulation |
| lp7_labels.py | labels07.txt | Independent relabeling by section and sensitivity checks |
| lp7_orbits.py | orbits07.txt | Count compatible two-word pairs and test their relative labeling |

The simulated results use fixed random seeds. Floating point estimates can vary slightly with the installed numerical libraries. Exact enumeration assumes the observed word inventories. The comparison of sectionwise transformations assumes a uniform initial symbol for each section. All analyses are exploratory.
