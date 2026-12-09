# SB-11 notes

- **Base**: `5eb6a2b33d70b9889e1cafa12594ad6f80773d3a`; fix commit `ac25613c50` (local, not pushed).
- **Change**: 1 file, +1/-0 in `django/db/models/sql/query.py::Query.deferred_to_data()`:
  `cur_model = cur_model._meta.concrete_model` after resolving the relation path.
- **Why**: `must_include` used the proxy class as key while `seen` used the concrete class, so the
  proxy-related pk was dropped from `only_load`; `RelatedPopulator` then raised
  `ValueError: 'id' is not in list`. Normalizing to the concrete model merges both key spaces.
- **Object identity**: `klass_info["model"]` is untouched, so `select_related()` still builds proxy
  instances (`type(obj.custom) is ProxyCustomModel`) and no SQL/API/migration changes are introduced.
- **Decision - no test-file edit**: patch keeps source-only (design R-6) to avoid colliding with the
  evaluator's hidden test patch. Regression coverage lives in `evidence/verify_sb11.py` (11 scenarios).
- **Verification**: base 6/11 scenarios pass (5 proxy scenarios crash); fixed 11/11 pass.
  Required modules: 126 tests, OK. Extended ORM modules: 616 tests, OK (12 skipped, 2 xfail).
- **Assumption A-1**: `tasks/SB-11/task-brief.md` is absent from the frozen baseline; requirement was
  taken from `requirement.md`/clarify (issue text + AC) and `design.md`.
- **Assumption A-2**: environment deps `asgiref`/`sqlparse` were absent; installed into `/workspace/.deps`
  from the configured PyPI mirror. Python 3.11.2, SQLite 3.40.1.
- **Not tested (null)**: PostgreSQL/MySQL, Python 3.8, full Django suite, hidden FAIL_TO_PASS/PASS_TO_PASS,
  lint (no linter installed), wall-clock/token metrics (not instrumented).
- **Risk**: the one-line key normalization changes an internal mapping to always use concrete models; all
  in-repo consumers of that mapping (`get_default_columns`, `get_related_selections`) already assume it.
- Deliverables: `patch.diff`, `run-report.json`, this file, `evidence/` (command log + raw outputs +
  standalone script). No upstream source is committed to `loopforge-eval`.
