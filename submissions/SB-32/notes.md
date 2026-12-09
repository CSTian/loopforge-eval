# SB-32 实现说明（sphinx-doc__sphinx-8459）

## 关键决策

- 核心修复：`sphinx/ext/autodoc/typehints.py::record_typehints()` 把
  `autodoc_type_aliases` 传给 `inspect.signature()`，使 description 模式与 signature
  模式走同一条别名解析/字符串化路径（1 行）。
- 兼容补充：`sphinx/util/inspect.py::signature()` 在原 `get_type_hints()` 异常路径上保留
  原始注解，并仅在 `type_aliases` 非空时把匹配的原始字符串替换为别名文本。原因是本工作区
  Python 3.11 会对带点别名值二次求值并抛 `NameError`（3.8 返回 `ForwardRef`，该分支为 no-op）。
- 测试：新增独立 fixture `tests/roots/test-ext-autodoc/target/type_aliases.py` 与
  `tests/test_ext_autodoc_type_aliases.py`，覆盖参数/返回别名、issue 原文
  `types.JSONObject` 保真、signature 模式一致性、无别名回归；未修改既有 fixture/index.rst。
- 未新增配置、未改事件契约、未改 `signature`/`none` 的格式化路径；未读取隐藏测试或上游修复 PR。

## 显式假设
- 隐藏评测使用 SWE-bench 官方 Python 3.8 镜像；`inspect.py` 的兼容分支在该环境为 no-op。
- 本地解释器为 Python 3.11（系统无 pip/py3.8），依赖安装到 `/tmp`，不进入任何仓库。
- 未更新 `CHANGES`：属可选项，保持最小 diff。

## 验证与诚实记录

- 新增测试：base worktree 上 3 failed / 1 passed（红），修复后 4 passed（绿）。
- 既有 alias/description 定向测试 3 passed；无别名用例 1 passed。
- `compileall` 与 `flake8` exit 0。
- 全量 `tests/test_ext_autodoc*.py`：118 passed, 4 failed, 1 skipped。4 个失败在
  未修改源码的 base 上完全相同（`test_autodoc_special_members`、`test_enum_class`、
  `test_coroutine`、`test_autodoc_typehints_signature`），属 Python 3.11 与 Sphinx 3.4
  的既有不兼容（如 `Optional[Any]` 被 3.11 解析为 `Any`），不是本补丁回归；已存证据对比。
- `patch.diff` 仅含 4 个允许路径文件，可在干净 base 上 `git apply --check`。
