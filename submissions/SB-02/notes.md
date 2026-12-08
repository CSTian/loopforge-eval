# SB-02 notes - dsv4-SB-02 (arm=dsh)

## Root cause
`Dataset.merge(da)` handed the DataArray to `merge_core`, whose
`coerce_pandas_values` assumes every non-Dataset object is a mapping and calls
`obj.items()` -> `AttributeError: 'DataArray' object has no attribute 'items'`.
`xr.merge([ds, da])` worked because the top-level function converts DataArrays
with `to_dataset()` first.

## Fix
xarray/core/merge.py: `dataset_merge_method` converts a DataArray with
`other.to_dataset()` before the existing logic, so `ds.merge(da)` now matches
`xr.merge([ds, da])` for compat/join/fill_value/overwrite_vars too; an unnamed
DataArray raises the same ValueError as `xr.merge`. dataset.py: docstring updated.
No existing test changed or weakened; no new dependency.

## Verification (python:3.7 container, grading-like env)
test_merge.py 27 passed (21 existing + 6 new); test_dataset.py 754 passed;
test_dataarray.py 583 passed; flake8 3.7.8 + black 19.10b0 --check both exit 0.
Full commands/outputs in evidence/.

## Assumptions / limits
- Scope = the issue: only Dataset.merge gains DataArray support; Dataset.update
  left unchanged (issue does not ask for it).
- token/API cost not measurable here -> null in run-report cost block.
- events not recorded per-call; phase summary is run-report.process (brief §6).
- black first run crashed on click._unicodefun; pinned click==7.1.2, re-ran: pass.
- in-container `git status` looked dirty from Windows CRLF vs container autocrlf;
  repo content is fine (tests + host `git status` clean). Deliverables live
  outside the repo, so the repo tree stays clean.
