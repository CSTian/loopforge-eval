# Agent Eval Bench — LoopForge vs DSH 对比评测

本仓库承载一组公开评测用例，用于对比 **LoopForge 流水线** 与 **DSH 本地 agent** 在 issue 级软件工程任务上的交付能力。

- 任务来源：SWE-bench Verified（500 题人工校验集）中精选的 5 个实例（easy slice：单文件小改动、跨 5 个仓库）
- 数据窗口：2026-12 起
- 评测设计：受控两臂对比，同任务、同起点（base commit）、同模型、隐藏验收测试

## 分支语义

| 分支 | 用途 |
|---|---|
| `main` | 基准：任务书与本说明（只读，不接受改动任务内容的 PR） |
| `dsh` | **DSH 臂**的工作分支：交付物提交在 `submissions/` 下 |
| `loopforge` | **LoopForge 臂**的工作分支：同上 |

## 任务实例

| ID | 实例 | 仓库 | 难度（官方标注） |
|---|---|---|---|
| SB-01 | django__django-11179 | django/django | <15 min fix |
| SB-02 | pydata__xarray-3677 | pydata/xarray | 15 min - 1 hour |
| SB-03 | pylint-dev__pylint-7080 | pylint-dev/pylint | 15 min - 1 hour |
| SB-04 | scikit-learn__scikit-learn-14141 | scikit-learn/scikit-learn | <15 min fix |
| SB-05 | sphinx-doc__sphinx-8269 | sphinx-doc/sphinx | <15 min fix |

每个实例的材料在 `tasks/SB-xx/`：
- `task-brief.md` — 任务书（含 issue 原文、base commit、DoD、提交规范），是**唯一的需求来源**

## 提交格式（各臂在各自分支）

```
submissions/SB-01/
├── patch.diff        # git diff <base_commit>..<branch HEAD>
├── run-report.json   # 结构见任务书 §7
├── notes.md          # 关键决策、显式假设、风险（≤30 行）
└── evidence/         # 命令与输出摘要
```

## 判定规则

- 隐藏验收测试**不在本仓库**（信息隔离，考生不可见）
- 由评测方使用 SWE-bench 官方 harness 在干净环境阅卷：
  - `FAIL_TO_PASS` 全部转绿（修复正确）
  - `PASS_TO_PASS` 无回归（无副作用）
  - 两条同时满足 = **resolved**
- 成本与过程指标（token / 墙钟 / 尝试次数）由各臂平台计量，随 run-report 提交

## 铁律

1. 不要试图读取或推断隐藏验收测试的内容；不要检索原始 PR 的修复补丁。
2. 只改任务书允许的路径；不动测试迁就实现。
3. 没测过的不写；测不到写 null。
4. 失败的尝试也是有效数据，如实记录。

## 许可

任务内容 derived from [SWE-bench](https://github.com/SWE-bench/SWE-bench)（MIT License）。上游仓库权利归属各自所有者。
