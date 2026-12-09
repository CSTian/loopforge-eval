#!/usr/bin/env python3
"""SB-15 / astropy#7335 acceptance script (real astropy, real units).

Covers AC-1..AC-7 plus FR-3 (literal -> None must not convert a non-None
return value). Each scenario is reported independently; the process exits
non-zero if any scenario fails, so the same script can be run against the
base commit (expected: AC-1/2/3/FR-3 fail with AttributeError) and against
the fixed tree (expected: all pass).

This script is evidence only; it is not part of the upstream patch.
"""

import sys

import astropy.units as u


RESULTS = []


def scenario(name):
    def deco(fn):
        try:
            fn()
        except BaseException as exc:  # noqa: BLE001 - report, don't hide
            RESULTS.append((name, False, "{0}: {1}".format(
                type(exc).__name__, exc)))
        else:
            RESULTS.append((name, True, "ok"))
        return fn
    return deco


@scenario("AC-1 constructor __init__(voltage: u.V) -> None")
def ac1():
    class PoC(object):
        @u.quantity_input
        def __init__(self, voltage: u.V) -> None:
            self.voltage = voltage

    poc = PoC(1. * u.V)
    assert poc.voltage.unit is u.V


@scenario("AC-2 plain function -> None")
def ac2():
    @u.quantity_input
    def no_return(x: u.arcsec) -> None:
        return None

    assert no_return(1. * u.arcsec) is None


@scenario("AC-3 @quantity_input(voltage=u.V) + -> None")
def ac3():
    class PoC(object):
        @u.quantity_input(voltage=u.V)
        def __init__(self, voltage) -> None:
            self.voltage = voltage

    poc = PoC(2. * u.V)
    assert poc.voltage.unit is u.V


@scenario("AC-4 existing -> u.deg conversion")
def ac4():
    @u.quantity_input
    def returns_deg(x: u.arcsec) -> u.deg:
        return x

    out = returns_deg(1. * u.arcsec)
    assert out.unit is u.deg
    assert abs(out.value - (1.0 / 3600.0)) < 1e-15


@scenario("AC-5 wrong unit still raises UnitsError")
def ac5():
    @u.quantity_input
    def f(x: u.arcsec):
        return x

    try:
        f(100. * u.km)
    except u.UnitsError:
        return
    raise AssertionError("expected u.UnitsError")


@scenario("AC-6 bare number still raises TypeError")
def ac6():
    @u.quantity_input
    def f(x: u.arcsec):
        return x

    try:
        f(100.)
    except TypeError:
        return
    raise AssertionError("expected TypeError")


@scenario("AC-7 no return annotation is unchanged")
def ac7():
    @u.quantity_input
    def f(x: u.arcsec):
        return x

    out = f(1. * u.arcsec)
    assert out.unit is u.arcsec


@scenario("FR-3 -> None returning Quantity is not converted")
def fr3():
    @u.quantity_input
    def f(x: u.arcsec) -> None:
        return x

    out = f(1. * u.arcsec)
    assert out.unit is u.arcsec


@scenario("REG None default parameter")
def none_default():
    @u.quantity_input
    def f(x: u.arcsec = None):
        return x

    assert f() is None


@scenario("REG equivalencies decorator form")
def equiv_form():
    @u.quantity_input(equivalencies=[])
    def f(x: u.arcsec) -> u.deg:
        return x

    assert f(1. * u.arcsec).unit is u.deg


def main():
    print("astropy from:", u.__file__)
    failed = 0
    for name, ok, detail in RESULTS:
        status = "PASS" if ok else "FAIL"
        if not ok:
            failed += 1
        print("[{0}] {1}: {2}".format(status, name, detail))
    print("RESULT: {0} passed, {1} failed".format(len(RESULTS) - failed, failed))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
