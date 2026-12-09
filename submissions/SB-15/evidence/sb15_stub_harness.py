#!/usr/bin/env python3
"""Logic-level harness for SB-15 (astropy__astropy-7336).

This harness loads the *real* astropy/units/decorators.py source file from a
given path, but supplies lightweight stand-ins for astropy's runtime objects
(Unit / Quantity / UnitsError / add_enabled_equivalencies / wraps / isiterable).
It therefore exercises the decorator's real control flow -- including argument
binding, annotation handling, parameter validation, and the return-annotation
branch -- without requiring a build of 2018-era astropy.

It is NOT a substitute for running astropy's own test suite. Evidence produced
by this script must be labelled "logic-level stub", never "astropy tests pass".

Usage:
    python3 sb15_stub_harness.py --source <decorators.py> \
        --variant base|fixed --package <unique_pkg_name>

Exit code 0 means all scenarios matched the expectations for the variant.
"""

import argparse
import contextlib
import importlib
import os
import shutil
import sys
import tempfile
import traceback


STUB_WRAPS = '''\
import functools


def wraps(wrapped, assigned=functools.WRAPPER_ASSIGNMENTS,
          updated=functools.WRAPPER_UPDATES):
    return functools.wraps(wrapped, assigned=assigned, updated=updated)
'''

STUB_MISC = '''\
def isiterable(obj):
    try:
        iter(obj)
    except TypeError:
        return False
    else:
        return not isinstance(obj, str)
'''

STUB_CORE = '''\
import contextlib


class UnitsError(Exception):
    pass


class Unit:
    def __init__(self, name):
        if isinstance(name, Unit):
            name = name.name
        self.name = name

    def __repr__(self):
        return "Unit({0!r})".format(self.name)

    def __str__(self):
        return self.name

    def is_equivalent(self, other, equivalencies=None):
        return self.name.split("^")[0] in _EQUIV.get(other.name.split("^")[0], set())

    @classmethod
    def _from_physical_type_id(cls, physical_type_id):
        return cls(str(physical_type_id))


class Quantity:
    def __init__(self, value, unit):
        self.value = value
        self.unit = unit
        self.to_calls = []

    def to(self, target):
        self.to_calls.append(target)
        ratio = _RATIO.get((self.unit.name, target.name), 1.0)
        return Quantity(self.value * ratio, target)

    def __repr__(self):
        return "Quantity({0!r}, {1!r})".format(self.value, self.unit.name)


# crude equivalence groups for the units used by the scenarios
_EQUIV = {
    "arcsec": {"arcsec", "deg"},
    "deg": {"arcsec", "deg"},
    "V": {"V"},
    "km": {"km"},
    "m": {"km", "m"},
}

# conversion factors for quantity.to(target)
_RATIO = {
    ("arcsec", "deg"): 1.0 / 3600.0,
    ("deg", "deg"): 1.0,
    ("V", "V"): 1.0,
    ("km", "m"): 1000.0,
}


@contextlib.contextmanager
def add_enabled_equivalencies(equivalencies):
    yield
'''

STUB_PHYSICAL = "_unit_physical_mapping = {}\n"


def build_package(pkg_root, pkg_name, source):
    pkg = os.path.join(pkg_root, pkg_name)
    units = os.path.join(pkg, "units")
    utils = os.path.join(pkg, "utils")
    os.makedirs(units)
    os.makedirs(utils)
    with open(os.path.join(pkg, "__init__.py"), "w") as f:
        f.write("")
    with open(os.path.join(utils, "__init__.py"), "w") as f:
        f.write("")
    with open(os.path.join(utils, "decorators.py"), "w") as f:
        f.write(STUB_WRAPS)
    with open(os.path.join(utils, "misc.py"), "w") as f:
        f.write(STUB_MISC)
    with open(os.path.join(units, "__init__.py"), "w") as f:
        f.write("")
    with open(os.path.join(units, "core.py"), "w") as f:
        f.write(STUB_CORE)
    with open(os.path.join(units, "physical.py"), "w") as f:
        f.write(STUB_PHYSICAL)
    with open(os.path.join(units, "decorators.py"), "w") as f:
        f.write(source)


def run_checks(module, pkg_name):
    u = importlib.import_module(pkg_name + ".units.core")
    quantity_input = module.quantity_input
    results = []

    def check(name, fn, expected_exc=None, extra=None):
        try:
            value = fn()
        except BaseException as exc:  # noqa: BLE001 - we classify everything
            if expected_exc is not None and isinstance(exc, expected_exc):
                results.append((name, "expected-exception", type(exc).__name__))
                return
            results.append((name, "FAIL", "{0}: {1}".format(
                type(exc).__name__, exc)))
            return
        if expected_exc is not None:
            results.append((name, "FAIL", "expected {0}, no exception".format(
                expected_exc.__name__)))
            return
        if extra is not None:
            try:
                ok, detail = extra(value)
            except BaseException as exc:  # noqa: BLE001
                results.append((name, "FAIL", "extra check raised {0}: {1}".format(
                    type(exc).__name__, exc)))
                return
            results.append((name, "PASS" if ok else "FAIL", detail))
            return
        results.append((name, "PASS", repr(value)))

    # AC-1: constructor with -> None annotation
    def ac1():
        class PoC(object):
            @quantity_input
            def __init__(self, voltage: u.Unit("V")) -> None:
                self.voltage = voltage

        return PoC(u.Quantity(1.0, u.Unit("V")))
    check("AC-1 constructor -> None", ac1,
          extra=lambda v: (v.voltage.unit.name == "V", "voltage unit=" + v.voltage.unit.name))

    # AC-2: plain function with -> None annotation
    def ac2():
        @quantity_input
        def no_return(x: u.Unit("arcsec")) -> None:
            return None

        return no_return(u.Quantity(1.0, u.Unit("arcsec")))
    check("AC-2 function -> None", ac2,
          extra=lambda v: (v is None, "returned {0!r}".format(v)))

    # AC-3: kwargs decorator form + -> None
    def ac3():
        class PoC(object):
            @quantity_input(voltage=u.Unit("V"))
            def __init__(self, voltage) -> None:
                self.voltage = voltage

        return PoC(u.Quantity(2.0, u.Unit("V")))
    check("AC-3 kwargs decorator -> None", ac3,
          extra=lambda v: (v.voltage.unit.name == "V", "voltage unit=" + v.voltage.unit.name))

    # AC-4: existing unit return annotation conversion
    def ac4():
        @quantity_input
        def f(x: u.Unit("arcsec")) -> u.Unit("deg"):
            return x

        return f(u.Quantity(3600.0, u.Unit("arcsec")))
    check("AC-4 -> u.deg conversion", ac4,
          extra=lambda v: (v.unit.name == "deg" and abs(v.value - 1.0) < 1e-12,
                           "value={0} unit={1}".format(v.value, v.unit.name)))

    # AC-5: wrong unit still raises UnitsError
    def ac5():
        @quantity_input
        def f(x: u.Unit("arcsec")):
            return x

        return f(u.Quantity(100.0, u.Unit("km")))
    check("AC-5 wrong unit -> UnitsError", ac5, expected_exc=u.UnitsError)

    # AC-6: bare number still raises TypeError
    def ac6():
        @quantity_input
        def f(x: u.Unit("arcsec")):
            return x

        return f(100.0)
    check("AC-6 non-Quantity -> TypeError", ac6, expected_exc=TypeError)

    # AC-7: no return annotation -> passthrough, no .to() call
    def ac7():
        @quantity_input
        def f(x: u.Unit("arcsec")):
            return x

        return f(u.Quantity(1.0, u.Unit("arcsec")))
    check("AC-7 no return annotation", ac7,
          extra=lambda v: (v.unit.name == "arcsec" and not v.to_calls,
                           "unit={0} to_calls={1}".format(v.unit.name, v.to_calls)))

    # FR-3 / design matrix: -> None must not convert a non-None return value
    def fr3():
        @quantity_input
        def f(x: u.Unit("arcsec")) -> None:
            return x

        return f(u.Quantity(1.0, u.Unit("arcsec")))
    check("FR-3 -> None returning Quantity", fr3,
          extra=lambda v: (v.unit.name == "arcsec" and not v.to_calls,
                           "unit={0} to_calls={1}".format(v.unit.name, v.to_calls)))

    # AC-8 regression sample: None default passes through
    def none_arg():
        @quantity_input
        def f(x: u.Unit("arcsec") = None):
            return x

        return f()
    check("REG None default passthrough", none_arg,
          extra=lambda v: (v is None, "returned {0!r}".format(v)))

    # FR-6: equivalencies form still works
    def equiv_form():
        @quantity_input(equivalencies=[])
        def f(x: u.Unit("arcsec")) -> u.Unit("deg"):
            return x

        return f(u.Quantity(3600.0, u.Unit("arcsec")))
    check("FR-6 equivalencies form", equiv_form,
          extra=lambda v: (v.unit.name == "deg", "unit=" + v.unit.name))

    # FR-8: wraps preserves metadata
    def metadata():
        @quantity_input
        def documented(x: u.Unit("arcsec")):
            """docstring marker"""
            return x

        return (documented.__name__, documented.__doc__)
    check("FR-8 wraps metadata", metadata,
          extra=lambda v: (v == ("documented", "docstring marker"),
                           "name/doc={0!r}".format(v)))

    return results


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--source", required=True)
    parser.add_argument("--variant", required=True, choices=["base", "fixed"])
    parser.add_argument("--package", default=None)
    args = parser.parse_args()

    with open(args.source) as f:
        source = f.read()

    pkg_name = args.package or "astropy_" + args.variant
    tmp = tempfile.mkdtemp(prefix="sb15_stub_")
    try:
        build_package(tmp, pkg_name, source)
        sys.path.insert(0, tmp)
        module = importlib.import_module(pkg_name + ".units.decorators")
        results = run_checks(module, pkg_name)
    finally:
        sys.path.remove(tmp)
        shutil.rmtree(tmp, ignore_errors=True)

    print("variant: {0}".format(args.variant))
    print("source : {0}".format(args.source))
    print("mode   : logic-level stub (real decorators.py control flow, fake units)")
    for name, status, detail in results:
        print("  [{0:<8}] {1}: {2}".format(status, name, detail))

    failed = [r for r in results if r[1] == "FAIL"]
    if failed:
        print("RESULT: {0} scenario(s) did not match {1} expectations".format(
            len(failed), args.variant))
        return 1
    print("RESULT: all scenarios matched {0} expectations".format(args.variant))
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception:  # noqa: BLE001
        traceback.print_exc()
        sys.exit(2)
