# SB-06 notes — django__django-11490

## Decision
- Root cause: `SQLCompiler.get_combinator_sql()` called `set_values()` on the shared `Query` objects stored in `combined_queries`; the first evaluation persisted the column list there.
- Fix: clone `compiler.query` immediately before `set_values()` in `get_combinator_sql()`; propagated contents and ordering are unchanged.

## Changes
- `django/db/models/sql/compiler.py`: one `Query.clone()` plus an explanatory comment.
- `tests/queries/test_qs_combinators.py`: 9 regression tests covering multi→single columns, reverse order, same combined object, `values()`/`values_list()`/flat/named, original-QuerySet non-pollution, annotation, `extra()`, intersection and difference.

## Validation
- Base red: `queries.test_qs_combinators` = 8 failures + 1 error (expected).
- After fix: `Ran 35 tests`, `OK (skipped=2)`, exit 0.
- Broader: `queries -v 1 --parallel 1` = `Ran 373 tests`, `OK (skipped=9, expected failures=2)`, exit 0.
- `compileall` exit 0; only 2 files changed; upstream worktree clean; one semantic commit.

## Assumptions / boundaries
- A1: `tasks/SB-06/task-brief.md` is absent from the working branch; read from `origin/main` (`cccbadb3...`) as documented in requirement.md.
- A7: when a participant already has an explicit `values()` before combining, its select list is preserved. The issue repro path uses plain `objects.all()` participants; changing that condition would break existing annotation/multi-model combinator semantics.
- Python 3.12 + Django 3.0 uses a temporary venv with declared test deps `pytz`, `sqlparse`, `setuptools`; the broad runner needs `--parallel 1`.
- Hidden SWE-bench tests and the upstream PR were not read. No human interaction and no unresolved blocker.

## Failures / retries
- The harness exported an incomplete `GIT_CONFIG_COUNT`/`GIT_CONFIG_KEY_*` set; git commands were run with those variables unset. No repository change was needed.
- No failed implementation attempt beyond the intentional pre-fix red run.
