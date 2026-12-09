# SB-18 notes

- Base: `493d608e39d32a67173c23a7bbc47d6bfedcef61`; work branch `feature/requirement-18-20261209-0610`; commit `10063ad`.
- Root cause: `Axes._update_patch_limits` called `p.iter_bezier()` with default path simplification. The unfilled `hist(..., histtype="step")` path has 202 vertices and `codes=None`, so it qualifies for simplification and autoscale could lose the density peak.
- Fix: pass `simplify=False` at that one autoscale call site; rendering simplification and global rcParams are unchanged.
- Test: `lib/matplotlib/tests/test_axes_hist_autoscale.py::test_hist_step_density_autoscale`, parametrized over scale 1 and 100; asserts dataLim/ylim cover the true density max and match `histtype="bar"` under forced simplification.
- Base proof: test fails 2/2 on base (`dataLim.y1` << density max); passes 2/2 after fix.
- Validation: hist selection 51 passed / 21 skipped; autoscale+bezier 14 passed / 2 skipped; patches+path 126 passed / 26 skipped; compileall exit 0.
- Patch: only `lib/matplotlib/axes/_base.py` (+5/-1) and the new test file (+26); `git status --porcelain` empty; `git apply --check` passed on a clean base worktree.
- Environment: base image had no numpy/pytest/matplotlib/pip/Python headers. Installed Debian bookworm packages and built matplotlib from source into `/tmp/sb18`; linked local FreeType 2.6.1 so image-comparison baselines matched. Nothing from that environment is committed.
- Assumptions: task brief was read from `origin/main:tasks/SB-18/task-brief.md` (local branch lacks `tasks/SB-18/`); no RID was provided, so `run_id=SB-18` and `arm=loopforge`.
- Scope: no hidden tests read or inferred; no upstream fix PR or post-base commits inspected.
- Unresolved: none. flake8 was not installed, so only `compileall` was run (AC-4 permits this).
