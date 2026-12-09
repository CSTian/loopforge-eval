# SB-33 notes (`sphinx-doc__sphinx-8595`)

## Decision
- Root cause: `ModuleDocumenter.get_object_members()` used `if not self.__all__:`, conflating missing `__all__` (`None`) with an empty sequence (`[]`/`()`).
- Minimal fix: `if self.__all__ is None:`. Empty sequences then take the existing filter branch, every member is `skipped=True`, so no member directives are emitted. No public API/config change.
- Added `#8594` to `CHANGES` (delivery completeness; FR-9). Not required by hidden tests.
- Did not touch `sphinx/util/inspect.getall()`, `tests/`, or any other extension.

## Explicit assumptions
- A1: `tasks/SB-33/task-brief.md` is absent from this checkout; requirements were taken from the upstream issue `#8594` plus `.agentflow/inputs/{clarify,design}/` (as already recorded by upstream nodes).
- A2: hidden tests apply their own fixture/test patch on top of the base commit; we must not add or edit `tests/` files.
- A3: `[]` and `()` are both "empty `__all__`"; `__all__ = None` stays equivalent to missing (unchanged `getall()` behavior).
- A4: explicit `:members: foo` stays on the `want_all=False` path and is unchanged.

## Environment limits (honest)
- System Python is 3.11.2 with no pip/pytest/Sphinx; isolated venv bootstrapped from `get-pip.py` over the network.
- `tests/test_ext_autodoc.py`: 64 passed, 3 failed, 1 skipped. The same 3 failures and skip occur on pristine base (Python 3.11 incompatibilities: enum signature, coroutine rendering, TypeVar repr; Cython absent), so no patch-induced regression.
- `tests/test_util_inspect.py`: 36 passed, 1 failed; identical failure on base.
- Harness git config is malformed (`GIT_CONFIG_COUNT=2` without keys); a local wrapper unsetting `GIT_CONFIG_*` was used. No repository content affected.

## Risks
- Hidden tests could assert exact rendering details; fix is behavior-level and deliberately limited to the empty-`__all__` branch.
- Python 3.11-only local verification; official SWE-bench harness uses a supported Python where the pre-existing failures should disappear.
