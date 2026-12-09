# SB-10 / django__django-14493 — Implementation Notes

## Change
- File: `django/contrib/staticfiles/storage.py` (1 file, +1/-0).
- In `HashedFilesMixin.post_process()`, initialize `substitutions = False` immediately before `for i in range(self.max_post_process_passes):`; keep the existing per-pass reset inside the loop.
- Root cause: `substitutions` was bound only inside the loop body. With `max_post_process_passes = 0` (or negative), `range()` is empty and the post-loop `if substitutions:` raised `UnboundLocalError`, aborting `collectstatic`.

## Why this is minimal and correct
- Non-positive passes: the flag is `False`, so no extra pass runs and no false "Max post-process passes exceeded".
- Positive passes: unchanged — each pass still resets the flag and can `break` early; exhaustion with substitutions still yields `RuntimeError`.
- First pass, hashing, manifest format and public API are untouched.

## Verification (Python 3.11.2, Django 4.0 source tree)
- Before fix: temporary zero-pass probe -> `UnboundLocalError` at `storage.py:274`, exit 1 (`evidence/repro-before.log`).
- After fix: zero-pass and negative-pass collectstatic probes -> 2/2 OK, manifest/hashed_files/stored_name consistent (`evidence/probe-after.log`).
- `staticfiles_tests.test_storage`: 36/36 OK.
- `staticfiles_tests`: 157/157 OK.
- `test_import_loop`: still passes (real loop with positive passes still reports `Max post-process passes exceeded`).
- Probe file was deleted before commit; `patch.diff` contains only the source fix.

## Assumptions / limitations
- `tasks/SB-10/task-brief.md` is absent from `loopforge-eval` (only SB-01..SB-05 exist), so `requirement.md` / public problem statement was used.
- Python 3.11.2 was the only runner available; the base commit officially targets 3.8-3.10.
- Full Django suite and official hidden F2P tests were not run/read; recorded as `null` in `run-report.json`.
- No upstream code is committed to `loopforge-eval`; only `submissions/SB-10/*` artifacts are added.
