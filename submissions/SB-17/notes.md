# SB-17 交付说明

## 关键决策
- 采用设计最小方案：在 `Axes3D.draw` 入口加 `if not self.get_visible(): return`（2 行）。
- 未改 2D 基类、布局、事件命中、单 artist `visible`、`set_axis_off()`。
- 新增 3 个测试：mock spy 短路、`check_figures_equal` 整图、Agg buffer 可逆切换。
- 范围仅 2 文件（`+64/-0`），1 个提交 `8791e7f`。

## 验证（本机实测）
- `test_mplot3d.py`：119 passed，exit 0（含新增测试）。
- 2D `-k "invisible or visible"`：3 passed；`test_invisible_axes`：1 passed。
- `compileall` exit 0；`patch.diff` 在 base worktree `apply --check` / `apply` 均 exit 0。
- `git status --porcelain` 为空；diff 路径受控。
## 显式假设
- A1：任务书从仓库 `origin/main` 读取（本地冻结 `loopforge` 只含 SB-01..SB-05）。
- A2：唯一 base 为 `97fc1154992f64cfb2f86321155a7404efeb2d8a`；未检索上游修复 PR。
- A3：`set_visible(False)` 只控制渲染可见性，不改变布局占位（与 2D 一致）。
- A4：平台要求交付物在 `submissions/SB-17/`，未向上游推送分支。

## 环境说明
- 容器初始只有 Python 3.11.2，缺 numpy/pip/测试依赖；在用户级目录安装，未改仓库。
- 为匹配图像基线，本地构建 base 自带 FreeType 2.6.1 与 Qhull 2020.2，并从 Debian
  `libpython3.11-dev` 解出头文件用于编译；这些均未进入 `patch.diff`。
- 为兼容 base 代码，本地固定 `pyparsing==2.4.7`；这不是项目新增依赖。

## 未完成项 / 风险
- 无已知功能缺口。
- `acceptance` 计数字段为 `null`：未读取或推断隐藏验收测试。
- 风险：评分环境若使用不同 Python/FreeType，图像基线可能有环境差异；修复逻辑本身
  与 2D `_AxesBase.draw` 完全一致。
