"""Acceptance checks AC-1..AC-8 for SB-25 / pydata/xarray#2840.

Run from the xarray checkout root with the source under test on sys.path.
"""

import inspect
import time

import numpy as np

from xarray import DataArray
from xarray.testing import assert_identical


def main() -> None:
    started = time.time()

    # AC-1: original issue reproduction, dictionary form.
    empty = np.zeros((2, 2))
    da = DataArray(
        empty,
        dims=["dim1", "method"],
        coords={"dim1": ["x", "y"], "method": ["a", "b"]},
    )
    actual = da.loc[dict(dim1="x", method="a")]
    expected = da.sel({"dim1": "x", "method": "a"})
    assert_identical(actual, expected)
    assert actual.dims == ()
    assert float(actual) == 0.0
    print("AC-1 OK: original dictionary-form reproduction")

    # AC-2: positional form and Ellipsis.
    assert_identical(da.loc["x", "a"], expected)
    assert_identical(da.loc[..., "a"], da.sel({"method": "a"}))
    print("AC-2 OK: positional and Ellipsis forms")

    # AC-3: every dimension name that collides with a DataArray.sel argument.
    for name in ("method", "tolerance", "drop", "indexers"):
        arr = DataArray(
            np.arange(4).reshape(2, 2),
            dims=["dim1", name],
            coords={"dim1": ["x", "y"], name: ["a", "b"]},
        )
        assert_identical(
            arr.loc[{"dim1": "x", name: "a"}],
            arr.sel({"dim1": "x", name: "a"}),
        )
        assert_identical(arr.loc["x", "a"], arr.sel({"dim1": "x", name: "a"}))
    print("AC-3 OK: method/tolerance/drop/indexers dimension names")

    # AC-4: .sel named arguments still interpolate, signature is unchanged.
    s = DataArray([0.0, 1.0], dims="x", coords={"x": [0.0, 2.0]})
    assert float(s.sel(x=0.4, method="nearest")) == 0.0
    assert float(s.sel(x=1.6, method="nearest")) == 1.0
    assert float(s.sel(x=0.4, method="pad")) == 0.0
    assert float(s.sel(x=0.4, tolerance=0.5, method="nearest")) == 0.0
    sig = inspect.signature(DataArray.sel)
    params = list(sig.parameters)
    assert params == [
        "self",
        "indexers",
        "method",
        "tolerance",
        "drop",
        "indexers_kwargs",
    ], params
    print("AC-4 OK: .sel signature and interpolation behaviour unchanged")

    # AC-5: Dataset.loc comparison.
    ds = da.to_dataset(name="v")
    assert_identical(
        ds.loc[{"dim1": "x", "method": "a"}],
        ds.sel({"dim1": "x", "method": "a"}),
    )
    print("AC-5 OK: Dataset.loc comparison")

    # AC-6: .loc assignment path is unchanged.
    assigned = da.copy(deep=True)
    assigned.loc[{"dim1": "x", "method": "a"}] = 7.0
    assert float(assigned.sel({"dim1": "x", "method": "a"})) == 7.0
    print("AC-6 OK: .loc assignment path")

    # AC-7: ordinary label indexing regressions.
    arr = DataArray(
        np.arange(10),
        dims="x",
        coords={"x": list("abcdefghij")},
    )
    assert_identical(arr.loc["b"], arr.sel(x="b"))
    assert_identical(arr.loc[{"x": "b"}], arr.sel(x="b"))
    assert_identical(arr.loc[:"c"], arr[0:3])
    assert_identical(arr.loc[["a", "b", "c"]], arr[0:3])
    arr2 = DataArray(
        np.arange(40).reshape(10, 4),
        dims=["x", "y"],
        coords={"x": list("abcdefghij"), "y": np.arange(4)},
    )
    assert_identical(arr2.loc[:, 1:2], arr2[:, 1:3])
    assert_identical(arr2.loc["b", ...], arr2[1])
    arr3 = DataArray(
        np.arange(12).reshape(3, 4),
        dims=["x", "y"],
    )
    assert_identical(arr3.loc[0, 0], arr3[0, 0])
    arr3.loc[0] = 0
    t = np.array(["2017-09-05T12", "2017-09-05T15"], dtype="datetime64[ns]")
    tarr = DataArray(np.ones(t.shape), dims=("time",), coords=(t,))
    assert_identical(tarr.loc[{"time": t[0]}], tarr[0])
    print("AC-7 OK: ordinary label indexing and assignment")

    print("AC-1..AC-7 OK in %.2fs" % (time.time() - started))


if __name__ == "__main__":
    main()
