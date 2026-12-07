# SB-04 (scikit-learn__scikit-learn-14141) — notes

## 决策
- `sklearn/utils/_show_versions.py::_get_deps_info()` 的依赖列表加入 `"joblib"`，
  `sklearn.show_versions()` 即会打印 joblib 版本（1 行）。
- 测试：`test_show_versions.py::test_get_deps_info` 增加 `assert 'joblib' in deps_info`。

## 显式假设
- 只补 joblib；threadpoolctl 在 base commit（0.22.dev0）尚不是运行时依赖，未加。
- 版本获取复用既有 `module.__version__`，joblib 0.14.1 具备该属性。

## 证据
- red：`AssertionError: assert 'joblib' in {...}`（`evidence/01-tests.txt`）
- green：3 passed；`show_versions()` 输出含 `joblib: 0.14.1`
- 回归：`sklearn/utils/tests` → 348 passed, 6 skipped

## 风险 / 未做
- 该 0.22.dev0 树需就地 Cython 构建（`python setup.py build_ext --inplace`，
  产物 50 个 `.so`，均被 .gitignore 覆盖，未进 patch）。
- 未跑 sklearn 全量测试（成本高），只跑 utils 子包。
- `acceptance` 为 null：隐藏 harness 不可用。
