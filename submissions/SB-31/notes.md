# SB-31 notes — KBinsDiscretizer kmeans bin edges

- `tasks/SB-31/task-brief.md` is absent from the checked-out repo (only SB-01..SB-05 exist). This run used `requirement.md`/clarify plus `design.md` as the authoritative spec, assuming the platform instance ID `scikit-learn__scikit-learn-13135` and base `a061ada` are correct.
- Root cause: `KMeans.cluster_centers_` is not guaranteed to be sorted, so the adjacent midpoints stored in `bin_edges_` could be non-monotonic; `np.digitize` then raised `ValueError: bins must be monotonically increasing or decreasing`.
- Fix: in `sklearn/preprocessing/_discretization.py`, sort the 1-D centers with `np.sort(centers)` before computing adjacent midpoints. This leaves the KMeans fit itself untouched and makes bin 0 the smallest bin, matching `uniform`/`quantile`.
- Scope: 1 source file, 3 added lines, no test-file or API changes. The patch is generated from base `a061ada..c46e364` and applies cleanly to a fresh base tree.
- Decision: no repository test was added, per design §3.4; regression checks are self-contained scripts whose outputs are in `evidence/`. Hidden acceptance tests are not visible.
- Local environment: Python 3.8.20, numpy 1.17.3, scipy 1.4.1, Cython 0.29.36, pytest 5.4.3; scikit-learn 0.21.dev0 built in place (exit 0).
- Environment caveat: the base commit's vendored joblib/cloudpickle cannot import on Python 3.8. A temporary one-line `types.CodeType` shim was applied only to run tests, then reverted with `git checkout --`; it is NOT in `patch.diff`. `git status` in `upstream-work` is empty.
- Evidence: base reproduces the issue (AC-1, exit 1); after fix AC-1 passes, AC-2 performs 34 parametrized edge/consistency checks, AC-3 covers ordinal/onehot/onehot-dense and inverse round-trip.
- Tests: `test_discretization.py` 34 passed; `sklearn/preprocessing/tests/` 350 passed, 12 skipped; `test_k_means.py` 120 passed with `test_k_means_plus_plus_init_2_jobs` deselected (loky/cloudpickle multiprocessing incompatibility on Python 3.8, unrelated to the fix).
- Not measured / null: hidden FAIL_TO_PASS and PASS_TO_PASS (AC-5), lint, token and wall-clock metrics.
- Risk: if hidden tests expect a specific bin numbering, ascending edges give bin 0 = smallest interval, consistent with the issue's `n_bins=5` example and existing `uniform`/`quantile` semantics.
