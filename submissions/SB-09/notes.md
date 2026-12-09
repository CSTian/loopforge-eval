# SB-09 Notes

## Decisions
- Fix at `ChoicesMeta` (metaclass) via `do_not_call_in_templates = True` (1 line + blank).
  Inherited by `Choices`/`IntegerChoices`/`TextChoices`/user subclasses, so the template
  resolver no longer zero-arg calls enum classes.
- Did NOT put the flag in the `Choices` class body: `enum` would register it as a member and
  break `IntegerChoices(int, Choices)` inheritance (verified during design).
- Added an independent regression test `tests/model_enums/test_templates.py` instead of
  editing existing test files; covers `{{ Enum.MEMBER }}` and `{% if x == Enum.MEMBER %}`.

## Assumptions
- Authoritative requirement read from `origin/main:tasks/SB-09/task-brief.md`; the
  `loopforge` branch lacks `tasks/SB-09/` (recorded as a contract blocker in run-report).
- Harness uses Python 3.8; Django 3.1 rejects the system Python 3.11 (`boundary` kwarg).

## Verification (real runs; see evidence/)
- Pre-fix: test only on clean base -> 3 subtest failures (`'' != '1'|'FR'|'freshman'`).
- Post-fix: `model_enums` 18 OK (17 existing + 1 new); `template_tests.test_callables` 4 OK;
  `template_tests` 1387 OK (5 skipped); `compileall` and `git diff --check` exit 0.
- `patch.diff` passes `git apply --check` on a clean base worktree.

## Risks / not done
- Hidden FAIL_TO_PASS cannot be run locally; run-report `acceptance` = null (external harness).
- Failed attempts recorded: git commands hit injected `GIT_CONFIG_COUNT` without
  `GIT_CONFIG_KEY_0` (fixed by unsetting); smoke script first failed on unconfigured settings
  (fixed via `settings.configure()`; failure kept in `evidence/10-behavior-attempt1-failed.txt`).
- Full Django suite not run (time budget); only targeted suites + full `template_tests`.
- No docs/CI/dependency changes; no existing test deleted or weakened.
