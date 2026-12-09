# SB-14 实现备注

## 关键决策
- 只改 `astropy/io/ascii/html.py`（+4 行）：`HTML.write()` 补 `self.data.cols = cols` 与
  `self.data._set_col_formats()`；多维列拆分出的 `new_col` 复制 `col.info.format`。
- 复用 `BaseData._set_col_formats()`，格式串/可调用对象/`None` 语义与其他 ASCII writer 一致，
  不在 HTML 内重复实现 `formats` 逻辑，也不改 `core.py` / `ui.py` / `pprint.py` / `table/**`。
- 格式发生在 `iter_str_vals()`，随后才走 `fill_values` 替换与 `escape_xml`/bleach，顺序不变。
- 新增 6 个测试（5 个 formats + 1 个直接 `info.format` 回归），只追加，不改既有断言。

## 显式假设
- `tasks/SB-14/task-brief.md` 在冻结仓库中不存在，需求基线采用 `requirement.md`
  （issue `astropy/astropy#13451` 原文 + base 源码核对）；未读取修复 PR、base 之后提交或隐藏测试。
- FR-3（多维列逐元素格式化）由 `formats` 对列生效的契约推导；实测与 CSV/RST 语义一致。
- 非法的 `formats` 值会经 `ColumnInfo.format` setter 抛 `ValueError`，与其他 writer 一致。

## 环境与验证
- CPython 3.10.22（`/workspace/.venv310`），numpy 1.22.4、pyerfa 2.0.0.1、bleach 4.1.0，
  editable 构建；运行前统一 `SETUPTOOLS_SCM_PRETEND_VERSION=5.1.dev0`（shallow 仓库避免 scm warning）。
- 改前 5 个新测试 failed、验收脚本 FAIL；改后 6 个新测试 passed，验收 AC-1..6 全过。
- `test_html.py`：30 passed / 1 skipped。全 ASCII 套件：1 failed / 842 passed / 20 skipped /
  6 xfailed；唯一失败 `test_read.py::test_convert_overflow[False]` 在 base 上同样失败（见 02-ascii-tests-base.txt）。
- 6 个无 formats golden 修复前后逐字节一致（sha256 相同）；flake8 exit 0。
- 范围：`git diff --name-only base..HEAD` 仅 `html.py` + `test_html.py`；工作区干净；
  commit `80ad9f8`；`patch.diff` 可在 pristine base 上 `git apply --check`。

## 风险 / 未完成项
- 已知既有失败非本改动引入，已给出 base/patched 对照；未尝试修复（超出范围）。
- 写入 `col.info.format` 会作用到列对象，与其他 writer 既有行为一致；未额外规避。
- 无未完成需求项；未发现需要人工决策的问题。
