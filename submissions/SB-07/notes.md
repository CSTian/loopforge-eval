# SB-07 实现说明

## 决策
- 采用 design.md §3.1 的最小修复：`Field.__deepcopy__` 增加 `result.error_messages = self.error_messages.copy()`，实现字典级隔离。
- 仅改 `django/forms/fields.py` 与 `tests/forms_tests/tests/test_forms.py`；新增 3 个回归测试，未删除、跳过或弱化任何既有测试。
- `patch.diff` 由 `06909fe..HEAD` 生成，并已在全新 base worktree 上 `git apply --check` 验证可干净应用。

## 验证（真实观测）
- 3 个新测试：`Ran 3 tests ... OK`，exit 0（evidence/01）。
- 将 `fields.py` 临时还原到 base、保留新测试：`FAILED (failures=5)`，exit 1（evidence/02），证明测试有区分力。
- `forms_tests` 全量：`Ran 649 tests ... OK (skipped=8)`，exit 0（evidence/03）。
- 独立 AC-1..AC-4 脚本：`all acceptance checks passed`，exit 0（evidence/04）。
- 范围仅 `django/forms/fields.py`、`tests/forms_tests/tests/test_forms.py`；upstream worktree clean（evidence/06）。

## 假设与限制
- A1：任务书 `tasks/SB-07/task-brief.md` 在仓库各分支不存在；以 `requirement.md` / `design.md` 为准（issue 原文来自同 instance/base 的 `problem_statement`）。
- A3：环境为 Python 3.11.2，Django 3.1 官方支持到 3.9；依赖 pytz/sqlparse/asgiref 放在仓库外 `.agentflow/tmp/pydeps`，经 `PYTHONPATH` 引用，`forms_tests` 实测通过。
- A4：未修改允许路径之外的文件。
- FR-8：采用字典浅复制；若某消息值本身是可变容器，该容器仍与原字段共享引用。issue 的“按表单实例替换/删除消息键”场景已覆盖；未对值做 deepcopy，以避免改变 lazy 翻译对象与自定义消息对象。
- lint：flake8/isort 未安装，结果记 `null`，未伪造。
- 合规：未读取修复 PR、base 之后提交或隐藏验收测试；未把上游源码/`.git` 提交进 `loopforge-eval`。
