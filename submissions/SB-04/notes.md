# SB-04 notes — dsv4-SB-04 (arm: dsh)

## 改动（1 commit，2 files，+3/-0）
- issue 14141：`show_versions()` 不报 joblib 版本（joblib 在 setup.py 是硬依赖 JOBLIB_MIN_VERSION，但 deps 列表没有它）。
- `sklearn/utils/_show_versions.py:51` deps 列表追加 `"joblib"`。
- `sklearn/utils/tests/test_show_versions.py:26` 断言 `'joblib' in deps_info`；`:34` 断言输出含 `'joblib'`。
- commit `0a57c13ad MNT Add joblib to show_versions`（正文 what/why，Fixes #14141）。

## 假设（task-brief 的占位符未被替换）
- `{{测试命令}}`：用派发指令给的容器内 `python -m pytest sklearn/utils/tests/test_show_versions.py -v`。
- `{{lint}}`：仓库无独立 lint 入口，用 `flake8==3.9.2` 查改动两文件（rc=0，无输出）。
- `{{allow: src/**, tests/**}}`：按本仓布局解释为 `sklearn/**` 与其 tests/，实际只改 2 个文件。
- issue 的替代方案（改 ISSUE_TEMPLATE.md）未采用：文件在仓根，超出 allow 语义。
- OUTDIR（clone 内 `eval/runs/dsv4-SB-04`）用 `.git/info/exclude` 的 `/eval/runs/` 屏蔽，兼顾“落盘 $OUTDIR”与“porcelain 为空”。

## 测试（容器，与评分方环境同构）
- `dsv4-sb-04` = public.ecr.aws/docker/library/python:3.7（docker-vm/QEMU），出网走容器内 miniproxy:3128。
- numpy 1.15.4 / cython 0.29.36 / scipy 1.2.3 / pytest 5.4.3 → `pip install -e . --no-build-isolation`（源码编译）。
- 结果：3 passed，exit 0；base 实现上同一测试 2 failed / 1 passed（反证，evidence/03）。

## 失败与返工（如实记录）
- 容器内 repo 是提交前 cp 的副本（HEAD=base），`git checkout HEAD -- file` 把修复退成 base，出现过一次假失败；
  用 `git bundle`+`git fetch HEAD:refs/tmp/fix`+`reset --hard` 对齐到 0a57c13ad 后重测。
- patch.diff 首次用 PowerShell `>` 生成是 UTF-16LE，`git apply` 报 "No valid patches in input"，已用
  `git diff --output=` 重生成（UTF-8/LF，1013B）并在 BASE 干净 worktree 上 `git apply --check` 通过。

## 未做 / 风险
- 未跑全仓测试（QEMU 内源码编译代价高），回归面仅 test_show_versions.py。
- cost 无法测量，全部 null；事件时间戳部分取自产物 mtime。
- 未 push（无上游写权限）；交付形态 = 本地分支 eval/dsv4-SB-04 + patch.diff。