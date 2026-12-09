# SB-29 notes

## Decision
- Root cause: `_log_reg_scoring_path` built the scoring `LogisticRegression` without `multi_class`, so it always defaulted to `'ovr'` while the coefficients came from the requested multinomial fit.
- Fix: pass `multi_class=multi_class` to that estimator (one semantic line). Public API, defaults and `scores_`/`coefs_paths_` structures are unchanged.
- Test: `test_log_reg_scoring_path_multinomial_proba` rebuilds a multinomial estimator from the returned coefficients and asserts the returned score equals `-log_loss(...)`; on base it fails with max absolute difference `0.10651394`.
- FR-8 (`intercept_scaling` default `1` -> `1.`) intentionally not done: no functional coupling, minimal diff preferred.

## Environment / evidence
- The system Python 3.11 had no numpy/scipy/sklearn/pytest. A throwaway Python 3.7.12 environment was created at `/tmp/sb29-venv` (numpy 1.18.5, scipy 1.4.1, Cython 0.29.21, pytest 4.6.11) and the repository was source-built in place. It lives outside the repository and is not part of the patch.
- Target test: 1 passed. `test_logistic.py`: 90 passed. Full `sklearn/linear_model/tests`: 549 passed, 1 pre-existing skip, exit 0.
- Base-fail check: the same test with the pre-fix `logistic.py` fails as expected; the working tree was restored afterwards.
- API smoke check: `scores_` keys/shapes, `C_`, `coef_`, `predict_proba` and invalid `multi_class` -> `ValueError` all behave as before.

## Assumptions
- No run id / arm was injected: using `run_id=lf-T1-29`, `arm=loopforge` (brief defaults), stated in `run-report.json`.
- Branch `eval/lf-T1-29`; one task commit `2e6f74979`. The event log is a node-level summary in `run-report.json` rather than a separate `events.jsonl`.
- The official SWE-bench harness remains authoritative; the local environment is a reproduction, not the grader.
- Only `submissions/SB-29/**` is added to `loopforge-eval`; no upstream source is committed there.
