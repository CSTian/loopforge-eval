# SB-08 evidence index

`00`–`09` were captured during the implementation node against the original
implementation HEAD `70cb0723691dfd016e87215bd216ae468df41442` (5 new tests).
`10`–`19` were captured during the test-verification node against a fresh
worktree created from the base commit `5a68f024987e6d16c2626a31bf653a2edddea579`
with the final `patch.diff` applied, unless the file name says "baseline".

| File | Purpose |
| --- | --- |
| `00-new-tests.log` | historical: 5 implementation-time new tests |
| `01-model-fields-fixtures.log` | historical: model_fields + fixtures |
| `02-broad-orm.log` | historical: broad ORM suites |
| `03-compileall.log` | historical: compileall |
| `04-behavior-repro.log` | historical: B1–B7 behavior script (script was in /tmp) |
| `05-baseline-repro.log` | historical: same script on unfixed base |
| `06-patch-apply-and-tests.log` | historical: patch apply check |
| `07-scope-and-status.log` | historical: scope/status at implementation HEAD |
| `09-environment.log` | environment versions |
| `behavior-verify.py` | reproducible B1–B8 behavior script (test-verification node) |
| `10-behavior-verify.log` | behavior script on clean base + final patch, EXIT 0 |
| `11-baseline-behavior-verify.log` | same script on unfixed base, EXIT 1 at B1 |
| `12-new-tests.log` | final 10 new regression tests on clean base + patch, EXIT 0 |
| `13-model-fields-fixtures.log` | `model_fields fixtures`, 364 tests, EXIT 0 |
| `14-broad-orm.log` | broad ORM/inheritance/serializer suites, 357 tests, EXIT 0 |
| `15-extra-orm.log` | get_or_create/model_forms/model_formsets/custom_pk/raw_query, 313 tests, EXIT 0 |
| `16-key-existing.log` | model_fields.test_uuid + fixtures.tests, 68 tests, EXIT 0 |
| `17-compileall.log` | compileall, EXIT 0 |
| `18-baseline-new-tests.log` | final 10 new tests on unfixed base, FAILED (errors=5) |
| `19-patch-apply-scope.log` | final patch sha256, `git apply --check` on fresh base, scope, clean status |
