# SB-35 实现说明

## 关键决策
- 最小修复：`sphinx/util/docfields.py` 中内联类型参数由 `split(None, 1)` 改为 `rsplit(None, 1)`，在最后一个空白处切分类型与参数名。
- 未改 `sphinx/domains/python.py`：`PyXrefMixin.make_xrefs()` 对完整类型已能正确生成 xref 与标点节点。
- 新增 3 组测试：issue 精确用例、5 个复杂类型参数化、`:var` 共用路径；未删除/弱化任何既有测试。
- 未改 `CHANGES`、CI、依赖锁文件；最终 diff 仅 2 个允许路径文件。

## 显式假设
- Python 参数名是单个 token，类型与参数名边界取 fieldarg 最后一个空白；合法且括号配对时等价于“最后一个顶层空白”。
- `:param dict(str, str):`（只有类型无参数名）及不配对括号不在本次范围。
- 隐藏验收测试未读取、未推断、未运行；最终以第三方 harness 结果为准。

## 验证与环境
- 修复前：新增 7 个测试全部失败（`7 failed`），输出见 `evidence/01-red-test.txt`。
- 修复后：`tests/test_domain_py.py` 52 passed；跨域 JS/C/C++/Napoleon 128 passed；intl docfields 2 passed；compileall exit 0。
- 本机 Python 3.12 无法运行 Sphinx 4.1（`types.Union` 缺失）；使用 `/usr/bin/python3.11` + `sitecustomize` 兼容垫片 + 3.12 venv 的纯 Python site-packages。
- 依赖由缓存 wheel 离线安装到工作区 venv，未修改上游依赖文件；该环境差异已如实记录。

## 风险/未完成
- 未在 Sphinx 官方支持的 Python 3.8/3.9 环境复跑；3.11 上的既有测试与新增测试均通过。
- 共用 `TypedField` 对多词 C 类型（如 `unsigned int`）的切分从“首词类型”变为“末词参数名”，已用 C/JS/Napoleon 回归测试覆盖常见路径。
- 事件为节点级汇总（见 `events.jsonl` 与 `run-report.json` 的 `process.phases`），非逐命令实时采集。
