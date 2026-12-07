# SB-01 (django__django-11179) — notes

## 决策
- 修复点在 `django/db/models/deletion.py` 快删分支：`delete_batch()` 之后补
  `setattr(instance, model._meta.pk.attname, None)`，与慢删分支保持一致（1 行）。
- 新增 `delete.tests.FastDeleteTests.test_fast_delete_sets_pk_to_none`。

## 显式假设
- 回归测试用 `Base` 模型：issue 场景里的 `M2MTo` 因有 M2M 关系**不可**快删，
  用它测不到快删分支。已用临时调试测试确认 `Base` 的 `can_fast_delete=True`。
- 多对象 `QuerySet.delete()` 的快删聚合路径不在本次范围（原 PR 也只改单实例分支）。

## 证据
- red：`AssertionError: 1 is not None`（`evidence/01-tests.txt`）
- green：`Ran 1 test ... OK`
- 回归：`delete delete_regress model_inheritance signals many_to_many` → 147 tests OK (skipped=3)

## 风险 / 未做
- 未运行 django 全量测试（时间预算），只跑受影响的 5 个 app 标签。
- 隐藏验收测试不可见；本报告 `acceptance` 为 null。
