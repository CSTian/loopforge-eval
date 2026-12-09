"""A5/A6: other combine_attrs modes and empty-attrs boundaries stay unchanged."""

import xarray as xr
from xarray.core.merge import MergeError


def assert_isolated(result, *inputs):
    for other in inputs:
        assert result.attrs is not other.attrs


# A5: drop -> empty, mutable, no input mutation.
i1 = xr.Dataset({"x": 1}, attrs={"a": "b"})
i2 = xr.Dataset({"y": 2}, attrs={"c": "d"})
dropped = xr.merge([i1, i2], combine_attrs="drop")
assert dropped.attrs == {}, dropped.attrs
assert_isolated(dropped, i1, i2)
dropped.attrs["k"] = "v"
assert i1.attrs == {"a": "b"} and i2.attrs == {"c": "d"}

# A5: no_conflicts -> union of attrs, isolated.
i1 = xr.Dataset({"x": 1}, attrs={"a": "b"})
i2 = xr.Dataset({"y": 2}, attrs={"c": "d"})
unioned = xr.merge([i1, i2], combine_attrs="no_conflicts")
assert unioned.attrs == {"a": "b", "c": "d"}, unioned.attrs
assert_isolated(unioned, i1, i2)
unioned.attrs["k"] = "v"
assert i1.attrs == {"a": "b"} and i2.attrs == {"c": "d"}

# A5: identical -> first attrs, isolated.
i1 = xr.Dataset({"x": 1}, attrs={"a": "b"})
i2 = xr.Dataset({"y": 2}, attrs={"a": "b"})
same = xr.merge([i1, i2], combine_attrs="identical")
assert same.attrs == {"a": "b"}, same.attrs
assert_isolated(same, i1, i2)
same.attrs["a"] = "d"
assert i1.attrs == {"a": "b"} and i2.attrs == {"a": "b"}

# A5: conflict error types/messages remain MergeError.
i1 = xr.Dataset({"x": 1}, attrs={"a": "b"})
i2 = xr.Dataset({"y": 2}, attrs={"a": "c"})
for combine_attrs in ("no_conflicts", "identical"):
    try:
        xr.merge([i1, i2], combine_attrs=combine_attrs)
    except MergeError:
        pass
    else:
        raise AssertionError("%s must raise MergeError on conflict" % combine_attrs)

try:
    xr.merge([i1, i2], combine_attrs="not-a-mode")
except ValueError:
    pass
else:
    raise AssertionError("unknown combine_attrs must raise ValueError")

# A6: empty attrs on the first input -> independent empty dict.
e1 = xr.Dataset({"x": 1})
e2 = xr.Dataset({"y": 2}, attrs={"a": "c"})
empty = xr.merge([e1, e2], combine_attrs="override")
assert empty.attrs == {}, empty.attrs
assert_isolated(empty, e1, e2)
empty.attrs["k"] = "v"
assert e1.attrs == {} and e2.attrs == {"a": "c"}

# A6: empty attrs on a later input -> first attrs copied, no error.
n1 = xr.Dataset({"x": 1}, attrs={"a": "b"})
n2 = xr.Dataset({"y": 2})
nonempty = xr.merge([n1, n2], combine_attrs="override")
assert nonempty.attrs == {"a": "b"}, nonempty.attrs
assert nonempty.attrs is not n1.attrs
nonempty.attrs["a"] = "d"
assert n1.attrs == {"a": "b"}

# Shared helper also backs concat(..., combine_attrs="override").
c1 = xr.Dataset({"x": 1}, attrs={"a": "b"})
c2 = xr.Dataset({"x": 2}, attrs={"a": "c"})
concatenated = xr.concat([c1, c2], dim="t", combine_attrs="override")
assert concatenated.attrs == {"a": "b"}, concatenated.attrs
assert concatenated.attrs is not c1.attrs
concatenated.attrs["a"] = "d"
assert c1.attrs == {"a": "b"} and c2.attrs == {"a": "c"}

print("PASS: A5/A6 drop/no_conflicts/identical, conflicts, empty attrs, concat")
print("  unioned.attrs =", unioned.attrs)
print("  empty.attrs =", empty.attrs)
print("  concatenated.attrs =", concatenated.attrs)
