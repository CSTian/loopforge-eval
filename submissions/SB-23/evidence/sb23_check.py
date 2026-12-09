import numpy as np
import pandas as pd
import xarray as xr
from xarray.testing import assert_identical

checks = []

def check(name, fn):
    try:
        fn()
    except Exception as exc:
        checks.append((name, False, f"{type(exc).__name__}: {exc}"))
    else:
        checks.append((name, True, "ok"))

# AC-1 / AC-2: issue MCVE
def mcve():
    arr = xr.DataArray(np.arange(3), coords=[("x", [0, 1, 2])])
    data = xr.Dataset({"a": arr, "b": arr})
    stacked = data.to_stacked_array("y", sample_dims=["x"])
    assert stacked.indexes["y"].nlevels == 1, stacked.indexes["y"].nlevels
    unstacked = stacked.to_unstacked_dataset("y")
    assert_identical(data, unstacked)
    assert "y" not in unstacked.coords, list(unstacked.coords)
check("MCVE 2 vars / default names", mcve)

# single variable
def single():
    arr = xr.DataArray(np.arange(3), coords=[("x", [0, 1, 2])])
    data = xr.Dataset({"a": arr})
    out = data.to_stacked_array("y", ["x"]).to_unstacked_dataset("y")
    assert_identical(data, out)
check("single variable", single)

# custom new_dim / variable_dim + level by name
def custom():
    arr = xr.DataArray(np.arange(3), coords=[("x", [0, 1, 2])])
    data = xr.Dataset({"a": arr, "b": arr})
    st = data.to_stacked_array("features", ["x"], variable_dim="var")
    assert st.indexes["features"].nlevels == 1
    assert_identical(data, st.to_unstacked_dataset("features"))
    assert_identical(data, st.to_unstacked_dataset("features", level="var"))
check("custom new_dim/variable_dim + level name", custom)

# AC-3: one sample selected
def isel_one():
    arr = xr.DataArray(np.arange(3), coords=[("x", [0, 1, 2])])
    data = xr.Dataset({"a": arr, "b": arr})
    st = data.to_stacked_array("y", ["x"])
    assert_identical(data.isel(x=0), st.isel(x=0).to_unstacked_dataset("y"))
    assert_identical(data.isel(x=0), st[0].to_unstacked_dataset("y"))
check("select one sample (isel/positional)", isel_one)

# AC-4: mixed dimensions must not regress
def mixed():
    a = xr.DataArray(
        np.arange(6).reshape(2, 3),
        coords=[("x", [0, 1]), ("y", ["u", "v", "w"])],
    )
    b = xr.DataArray(np.arange(2), coords=[("x", [0, 1])])
    data = xr.Dataset({"a": a, "b": b})
    st = data.to_stacked_array("features", ["x"])
    assert st.indexes["features"].nlevels == 2
    assert_identical(data, st.to_unstacked_dataset("features"))
    # "just one sample" existing pattern
    assert_identical(data.isel(x=0), st.isel(x=0).to_unstacked_dataset("features"))
check("mixed dimensions regression", mixed)

# multi-level explicit level name (variable) and level index 0
def mixed_level():
    a = xr.DataArray(
        np.arange(6).reshape(2, 3),
        coords=[("x", [0, 1]), ("y", ["u", "v", "w"])],
    )
    b = xr.DataArray(np.arange(2), coords=[("x", [0, 1])])
    data = xr.Dataset({"a": a, "b": b})
    st = data.to_stacked_array("features", ["x"])
    assert_identical(data, st.to_unstacked_dataset("features", level="variable"))
    assert_identical(data, st.to_unstacked_dataset("features", level=0))
check("multi-level explicit level variants", mixed_level)

# string dtype preserved
def string_dtype():
    arr = xr.DataArray(np.array(["a", "b", "c"]), coords=[("x", [0, 1, 2])])
    data = xr.Dataset({"a": arr, "b": arr})
    st = data.to_stacked_array("y", ["x"])
    out = st.to_unstacked_dataset("y")
    assert_identical(data, out)
    assert out["a"].dtype == data["a"].dtype
check("string dtype preserved", string_dtype)

# two sample dimensions, no extra stacked dim
def two_sample():
    arr = xr.DataArray(
        np.arange(6).reshape(2, 3), coords=[("x", [0, 1]), ("t", [10, 11, 12])]
    )
    data = xr.Dataset({"a": arr, "b": arr})
    st = data.to_stacked_array("y", ["x", "t"])
    assert st.indexes["y"].nlevels == 1
    out = st.to_unstacked_dataset("y")
    assert_identical(data, out)
check("two sample dims", two_sample)

# non-MultiIndex dim keeps ValueError message
def err_value():
    data = xr.DataArray([0, 1], dims="x", coords={"x": [0, 1]})
    try:
        data.to_unstacked_dataset("x", 0)
    except ValueError as exc:
        assert str(exc) == "'x' is not a stacked coordinate", str(exc)
    else:
        raise AssertionError("ValueError not raised")
check("non-stacked coordinate ValueError", err_value)

# invalid level keeps original error type
def err_level():
    arr = xr.DataArray(np.arange(3), coords=[("x", [0, 1, 2])])
    data = xr.Dataset({"a": arr, "b": arr})
    st = data.to_stacked_array("y", ["x"])
    try:
        st.to_unstacked_dataset("y", level=5)
    except IndexError:
        pass
    else:
        raise AssertionError("IndexError not raised")
check("invalid level IndexError", err_level)

print(f"xarray {xr.__version__} | numpy {np.__version__} | pandas {pd.__version__}")
print("=" * 64)
failed = 0
for name, ok, detail in checks:
    print(f"{'PASS' if ok else 'FAIL'}  {name}: {detail}")
    failed += not ok
print("=" * 64)
print(f"{len(checks) - failed} passed, {failed} failed, {len(checks)} total")
raise SystemExit(1 if failed else 0)
