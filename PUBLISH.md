# Reproduction and publication

The public repository is https://github.com/luiscnoguera/CEC-Three-Cubes.

Clone it, then run from the repository root (Python 3.10+):

```bash
git clone https://github.com/luiscnoguera/CEC-Three-Cubes.git
cd CEC-Three-Cubes
python -m unittest discover -s tests -v
python -m cec3c 3 2 --locate
python -m cec3c 3 2 --pair 2 1 --export-qasm examples/positive
python -m cec3c 6 2 --pair 2 1 --export-qasm examples/negative
```

Compile the paper with two runs of `pdflatex -interaction=nonstopmode -halt-on-error CEC_3C.tex` inside `paper/` (TeX Live, lmodern, xurl and standard AMS packages). The publication workflow regenerates the PDF, QASM examples and SHA-256 manifest. See README.md for optional IBM access. Do not commit API credentials. A hardware result is statistical, not an exact ideal decision or unbounded proof.
