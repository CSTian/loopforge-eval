# SB-22 notes
- **Fix**: in `requests/models.py::PreparedRequest.prepare_url()`, widen the ASCII
  wildcard guard from `host.startswith(u'*')` to `host.startswith((u'*', u'.'))`.
  A leading-dot host now raises `InvalidURL('URL has an invalid label.')` during
  preparation, reusing the existing branch/message. No API, exception hierarchy,
  dependency or public contract change.
- **Why**: the parsed `host` (not the raw URL) is checked, so userinfo/port/path dots
  cannot trigger it; only the first character is tested, so trailing-dot FQDNs
  (`example.com.`) stay valid. `startswith(tuple)` is Python 2/3 compatible.
- **Tests** (`tests/test_requests.py`): appended bytes/unicode leading-dot params to
  `test_preparing_bad_url`; added `test_preparing_url_with_leading_dot_host_raises_invalid_url`
  (`/`, port/path/query/fragment, userinfo, `..`, bytes) and
  `test_preparing_url_with_trailing_dot_host_is_allowed`. No existing parameter or
  assertion was removed.
- **Result**: targeted URL subset `18 passed`; preparing tests excluding the
  environment-broken `test_redirecting_to_bad_url` `35 passed`; compileall clean.
- **Full suite**: patched `9 failed, 543 passed, 12 skipped, 1 xfailed, 1 error`;
  base `9 failed, 535 passed, 12 skipped, 1 xfailed, 1 error`. The 9 failures and
  1 error are the same node IDs on both: 8 proxy-env tests needing socks support,
  one httpbin-version failure for port `-1`, one cryptography/trustme setup error.
  +8 passes = exactly the new tests. Exit code stays 1 only for pre-existing
  environment issues, so `run-report.json` records `tests_pass=false` and
  `failure_class=env`; AC-06 is met via the base-identical failure proof.
- **Assumptions**: `tasks/SB-22/task-brief.md` is absent; per
  `requirement.md`/`clarify.md` the task used the platform statement plus public
  issue `psf/requests#5367`. No fix PR, post-base commit or hidden test was read.
- **Delivery**: upstream commit `4963122` detached from base
  `39d0fdd9096f7dceccbc8f82e1eda7dd64717a8e`; worktree clean; `patch.diff` rebuilt
  and byte-compared. Only the two allowed files are in the diff; the throwaway test
  venv lives outside the repo and is not delivered.
