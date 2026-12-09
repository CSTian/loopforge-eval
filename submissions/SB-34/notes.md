# SB-34 notes
## Decision
- Removed only `rolename='obj'` from the Python domain `variable` field
  (`sphinx/domains/python.py`), so `:var:` / `:ivar:` / `:cvar:` arguments render
  as plain `literal_strong` text instead of `pending_xref`.
- Kept `typerolename='class'` / `typenames=('vartype',)`, so `:vartype:` links
  keep working; grouping, collapse and field text are untouched.
- No changes to `sphinx/util/docfields.py`, other domains, docs or CHANGES.
- Added 4 regression tests (one parametrized over var/ivar/cvar) in
  `tests/test_domain_py.py` for no-xref, grouping/collapse and vartype.

## Assumptions
- `tasks/SB-34/task-brief.md` is absent from the `loopforge-eval` baseline;
  requirements were reconstructed from issue #5977 per `requirement.md`,
  `clarify.md` and `design.md` (same assumption as upstream nodes).
- Explicit roles (`:py:attr:`, `:py:obj:`) remain the way to request links.
- No upstream post-base commit, fix PR or hidden acceptance test was consulted.

## Verification (see evidence/)
- New tests: 5 passed. `tests/test_domain_py.py`: 39 passed, exit 0.
- domain + autodoc + napoleon: 120 passed, 1 skipped, 3 failed; the same 3
  autodoc failures reproduce on the unmodified base -> environment-existing
  (Python 3.11.2 + docutils 0.17.1; base CI targets 3.6-3.9).
- Lint not available/run -> `lint_pass` is `null`. `py_compile` and
  `git diff --check` pass.

## Scope
- Patch touches exactly `sphinx/domains/python.py` and `tests/test_domain_py.py`.
- Upstream worktree clean at commit `7a30bc3c5`; patch is base..HEAD diff.
- No upstream code committed into `loopforge-eval`, only deliverables.
