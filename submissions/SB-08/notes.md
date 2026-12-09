# SB-08 实现备注（django__django-12209）

## 结论
- 已修复：主键字段带 `default` 时，调用方显式提供主键将恢复 Django 2.2 的 update-then-insert；由 default 生成的首次保存仍只有 1 条 INSERT。
- 源码仅改 `django/db/models/base.py`；另新增 2 个独立测试模块和 1 个 fixture 作为回归证据。

## 关键决策
- 在 `Model.__init__` 对“主键值来自 `field.get_default()`”的情况记录 `_state._pk_default_value`；`_set_pk_val()`（`pk=`/`obj.pk=`）清除标记。
- `_save_table()` 仅当 `pk_generated_on_save` 或当前主键等于记录的 default 生成值时跳过 UPDATE；保留 `not force_insert` 优先级。
- 不按“主键非空”判断显式性（default 在构造时已求值）；不对 callable default 二次调用做值比较。
- `raw=True`/`loaddata` 走同一判定，不额外加 `raw` 分支；fixture 显式主键自然进入 UPDATE 路径。
- 测试文件使用 `sb08_` 前缀命名，避免与上游测试补丁的新增文件名冲突；未修改任何既有测试断言。

## 验证（详见 evidence/）
- 新回归测试 5 项：通过（`00-new-tests.log`，EXIT 0）。
- `model_fields fixtures`：359 tests，OK (skipped=49)，EXIT 0（`01-model-fields-fixtures.log`）。
- 扩展 ORM/继承/序列化/延迟字段：357 tests，OK (skipped=39, expected failures=1)，EXIT 0（`02-broad-orm.log`）。
- `compileall -q django/db/models tests/model_fields tests/fixtures`：EXIT 0（`03-compileall.log`）。
- 行为脚本 B1–B7 全过；同脚本在基准提交上 B1 即 `UNIQUE constraint failed`（`04`/`05`）。
- patch 在全新 base worktree 上 `git apply --check` 通过并测试通过（`06`）；范围与工作区干净（`07`）。

## 假设与已知边界
- 构造后直接给**主键字段**（非 `pk` property）赋一个恰好等于 default 生成值的值，仍会被视为 default 生成；属值相同的语义歧义，不影响 issue 复现路径。
- 环境为 Python 3.11.2 + asgiref 3.2.10/pytz 2019.3/sqlparse 0.3.1 + SQLite 3.40.1；Django 3.0 官方支持到 3.8，本环境实测目标套件通过。
- 未读取/推断隐藏验收测试；未检索上游修复 PR 或 base 之后提交。
