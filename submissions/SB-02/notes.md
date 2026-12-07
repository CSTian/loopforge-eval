# SB-02 (pydata__xarray-3677) — notes

## 决策
- `xarray/core/merge.py::dataset_merge_method` 开头把 `DataArray` 归一化为
  `other.to_dataset()`，函数内局部 import 以避免 core ↔ dataarray 循环依赖。
- 新增 `TestMergeMethod.test_merge_dataarray`：合并成功、冲突抛 `MergeError`、
  未命名 DataArray 抛 `ValueError`（仍由 `to_dataset(name=...)` 的既有校验兜底）。

## 显式假设
- 只处理 `Dataset.merge(DataArray)`；`merge()` 顶层函数与 `xr.combine_by_coords`
  的同类输入不在本次范围（manifest 标注 1 文件 1 行）。
- 局部 import 是最小改动；把 import 提到模块顶部会触发循环依赖。

## 证据
- red：`AttributeError: 'DataArray' object has no attribute 'items'`
  （`merge` 把 DataArray 当 Mapping 处理）
- green：`1 passed`
- 回归：`test_merge.py + test_combine.py` → 99 passed, 1 skipped, 1 xfailed

## 风险 / 未做
- 未跑 xarray 全量测试；`black --check` 在该基线对既有代码本就失败（非本次引入）。
- `acceptance` 为 null：隐藏 harness 不可用。
