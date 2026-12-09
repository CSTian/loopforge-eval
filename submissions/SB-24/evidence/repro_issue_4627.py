"""A1/A2: issue #4627 reproduction and attrs identity isolation."""

import xarray as xr

xds1 = xr.Dataset(attrs={"a": "b"})
xds2 = xr.Dataset(attrs={"a": "c"})
xds3 = xr.merge([xds1, xds2], combine_attrs="override")

# A1: override keeps the first object's attrs values.
assert xds3.attrs == {"a": "b"}, xds3.attrs

# A1/FR-2: mutating the result must not leak into the inputs.
xds3.attrs["a"] = "d"
assert xds1.attrs == {"a": "b"}, xds1.attrs
assert xds2.attrs == {"a": "c"}, xds2.attrs
assert xds3.attrs == {"a": "d"}, xds3.attrs

# A2: the result must own its attrs dict, not alias either input.
assert xds3.attrs is not xds1.attrs
assert xds3.attrs is not xds2.attrs

print("PASS: A1/A2 attrs values preserved and isolated from all inputs")
print("  input1.attrs =", xds1.attrs)
print("  input2.attrs =", xds2.attrs)
print("  result.attrs =", xds3.attrs)
