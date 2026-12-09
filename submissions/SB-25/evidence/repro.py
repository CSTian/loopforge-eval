"""Minimal reproduction for SB-25 / pydata/xarray#2840.

Run from the xarray checkout root with the repaired or base source on sys.path.
Exits 0 on success and prints a short OK summary; raises on failure.
"""

import numpy as np

from xarray import DataArray
from xarray.testing import assert_identical


def main() -> None:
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

    # positional form and Ellipsis
    assert_identical(da.loc["x", "a"], expected)
    assert_identical(da.loc[..., "a"], da.sel({"method": "a"}))

    print("SB-25 reproduction OK:", repr(actual))


if __name__ == "__main__":
    main()
