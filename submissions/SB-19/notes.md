# SB-19 notes (≤30 lines)

- Fix: `AnnotationBbox.draw` now wraps its children in `renderer.open_group('annotation_bbox', gid=self.get_gid())` / `close_group`; +2 lines in `lib/matplotlib/offsetbox.py`.
- `open_group` sits after the only early return (`get_visible` / `_check_xy`), so invisible or clipped annotations never open a group; no unbalanced path.
- Group name `annotation_bbox` is internal only; the external contract is the SVG `id` equal to `get_gid()`.
- Empty gid still opens/closes the group (same pattern as other artists); SVG emits `annotation_bbox_N`, never `id="None"`.
- Added `test_gid_annotation_bbox` in `test_backend_svg.py`: SVG DOM assertions, no image baseline, fails on base.
- Verified: AC-1..AC-4 scripts PASS; new test PASS; `test_gid` PASS; offsetbox+text+legend `454 passed, 44 skipped`.
- Verified before-fix: AC-1 script and new test both fail on base `offsetbox.py` (exit 1), recorded in evidence.
- Patch: 2 files, +25/-0; `git apply --check` on pristine base exit 0; `upstream-work` status clean.
- Assumption: `tasks/SB-19/task-brief.md` is missing from the eval baseline; used node instructions + issue #20044 + base source. No fix PR/diff or hidden tests were read.
- Environment: no pip/numpy/pytest/Python headers initially; built a venv from get-pip, Aliyun mirror, Debian libpython3.11-dev headers, editable install of `upstream-work`; pyparsing pinned 3.0.9.
- No lint run (`null` in run-report); no test modified or weakened; skips are repository-declared tooling/TeX/baseline skips.
- Risk: hidden test names unknown; fix relies on the documented renderer grouping protocol.
- Nothing from upstream is committed to `loopforge-eval`; only `submissions/SB-19/` deliverables were added.
