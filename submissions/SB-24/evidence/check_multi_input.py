"""A4: with 3+ inputs, override takes the first attrs and isolates all inputs."""

import xarray as xr

ds1 = xr.Dataset({"x": 1}, attrs={"a": "b"})
ds2 = xr.Dataset({"y": 2}, attrs={"a": "c"})
ds3 = xr.Dataset({"z": 3}, attrs={"b": "z"})
result = xr.merge([ds1, ds2, ds3], combine_attrs="override")

assert result.attrs == {"a": "b"}, result.attrs
for other in (ds1, ds2, ds3):
    assert result.attrs is not other.attrs

result.attrs["a"] = "d"
result.attrs["new"] = 1
assert ds1.attrs == {"a": "b"}, ds1.attrs
assert ds2.attrs == {"a": "c"}, ds2.attrs
assert ds3.attrs == {"b": "z"}, ds3.attrs

print("PASS: A4 first-object attrs preserved, all 3 inputs isolated")
print("  result.attrs =", result.attrs)
