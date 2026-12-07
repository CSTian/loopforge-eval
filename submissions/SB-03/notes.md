# SB-03 (pylint-dev__pylint-7080) — notes

## 决策
- 根因：`--recursive=y` 时 `_discover_files()` 只对被遍历的**目录**做
  `_is_ignored_file()`，对 yield 出去的**文件**不做；`ignore/ignore-patterns/
  ignore-paths` 的逐文件过滤只发生在后续 `expand_modules()`。发现阶段因此会把
  已忽略的文件交给下游，语义上“`--recursive=y` 忽略 ignore-paths”。
- 修复：`pylint/lint/pylinter.py::_discover_files()` 在 yield 每个 `.py` 前调用
  `_is_ignored_file(filepath, ignore, ignore_patterns, ignore_paths)`。
- 测试：扩展既有 `tests/lint/unittest_lint.py::test_recursive_ignore`，增加
  “`_discover_files()` 输出不含被忽略文件”的断言（6 个参数中有 3 个在基线为红）。

## 显式假设 / 已知缺口
- 通过 `expand_modules()` 的兜底，端到端消息层面在 Linux 上原本已过滤；本次修的是
  发现阶段（`--recursive` 的输入集合）。
- **未**处理 issue 输出中的 Windows 反斜杠路径（`src\gen\about.py` vs 模式
  `^src/gen/.*$`）：那需要路径分隔符归一化，属于超出 1 行最小改动的行为变更。
- 包目录分支（含 `__init__.py`）仍 yield 目录本身，`expand_modules` 对显式传入
  的包保留其 `__init__.py`（既有测试 `test_expand_modules_with_ignore` 就是这么
  断言的），本次不改该契约。

## 证据
- red：3 failed / 3 passed（`evidence/01-tests.txt`）
- green：6 passed
- 回归：`tests/lint/ + tests/config/` → 158 passed, 2 skipped；
  `tests/test_self.py -k "ignore or recursive"` → 8 passed
- 环境注记：tomlkit 0.15.3 使 `tests/config/pylint_config` 3 例报 `TOMLKitError`
  （与本改动无关），已固定到 tomlkit==0.11.4。

## 风险
- 若隐藏验收测试断言的是 Windows 分隔符或包 `__init__.py` 行为，本改动覆盖不到。