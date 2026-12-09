# SB-15 notes — astropy__astropy-7336

- **Input gap**: the declared sole source `tasks/SB-15/task-brief.md` is absent from the
  `loopforge-eval` baseline (only SB-01..SB-05 exist). Requirements were recovered from the
  platform-authoritative instance `astropy__astropy-7336`, base commit `732d89c...`, and
  `/workspace/requirement.md` + `/workspace/design.md`. No upstream fix PR, post-base commit,
  or hidden test was read or inferred.
- **Fix**: in `QuantityInput.__call__`, treat a literal `None` return annotation like
  `inspect.Signature.empty` — i.e. "no return unit". The guard is annotation-based, not
  `return_ is None`, so `def f(...) -> None: return quantity` passes the quantity through
  unconverted (FR-3). Unit/physical-type return annotations still call `.to(...)`.
- **Scope**: 1 product file, +4/-2 lines, no public API change, no new imports, no test edits.
  Tests were deliberately not added/changed to avoid colliding with the evaluator's test patch.
- **Patch**: `patch.diff` = `git diff 732d89c..df1561c` in the upstream worktree; only
  `astropy/units/decorators.py` is touched.
- **Environment**: Python 3.11.2, NumPy 1.26.4, pytest 7.4.4. 2018-era astropy cannot import
  unmodified here, so a test-only `sitecustomize` shim (collections ABC aliases + a stand-in for
  the unbuilt `astropy.utils._compiler` C extension) was injected via `PYTHONPATH`. The shim is
  in `evidence/test-shim/`, is not in the patch, and does not alter product code or tests.
- **Verification**: real `test_quantity_decorator.py` = 339 passed (base and fixed). Real
  acceptance script: base 6/10 (4 expected failures, exit 1), fixed 10/10 (exit 0). Full
  `astropy/units/tests`: base and fixed both 1766 passed / 4 failed / 27 errors with an
  identical set of failing test IDs — all environment/toolchain effects, not regressions.
- **Assumptions**: "None annotation" means literal `None` only; `typing.Optional`, string /
  `from __future__ import annotations` forward refs are out of scope (per design). A unit
  return annotation combined with a `None` return keeps base behaviour (out of scope).
- **Outcome**: delivered; no known functional gap. Unmeasured token/cost fields are `null`.
