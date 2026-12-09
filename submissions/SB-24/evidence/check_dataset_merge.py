"""A3: Dataset.merge() override path must also isolate attrs."""

import xarray as xr

ds1 = xr.Dataset({"x": 1}, attrs={"a": "b"})
ds2 = xr.Dataset({"y": 2}, attrs={"a": "c"})
merged = ds1.merge(ds2)

assert merged.attrs == {"a": "b"}, merged.attrs
assert merged.attrs is not ds1.attrs
assert merged.attrs is not ds2.attrs

merged.attrs["a"] = "d"
assert ds1.attrs == {"a": "b"}, ds1.attrs
assert ds2.attrs == {"a": "c"}, ds2.attrs
assert merged.attrs == {"a": "d"}, merged.attrs

# Dataset.update() shares the same override helper: result owns its attrs.
target = xr.Dataset({"x": 1}, attrs={"a": "b"})
target.update(xr.Dataset({"y": 2}, attrs={"a": "c"}))
assert target.attrs == {"a": "b"}, target.attrs
target.attrs["a"] = "d"
assert ds2.attrs == {"a": "c"}, ds2.attrs

print("PASS: A3 Dataset.merge/Dataset.update attrs isolated")
print("  ds1.attrs =", ds1.attrs)
print("  ds2.attrs =", ds2.attrs)
print("  merged.attrs =", merged.attrs)
