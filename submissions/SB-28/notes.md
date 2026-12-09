# SB-28 实现说明（pytest 符号链接目录收集）

## 决策
- 唯一源码改动：`visit()` 的 `entry.is_dir(follow_symlinks=False)` → `entry.is_dir()`，恢复跟随目录符号链接；保留 `entry.path` 与 BFS+按名称排序语义。
- 回归测试放新文件 `testing/test_symlink_dir_collection.py`，不改 `testing/test_collection.py`，避免与隐藏 test_patch 争用同一文件。
- changelog 使用 issue 号 `7981`（实例号 7982 是修复 PR 号）。
- 新增 4 个测试：顶层/包内链接收集、`collect_ignore`、`norecursedirs`。

## 显式假设
- `tasks/SB-28/task-brief.md` 在本仓库缺失（已核实）；以 `requirement.md`、`design.md` 与公开 issue 语义为准，未查看修复 PR 或隐藏测试。
- 允许真实目录与其符号链接分别收集（6.0.x 语义，FR-7），不为去重牺牲合法链接。
- 不新增符号链接环防护，保持与 6.0.x 一致的既有边界。

## 验证结果
- 修复前 AC-1：命令退出码 0，但只收集 `real/`，`link/` 静默漏收集；新测试在 base 上 2 failed / 2 passed。
- 修复后：新测试 4 passed；既有 symlink 测试 6 passed；AC-1～AC-6 手工场景全部符合预期（含包内链接、树外链接、坏链、忽略规则）。
- 广回归（collection+conftest+acceptance）：186 passed / 24 failed / 1 skipped / 2 xfailed；失败集合与 base 完全相同，均为环境限制（子进程 pytest 未安装、`pkg_resources` 缺失）。
- `patch.diff` 仅 3 文件（1 行源码 + 测试 + changelog）；在干净 base worktree 上 `git apply --check` 通过，应用后新测试 4 passed。

## 环境限制
- 本机 Python 3.11 与 pytest 6.2 assertion rewrite 不兼容；本地仅用 `/tmp/sb28-shim` 的临时 AST 兼容 shim，未进入补丁。
- 未运行 lint（仓库/环境无可用 lint 命令），run-report 中记 `null`。
