# SB-21 notes

## 假设
- `tasks/SB-21/task-brief.md` 在 `loopforge-eval` 基线中不存在（仓库仅 SB-01..SB-05）。按平台工作项与实例 ID，以公开 issue #26287 的问题陈述和 base 代码确定需求；未检索/查看该 issue 的修复 PR、未查看 base 之后的提交、未读取隐藏测试。
- base commit 固定为 `fa68f46289adf4a8a4bc7ba97ded8258ec9d079c`，修复与验证均在该提交之上。

## 修复
- 单文件 2 行：`AnchoredLocatorBase.__call__` 在 `renderer is None` 时用 `ax.figure._get_renderer()` 取得 renderer，再走原有 `get_window_extent` 逻辑。
- 未修改 `_tight_bbox` / `OffsetBox` 的通用语义、公开 API、定位参数或 tight bbox 语义。
- 新增 `test_inset_axes_tight_bbox`，覆盖 `locator(axins, None)` 与 `savefig(bbox_inches="tight")` 两条路径。

## 验证（详见 evidence/）
- 基线复现：`AttributeError: 'NoneType' object has no attribute '_get_renderer'`（traceback 含 `_tight_bbox.py`、`inset_locator.py`、`offsetbox.py`）。
- 修复后 AC-1 通过（PNG 8364 bytes）；AC-2..AC-5 全部通过（直接 renderer=None、位置/可见性、相对尺寸与锚点、zoomed+mark_inset）。
- `axes_grid1`: 9 failed / 41 passed；`test_offsetbox.py`: 2 failed / 281 passed / 4 skipped。
  11 个失败均为 freetype 图像基线差异（系统 2.12.1 vs 测试期望 2.6.1，pytest 已警告），与修复无关；
  在 base 源码上重跑同集，失败集合完全一致（9 failed / 40 passed / 1 deselected 与 2 failed / 281 passed / 4 skipped）。
- patch 仅 2 文件 +21 行；`git apply --check` 在干净 base worktree 通过；上游 worktree 干净。

## 限制 / 未执行
- lint / 类型检查：未运行，记 `null`。
- 完整 PASS_TO_PASS 隐藏测试不可见，未运行；本地只跑公开测试。
- 本环境未构建 local freetype 2.6.1，图像基线测试不作为通过依据。
