# SB-27 notes

- Upstream base: `pylint-dev/pylint@40cc2ffd7887959157aaf469e09585ec2be7f528`; work in `upstream-work`, one commit `dbd8ada`.
- Source fix (`pylint/checkers/similar.py`): `Similar._compute_sims()` returns `[]` immediately when `min_lines == 0`; report percent is guarded against `total_line_number == 0`; option help now says "Set to 0 to disable the check."
- Because the short-circuit is in `Similar`, it covers `similar.Run`, serial `SimilarChecker.close()`, and the `--jobs` reduce path; `reduce_map_data()` already copies `min_lines`.
- Tests added: 5 in `tests/checkers/unittest_similar.py` (disable, hash_lineset spy/short-circuit, empty file, positive control, help) and 3 in `tests/test_self.py` (CLI serial/`--jobs=2`, rcfile serial/`--jobs=2`, positive control).
- F2P proof on base: 3 failed, 2 passed (`evidence/03-new-tests-before-fix.txt`). After fix: 5 passed; full similar file 22 passed.
- `tests/test_self.py -k "duplicate or similar or min_similarity or jobs or generate_rcfile"`: 7 passed. `compileall` exit 0.
- Manual: `similar.Run(["--duplicates=0", similar1, similar2])` -> `TOTAL lines=62 duplicates=0 percent=0.00`; empty file + `--duplicates=0` -> `TOTAL lines=0 duplicates=0 percent=0.00` (no traceback); `--duplicates=4` still reports.
- CLI/parallel: `--min-similarity-lines=0` with and without `--jobs=2` -> exit 0, no "Similar lines"; `=4` -> exit 8, report present.
- Help evidence: `--generate-rcfile` and `--long-help` both contain "Set to 0 to disable the check." (`evidence/10-help.txt`).
- Scope: only `pylint/checkers/similar.py`, `tests/checkers/unittest_similar.py`, `tests/test_self.py`; `git status --porcelain` empty; patch reverse-apply check passes; clean-base worktree apply + 22 passed (`evidence/11-patch-verify.txt`).
- Task brief was absent from local `tasks/` (baseline only has SB-01..05); it was read from `origin/main:tasks/SB-27/task-brief.md` as documented by requirement.md. No upstream fix PR or post-base commit was inspected.
- Assumptions: `0` is the only new sentinel; default `4` and all positive values unchanged; negative values out of scope and unchanged; generated `pylintrc` examples not edited.
- Environment: no pip/pytest initially; installed pip via wheel and test deps into user site; `wrapt==1.16.0` was required for astroid 2.7.3 on Python 3.11. Not part of the patch.
- Not run: full pytest suite and hidden acceptance tests; `python -m pylint` standalone has module-path import issues in this uninstalled checkout, so CLI checks use in-process `Run()`.
- Deliverables: `patch.diff`, `run-report.json`, `notes.md`, `evidence/01..11`.
