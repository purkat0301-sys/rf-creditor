# How rf-creditor was checked

1. Unit tests and example files, run in CI on Python 3.10-3.13, including the widely cited worked example `RF18 5390 0754 7034`, fictional bodies such as `TEST` and `INV2026A`, spaced input, and rejected empty, short, and non-RF values.
2. An independent oracle, [python-stdnum](https://arthurdejong.org/python-stdnum/) 2.2 (`stdnum.iso11649`), used only in `eval/stdnum_eval.py`. It is not a runtime dependency and none of its source is copied. On 2026-12-01 it compared 421 references (the worked example plus randomly generated valid and invalid values, seed 20261201). Disagreements: **0**. The saved output is [eval-output.txt](eval-output.txt).
