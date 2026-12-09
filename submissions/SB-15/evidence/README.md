# SB-15 evidence index (astropy__astropy-7336)

All runs use the real `astropy/units/decorators.py` and real `astropy.units`
objects. Python 3.11.2 + NumPy 1.26.4 + pytest 7.4.4; 2018-era astropy needs a
test-only compatibility shim (`test-shim/sitecustomize.py`) to import. The shim
is not part of `patch.diff` and does not modify product code or tests.

| # | Evidence | Command | Base (732d89c) | Fixed (df1561c) |
|---|---|---|---|---|
| V0 | `v0-static-checks.out` | `py_compile`, `git diff --check`, `git diff --stat/name-only` | — | OK; only `astropy/units/decorators.py` (4+/2-) |
| V1 | `stub-base.out`, `stub-fixed.out` | `sb15_stub_harness.py` (real control flow, stub units) | 4 scenarios fail as expected (AC-1/2/3/FR-3) | all 11 scenarios match |
| V2 | `pytest-base.out`, `pytest-fixed.out` | `pytest astropy/units/tests/test_quantity_decorator.py -q` | 339 passed | **339 passed** |
| V3 | `poc-base.out`, `poc-fixed.out` | `poc_sb15.py` (AC-1..AC-7 + FR-3 + regressions) | 6 passed / **4 failed** (exit 1) | **10 passed / 0 failed** (exit 0) |
| V4 | `pytest-units-base.out`, `pytest-units-fixed.out`, `units-suite-compare.txt` | `pytest astropy/units/tests -q` | 1766 passed, 4 failed, 27 errors | 1766 passed, 4 failed, 27 errors — **identical failing/erroring test IDs** |

Interpretation:
- V1/V3 reproduce the reported `AttributeError: 'NoneType' object has no attribute 'to'`
  on base and show it is gone after the fix (AC-1/2/3, FR-3).
- V2 is the required regression module (AC-8). It passes both before and after,
  confirming the existing suite has no `-> None` coverage and that nothing existing
  regressed.
- V4 failures/errors are environment/toolchain effects (NumPy 1.26 vs 2018 code,
  pytest-7 nose deprecation, unbuilt `astropy._erfa` extension). Base and fixed
  produce the exact same set of 31 failing/erroring test IDs, so none is caused by
  the patch. See `units-suite-compare.txt`.

`patch.diff` is the authoritative candidate patch (`git diff 732d89c..df1561c`).
`env.txt` records versions, commits, and exact commands.
