# SB-16 notes

## 决策
- 根因：`_axes.py` 的 `density=True and not stacked` 分支用 `dict(density=...)` 整体替换 `hist_kwargs`，丢掉已写入的 `range`。
- 修复：改为 `hist_kwargs['density'] = density`，保留 `range`；不新增分支、依赖或数据遍历。
- 测试：在 `test_axes.py` 新增 12 个确定性子测试（整数/字符串 bins、两档 range、normed、density=False、显式 bins、多数据集、weights）。
- 范围：仅 `lib/matplotlib/axes/_axes.py` 与 `lib/matplotlib/tests/test_axes.py`；未改文档/CI/依赖/基线图片。
- 提交：upstream-work 分支 `eval/SB-16-20261209`，单 commit `e63ffc1`。

## 假设
- A-01：远端 main 的 `tasks/SB-16/task-brief.md` 是需求来源；本地 `loopforge` 基线缺少该文件，按需求规格记录差异。
- A-02：`density=True` 下非法 `range` 由“静默忽略”恢复为 NumPy 报错，是恢复 range 语义的必然结果。
- A-03：Python 3.11 + NumPy 1.23.5 仅用于本地验证；补丁本身不依赖该环境。

## 验证结果
- 新增 12 个参数化测试：12 passed，exit 0。
- 既有非 image hist 测试（auto/nan/empty/datetime/unequal bins/normed-density）：11 passed，exit 0。
- `-k hist` 全量：39 passed, 23 skipped, 9 failed，exit 1；9 个失败全部为 image comparison，
  原因是本地 freetype 2.12.1 与仓库期望 2.6.1 不一致（构建时已警告），非逻辑回归。
- `compileall` exit 0；`git diff --check` exit 0；`patch.diff` 在干净 base `git apply --check` exit 0。
- 隐藏 FAIL_TO_PASS / PASS_TO_PASS 不可见，未运行，acceptance 记 null。

## 风险/未完成
- 未在 Python 3.7/3.8 + NumPy 1.16/1.17 原始年代环境复测；已在 3.11/1.23.5 上验证数值等价。
- image comparison 基线未修复，记录为环境失败（failure_class=env），不声称全绿。
