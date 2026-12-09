# SB-08 实现与验证备注（django__django-12209）

## 结论
- 已修复：主键字段带 `default` 时，调用方显式提供主键将恢复 Django 2.2 的 update-then-insert；由 default 生成的首次保存仍只有 1 条 INSERT。
- 源码仅改 `django/db/models/base.py`；其余改动全部位于允许的测试目录，用于回归证据。
- 最终补丁基于 `5a68f024987e6d16c2626a31bf653a2edddea579`，HEAD 为 `70bfc6d72e92889a411780d69fdbe509f98d0e76`（两个提交：功能修复 + 测试补强）。

## 关键决策
- 在 `Model.__init__` 对“主键值来自 `field.get_default()`”的情况记录 `_state._pk_default_value`；`_set_pk_val()`（`pk=`/`obj.pk=`）清除标记。
- `_save_table()` 仅当 `pk_generated_on_save` 或当前主键等于记录的 default 生成值时跳过 UPDATE；保留 `not force_insert` 优先级。
- 不按“主键非空”判断显式性（default 在构造时已求值）；不对 callable default 二次调用做值比较。
- `raw=True`/`loaddata` 走同一判定，不额外加 `raw` 分支；fixture 显式主键自然进入 UPDATE 路径。
- 测试文件使用 `sb08_` 前缀命名，避免与上游测试补丁可能新增的文件名冲突；未删除、跳过或弱化任何既有测试。
- 评审 P2 指出“仅主键字段的测试无法证明字段被更新、无法证明真实 UPDATE”。测试验证节点补充了 `NamedPrimaryKeyUUIDModel(id UUID default + name CharField)`：新增按 `pk=` 更新字段、`update_fields`、缺失主键插入、default 主键单条 INSERT 的用例；并新增同一显式 UUID 主键、字段值不同的两个 fixture，连续导入验证第二次确实更新字段。该 5 个 update/loaddata 用例在未修复 base 上以 `UNIQUE constraint failed` 失败，修复后通过。

## 最终验证（详见 evidence/）
- 新增回归测试 10 项（clean base + patch）：通过，`Ran 10 tests, OK`，EXIT 0（`12-new-tests.log`）。
- `model_fields fixtures`：364 tests，OK (skipped=49)，EXIT 0（`13-model-fields-fixtures.log`）。
- 扩展 ORM/继承/序列化/延迟字段：357 tests，OK (skipped=39, expected failures=1)，EXIT 0（`14-broad-orm.log`）。
- 追加保存路径套件（get_or_create/model_forms/model_formsets/custom_pk/raw_query）：313 tests，OK (skipped=5)，EXIT 0（`15-extra-orm.log`）。
- `model_fields.test_uuid fixtures.tests`：68 tests，OK (skipped=1)，EXIT 0（`16-key-existing.log`）。
- `compileall -q django/db/models tests/model_fields tests/fixtures`：EXIT 0（`17-compileall.log`）。
- 独立行为脚本 B1–B8（显式存在/不存在、默认主键、force_insert、update_fields、无 default、raw save）：全部通过，EXIT 0（`10-behavior-verify.log`，脚本 `behavior-verify.py` 已随仓库保存）。
- 同一行为脚本在未修复 base 上 B1 即 `IntegrityError: UNIQUE constraint failed`，EXIT 1（`11-baseline-behavior-verify.log`）。
- 补丁在全新 base worktree 上 `git apply --check` 通过（`19-patch-apply-scope.log`）；`upstream-work` 工作区干净；改动范围仅 `django/db/models/base.py` 与 `tests/model_fields/**`、`tests/fixtures/**`。
- 完整测试验证报告见工作区根目录 `test-report.md`。

## 假设与已知边界
- 构造后直接给**主键字段**（非 `pk` property）赋一个恰好等于 default 生成值的值，仍会被视为 default 生成；属值相同的语义歧义，不影响 issue 复现路径（评审 P3）。
- 环境为 Python 3.11.2 + asgiref 3.2.10/pytz 2019.3/sqlparse 0.3.1 + SQLite 3.40.1；Django 3.0 官方支持到 3.8，本环境实测目标套件通过。
- 未运行完整 Django 测试套件与非 SQLite 后端，未读取/推断隐藏验收测试；未检索上游修复 PR 或 base 之后提交。
