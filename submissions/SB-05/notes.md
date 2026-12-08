# SB-05 notes (arm=dsh, run=dsv4-SB-05)

## Change
- sphinx/builders/linkcheck.py: in the anchor branch (anchor present and linkcheck_anchors=True)
  call response.raise_for_status() before check_anchor(), so a 404/500 is reported as the HTTP
  error instead of "Anchor 'x' not found" (issue #8269), matching linkcheck_anchors=False.
- tests/test_build_linkcheck.py: two regression tests driven by a local ThreadingHTTPServer on a
  random port (no external network needed).
- tests/roots/test-linkcheck-anchors-http-error/: new self-contained test root (the tests rewrite
  its links.txt with the real port before building).

## Assumptions
- Allowed scope read as sphinx/** + tests/** (the template says src/** + tests/**; sphinx has no
  src/). No CHANGES entry because it is outside that scope, although sphinx convention adds one.
- Existing tests/roots/test-linkcheck/* left untouched so a grader's test patch still applies;
  all new fixtures live in the new directory.

## Failures / rework (honest)
- 3 legacy tests in the given command hit https://www.google.com, which this sandbox cannot reach
  (corporate proxy resets TLS). They fail identically on the pristine base commit
  (evidence/08-baseline-tests.txt): environment, not a regression.
- New tests first failed 2/2 because 127.0.0.1 requests went to the exported proxy; fixed by
  setting no_proxy for 127.0.0.1 inside the tests. flake8 3.8.4 crashed on a too-new
  importlib-metadata; pinned 2.1.3. Also 2 run_code execution timeouts and 1 tool-side TypeError.
- run-meta.json/events.jsonl were written at delivery time (reconstructed timestamps); git clone
  printed 2 non-fatal encoding errors for wrongenc.inc fixtures, base checkout was clean.

## Not done / open
- DoD tests_pass = false: the specified command exits 1 because of the 3 google.com tests.
- Hidden acceptance tests could not be run (not available to this arm).
