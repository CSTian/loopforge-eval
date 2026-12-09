# SB-30 notes

## 关键决策
- 只改 2 处判断：`clone()` 用 `isinstance(estimator, type)` 把类对象归入既有非 estimator 分支；
  `get_params(deep=True)` 跳过类值的嵌套展开。未改签名/返回类型/异常类型。
- 类参数走 `clone(x, safe=False) -> copy.deepcopy`，对类返回同一对象，满足身份保持。
- 顶层 `clone(Class)`（safe=True）仍抛 `TypeError`，保持基线语义。
- 新增 2 个回归测试，复用 `T`/`assert_raises`，未改任何既有测试。
- 不写 changelog（需求许可），保持 diff 最小。

## 验证
- 隔离逻辑探针（`evidence/probe_sb30.py`）加载 base 与修复后的真实 `base.py`：
  base 复现 `TypeError: get_params() missing 1 required positional argument: 'self'`，
  修复后 9 项 clone/get_params 检查全部通过（含容器、嵌套展开、buggy estimator）。
- `py_compile`、79 列行宽、尾随空白检查通过；patch 在干净 base worktree 上
  `git apply --check` 与实际应用均成功。
- diff 仅 `sklearn/base.py`、`sklearn/tests/test_base.py`；工作区干净；1 个提交。

## 未完成 / 失败尝试
- 官方 `pytest sklearn/tests/test_base.py` 未运行：无 `pytest`，且 0.21.dev0 的 C 扩展
  未为 Python 3.11 构建；官方 issue 复现脚本同样因 `_check_build` 未编译失败。
  `tests_pass` 记为 `null`，未伪报通过。
- 无法安装/构建历史版本依赖（无 pip，Python 3.11 不兼容旧 Cython/C 扩展）。
## 假设与风险
- A1：SB-30 = `scikit-learn__scikit-learn-12585`，base `bfc4a566...`，issue #12521。
- A2：`tasks/SB-30/task-brief.md` 缺失，按 `requirement.md`+`design.md` 实施并显式声明。
- A3：未读取隐藏测试、未查看修复 PR #12585 或 base 之后提交。
- A4：`isinstance(x, type)` 不覆盖 Py2 旧式类；harness 为 Py3.6，无影响。
- 风险：本地未跑官方套件，最终以 SWE-bench harness 的 F2P/P2P 结果为准。
- probe 只覆盖 `base.py` 纯 Python 逻辑，不覆盖完整 StandardScaler 导入与全套测试。
