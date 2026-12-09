# SB-23 notes (`pydata__xarray-4094`)

- Base: `a64cf2d5476e7bbda099b34c40b7be1880dbd39a`; work branch: `eval/SB-23` in `upstream-work`.
- Fix (1 line): in `DataArray.to_unstacked_dataset`, select the stacked level with
  `sel({variable_dim: k}, drop=True)` so the consumed stacked coordinate is not
  materialised as a scalar coordinate and merged later.
- Added 2 regression tests in `xarray/tests/test_dataset.py` (L3048, L3066):
  issue MCVE + single variable + selected sample + custom `new_dim`/`variable_dim`.
- F2P proven: same new tests fail on base source (`MergeError`, 2 failed) and pass
  after the fix (2 passed); captured in `evidence/04-f2p-base.txt`.
- Full relevant suite: `773 passed, 117 skipped, 1 xfailed, 1 xpassed` (exit 0).
- `compileall`: exit 0. Regression subset: 7 passed, 1 skipped (exit 0).
- Patch re-applied to a clean base worktree and tests passed (`08-patch-apply.txt`).
- Scope: only `xarray/core/dataarray.py` and `xarray/tests/test_dataset.py`;
  `git status --porcelain` empty after commit; one semantic commit `b59ca54a`.
- Environment: Python 3.11.2 / numpy 1.26.4 / pandas 1.5.3 / pytest 7.4.4,
  source-tree import (`xarray.__version__ == "999"`), not the official SWE-bench harness.
- Assumptions: `RUN_ID` was not supplied by the node, so `run_id="local-SB-23"`
  is used; `arm="local"` per the platform source field. `$OUTDIR` was mapped to
  the platform-mandated `submissions/SB-23/` instead of `eval/runs/<RID>`.
- No upstream fix PR or post-base commit was read/inspected.
- Hidden acceptance tests are not visible; only issue text, base source, design and
  requirement ACs were used.
- Known out-of-scope limitation (documented in design): `squeeze(drop=True)` still
  removes a genuine non-sample dimension of length 1; not changed here.
- Deliverables: `patch.diff`, `run-report.json`, `notes.md`, `evidence/`.
