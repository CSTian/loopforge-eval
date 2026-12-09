# SB-26 实现说明（notes）

## 假设
- `tasks/SB-26/task-brief.md` 在仓库快照中不存在（`tasks/` 只有 SB-01…SB-05）。按“合理假设 + 显式声明”继续，以 `requirement.md` / `design.md` 为需求基线；issue 行为来自 requirement.md 附录。
- 未读取或推断隐藏验收测试；未检索/查看上游修复 PR 及 base 之后的提交。
- 未 chunk 的懒加载 Dataset 的 `.chunks`/`.chunksizes` 应保持 `Frozen({})`，不返回后端磁盘 chunks，也不改为 `None`。
- zarr 后端的变量 `_data` 是 xarray 索引包装器、不暴露 `.chunks`，因此修复后仍返回空映射。

## 实现
- `xarray/core/common.py::get_chunksizes`：`hasattr(v.data, "chunks")` → `hasattr(v._data, "chunks")`，避免 `np.asarray` 物化懒加载数据。
- `xarray/core/variable.py::Variable.chunksizes`：`self.data.chunks` → `self._data.chunks`，与判断条件一致。
- `xarray/tests/test_dataset.py` 新增 `test_chunks_does_not_load_data`，复用 `InaccessibleVariableDataStore`（读取即抛 `UnexpectedDataAccess`），不依赖 zarr/dask。

## 环境
- Python 3.11.2；新建 `/workspace/.venv`；numpy 1.26.4、pandas 1.5.3、pytest 7.4.4、dask 2023.5.0、zarr 2.16.1、scipy 1.10.1。
- 初始 pip 受 PEP668 与默认源下载停滞影响，改用镜像源安装；属环境问题，不是代码失败。
- netCDF4 1.6.3 的 NCZarr 元数据与 zarr 2.16 不兼容（`TestNCZarr::test_open_nczarr` KeyError），与本次改动无关；卸载 netCDF4 后该测试 skip，netCDF 路径由 scipy 覆盖。

## 验证
- 修复前新测试 exit 1（`UnexpectedDataAccess`），修复后 exit 0。
- `test_dataset.py`：1303 passed, 136 skipped, 1 xfailed, 5 xpassed, exit 0。
- `test_dask.py`：215 passed, 4 skipped, 1 xfailed, exit 0（含 `test_unify_chunks` 冲突检测）。
- `test_variable.py` + `test_dataarray.py`：1522 passed, 157 skipped, 20 xfailed, 25 xpassed, exit 0。
- `test_backends.py -k "zarr or chunks"`：232 passed, 20 skipped, 2 xfailed, 4 xpassed, exit 0。
- 本地真实 zarr 存储：阻断 `zarr.Array.__getitem__` 后访问 `.chunks`/`.chunksizes` 仍成功，exit 0。
- `patch.diff` 在干净 base worktree 上 `git apply --check` 通过，应用后新测试通过。

## 失败/未测
- lint/类型检查未运行，`run-report.json` 记 `null`。
- 未读取隐藏验收测试或上游修复 PR。
