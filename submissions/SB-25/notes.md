# SB-25 实施说明

## 结论
`DataArray.loc` 的根因已按最小方案修复：索引字典整体作为 `DataArray.sel` 的位置参数传递，不再 `**` 展开。修复后字典形式、位置形式、Ellipsis 及四个与 `sel` 形参同名的维度均正常；`.sel` 签名/插值、`Dataset.loc`、`.loc` 赋值路径均无回归。

## 改动
- `xarray/core/dataarray.py`：`_LocIndexer.__getitem__` 中 `sel(**key)` -> `sel(key)`（1 行）。
- `xarray/tests/test_dataarray.py`：新增 3 个回归测试（4 个冲突维度名参数化读取、原始 issue 复现、赋值 + `Dataset.loc` 对照），共 9 个用例。
- `doc/whats-new.rst`：v0.16.3 Bug fixes 增加 `:issue:`2840`` 条目。

## 验证（Python 3.11.2 / numpy 1.26.4 / pandas 1.5.3 / pytest 7.4.4）
- 修复前复现：`ValueError: Invalid fill method ... Got a`。
- 新增 9 个测试：修复后 9 passed；在干净 base worktree 上 5 failed（读取路径）/ 4 passed（赋值路径）。
- `test_dataarray.py -k loc`：14 passed；`-k sel`：24 passed。
- `test_dataset.py -k "loc or sel"`：15 passed。
- 全量 `test_dataarray.py`：765 passed, 126 skipped, 1 xfailed, 1 xpassed。
- 全量 `test_dataset.py`：815 passed, 117 skipped, 3 xfailed, 1 xpassed, **1 failed**（`test_polyfit_warnings`，已在 base 复现，与本次改动无关）。
- `patch.diff` 在干净 base worktree 上 `git apply` 成功，新增测试 9 passed。

## 假设与风险
- A1/A2：任务书 `tasks/SB-25/task-brief.md` 在冻结仓库中不存在；按平台身份、issue #2840 与基准源码重构需求。未查看修复 PR 或 base 之后提交。
- 有意收紧：通过 `.loc` 字典键传 `method`/`tolerance` 等插值参数的未文档化用法不再可用；需要插值请显式调用 `.sel(method=...)`。
- `test_polyfit_warnings` 的失败源于现代 NumPy 额外告警，属预先存在的环境差异，不是本次补丁回归。
