# SB-24 实现笔记

- 修复：`xarray/core/merge.py` 的 `merge_attrs()` override 分支由 `return variable_attrs[0]` 改为 `return dict(variable_attrs[0])`，只做顶层浅拷贝；1 文件、+1/-1。
- 覆盖：`xr.merge(..., combine_attrs="override")`、`Dataset.merge`、`Dataset.update`；`concat(..., combine_attrs="override")` 复用同一 helper，自然修复。
- 补丁：`patch.diff` 仅含源码，不含测试或 evidence 脚本，避免与隐藏测试补丁冲突（SWE-bench 惯例）。
- 验证：A1/A2、A3、A4、A5/A6 脚本全部 exit 0；`test_merge.py` 32 passed，`test_dataset.py -k "merge or update"` 7 passed，`test_concat.py -k "attrs or combine"` 8 passed；`git apply --check` exit 0。
- 环境：容器初始无 pip/numpy/pandas/pytest；用 `/app/python` 的 pip 创建 `/tmp/xarray-venv`（Python 3.11.2、numpy 1.26.4、pandas 1.5.3、pytest 7.4.4），未改仓库依赖。
- 显式假设：`tasks/SB-24/task-brief.md` 缺失，沿用 `requirement.md` + `design.md` + `tasks/SB-02/task-brief.md` 的报告模板；平台 run id 未暴露，`run_id` 由工作分支推导；无 lint 配置，`lint_pass=null`；回归脚本只放 `evidence/`，故 `new_tests=false`。
- 边界：仅浅拷贝顶层 attrs，不隔离嵌套可变值；`merge_attrs()` 无输入时仍返回 `None`。
- 合规：未查看 base 之后提交、上游修复 PR 或隐藏测试；未将上游代码提交进 `loopforge-eval`。
- 未完成项：无。上游 worktree 为 detached HEAD，补丁未 push 到 xarray 远端（按评测约定只交付 `patch.diff`）。
