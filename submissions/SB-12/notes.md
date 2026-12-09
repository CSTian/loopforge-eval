# SB-12 implementation notes

- **Fix**: Poly kept Expr's `_op_priority = 10.0`, so `x*Poly(x)`/`S(-2)*Poly(x)`
  never reached `Poly.__r*__`. Added `_op_priority = 10.001` in `Poly`
  (`sympy/polys/polytools.py`), reusing `call_highest_priority`; this also fixes
  the shared add/sub/div/mod/floordiv surface (FR-4) with no per-operator code.
- **Why 10.001**: above Expr (10.0), below matrices (10.01) and
  quaternions/Boolean/MatrixExpr (11); equal to ImmutableDenseMatrix (10.001),
  where strict `>` keeps the left operand in charge (verified unchanged).
- **Test**: `test_Poly_reverse_arithmetic_priority` appended at end of
  `sympy/polys/tests/test_polytools.py` (line 3248): issue cases, general left
  operands/domain promotion, Poly-free `sin(x)` degradation, Add/Sub/Div/Mod/
  FloorDiv. Fails on baseline source, passes after the fix.
- **Env**: Python 3.11.2 needs an out-of-tree `collections` shim and mpmath
  1.1.0 to run SymPy 1.1.2; neither enters the patch.
- **Verification**: test_polytools 139 passed/2 XFAIL/1 XPASS exit 0; priority 7
  passed; arit 78 passed/3 XFAIL; compileall exit 0; acceptance exit 0.
- **Known differences**: `test_poly_matching_consistency` (already @XFAIL) now
  XPASSes, runner still exit 0. Out-of-scope `core/test_match.py::test_mul`
  still asserts the old unevaluated `I*Poly`; not modified, not a required gate.
- **Broader run**: full `sympy/polys/tests` 767 passed, 3 skipped, 4 XFAIL,
  1 XPASS, 3 exceptions, exit 1; exceptions are pre-existing Python 3.11
  `random.sample(set)` in `test_modulargcd.py`, unrelated.
- **Assumptions**: brief fetched from task repo `main` (SHA-256 `69a9f8f0…c085`)
  matches requirement.md; `_op_priority` is the repo's intended dispatch
  mechanism; `x**Poly(x)` out of scope.
- **Deliverables**: patch.diff = `git diff a5e6a10..HEAD` (commit 3e58b9c),
  `git apply --check` clean on base. events.jsonl is a node-level summary.
