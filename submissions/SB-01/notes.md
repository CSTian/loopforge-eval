# SB-01 / dsv4-SB-01 — notes

## Decision
- Root cause: the single-object "no dependencies" fast-delete branch of
  `Collector.delete()` (django/db/models/deletion.py) returns before the pk-clearing loop
  at the end of the method — the loop the issue points at (old lines 276-281, update at 280).
- Fix: `setattr(instance, model._meta.pk.attname, None)` right after the fast `DELETE`,
  before the early `return`. One line, nothing else touched.
- Regression test: `FastDeleteTests.test_fast_delete_clears_pk` in tests/delete/tests.py
  (Base is the model whose only relation is DO_NOTHING, so it really takes the fast path).

## Verification (container python:3.7, grading image)
- `tests/runtests.py delete.tests -v 2` -> Ran 42, OK (skipped=1).
- Same test with the fix reverted in the container -> FAIL `AssertionError: 1 is not None`
  (proves the test catches the issue).
- 19-app regression subset (delete, model_inheritance, generic_relations, m2m*, signals,
  contenttypes, ...) -> Ran 545, OK (skipped=6, expected failures=1).
- flake8 3.7.9 + isort 4.3.15 on both changed files -> exit 0.
- Full suite `--parallel 1`: Ran 12784, 7 failures. All 7 are pre-existing environment
  failures (root user, SQLite version, Python 3.7.17 URLValidator); the same 5 modules run
  with the fix reverted show exactly the same 7 failures -> not a regression. The default
  parallel runner crashes on them with `TypeError: can't pickle traceback objects`.

## Assumptions / risks
- OUTDIR kept at submissions/SB-01 (not <repo>/eval/runs) so the repo stays git-clean.
- Only `Model.delete()` was fixed; `QuerySet.delete()` fast-deletes rows without loading
  instances, so there is no instance pk to clear there (documented Django behaviour).
- events.jsonl was reconstructed from the session timeline (approx. timestamps), not live.
- Risk: hidden tests may cover other deletion paths; only the fast-delete branch changed.
