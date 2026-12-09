"""Isolated logic probe for the SB-30 fix.

Loads the REAL sklearn/base.py from the base commit and from the working
tree under a synthetic package namespace (so relative imports resolve),
then exercises clone()/get_params() logic against small estimators.

This is NOT the official test suite: scikit-learn 0.21 cannot be imported
in this environment (no compiled C extensions and no compatible wheels).
"""
import importlib.util
import inspect
import subprocess
import sys
import types

BASE = "bfc4a566423e036fbdc9fb02765fd893e4860c85"
REPO = "/workspace/upstream-work"


def make_stubs():
    try:
        import numpy  # noqa: F401
        import scipy.sparse  # noqa: F401
        return "real numpy/scipy"
    except Exception:
        pass
    numpy = types.ModuleType("numpy")
    numpy.ndarray = type("ndarray", (), {})
    numpy.get_printoptions = lambda: {}
    numpy.set_printoptions = lambda **kwargs: None
    scipy = types.ModuleType("scipy")
    sparse = types.ModuleType("scipy.sparse")
    sparse.issparse = lambda x: False
    scipy.sparse = sparse
    sys.modules.setdefault("numpy", numpy)
    sys.modules.setdefault("scipy", scipy)
    sys.modules.setdefault("scipy.sparse", sparse)
    return "stub numpy/scipy"


def load_base(path, pkgname):
    pkg = types.ModuleType(pkgname)
    pkg.__path__ = []
    pkg.__version__ = "0.21.dev0"
    sys.modules[pkgname] = pkg

    externals = types.ModuleType(pkgname + ".externals")
    externals.__path__ = []
    sys.modules[pkgname + ".externals"] = externals

    six = types.ModuleType(pkgname + ".externals.six")
    six.iteritems = lambda d: iter(d.items())
    sys.modules[pkgname + ".externals.six"] = six
    externals.six = six

    utils = types.ModuleType(pkgname + ".utils")
    utils.__path__ = []
    sys.modules[pkgname + ".utils"] = utils

    fixes = types.ModuleType(pkgname + ".utils.fixes")
    fixes.signature = inspect.signature
    sys.modules[pkgname + ".utils.fixes"] = fixes
    utils.fixes = fixes

    spec = importlib.util.spec_from_file_location(pkgname + ".base", path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[pkgname + ".base"] = mod
    spec.loader.exec_module(mod)
    return mod


def make_estimators(base_mod):
    BaseEstimator = base_mod.BaseEstimator

    class Scaler(BaseEstimator):
        def __init__(self, with_mean=True):
            self.with_mean = with_mean

    class K(BaseEstimator):
        def __init__(self, c=None, d=None):
            self.c = c
            self.d = d

    class T(BaseEstimator):
        def __init__(self, a=None, b=None):
            self.a = a
            self.b = b

    class NoEstimator(object):
        def fit(self, X=None, y=None):
            return self

    class Buggy(BaseEstimator):
        def __init__(self, a=None):
            self.a = 1

    return Scaler, K, T, NoEstimator, Buggy


def run_checks(label, path, expect_fixed):
    mod = load_base(path, "probe_" + label)
    clone = mod.clone
    Scaler, K, T, NoEstimator, Buggy = make_estimators(mod)
    results = []

    def check(name, fn):
        try:
            detail = fn()
            results.append((name, "PASS", detail))
        except Exception as exc:
            results.append((name, "FAIL", "%s: %s" % (type(exc).__name__, exc)))

    def reproducer():
        est = Scaler(with_mean=Scaler)
        cloned = clone(est)
        assert cloned is not est
        assert isinstance(cloned, Scaler)
        assert cloned.with_mean is Scaler
        assert est.with_mean is Scaler
        return "cloned.ok, with_mean is Scaler"

    def containers():
        est = Scaler(with_mean=Scaler)
        for container in ([est], (est,), {est}):
            cloned = clone(container)
            first = list(cloned)[0]
            assert first is not est
            assert first.with_mean is Scaler
        return "list/tuple/set preserved class param"

    def top_class_safe():
        try:
            clone(Scaler)
        except TypeError:
            return "TypeError (non-estimator semantics)"
        raise AssertionError("clone(class, safe=True) did not raise TypeError")

    def top_class_unsafe():
        assert clone(Scaler, safe=False) is Scaler
        return "deepcopy returns the same class"

    def non_estimator():
        try:
            clone(NoEstimator())
        except TypeError:
            return "TypeError unchanged"
        raise AssertionError("NoEstimator did not raise TypeError")

    def buggy():
        b = Buggy()
        b.a = 2
        try:
            clone(b)
        except RuntimeError:
            return "RuntimeError unchanged"
        raise AssertionError("Buggy did not raise RuntimeError")

    def get_params_class():
        params = T(a=Scaler).get_params(deep=True)
        assert params["a"] is Scaler
        assert "a__with_mean" not in params
        return "class param not expanded"

    def get_params_nested():
        params = T(a=K(d=1)).get_params(deep=True)
        assert params["a__d"] == 1
        return "normal nested expansion preserved (a__d)"

    def repr_ok():
        assert "Scaler" in repr(Scaler(with_mean=Scaler))
        return "repr works"

    check("clone(Scaler(with_mean=Scaler))", reproducer)
    check("container recursion", containers)
    check("top-level class safe=True", top_class_safe)
    check("top-level class safe=False", top_class_unsafe)
    check("non-estimator object", non_estimator)
    check("buggy estimator", buggy)
    check("get_params(deep=True) with class", get_params_class)
    check("get_params(deep=True) nested estimator", get_params_nested)
    check("repr with class param", repr_ok)

    print("== %s (%s) ==" % (label, path))
    for name, status, detail in results:
        print("  [%s] %-42s %s" % (status, name, detail))
    if expect_fixed:
        failed = [r for r in results if r[1] == "FAIL"]
        return len(failed) == 0
    # Baseline: the reproducer must fail, proving the bug exists pre-fix.
    repro = results[0]
    print("  --> baseline reproducer status: %s (%s)"
          % (repro[1], repro[2]))
    return repro[1] == "FAIL"


def main():
    flavor = make_stubs()
    print("dependency mode:", flavor)
    baseline_src = subprocess.check_output(
        ["git", "-C", REPO, "show", BASE + ":sklearn/base.py"]
    ).decode("utf-8")
    base_path = "/tmp/probe_base_sb30.py"
    with open(base_path, "w") as f:
        f.write(baseline_src)
    fixed_path = REPO + "/sklearn/base.py"

    print()
    base_ok = run_checks("base", base_path, expect_fixed=False)
    print()
    fixed_ok = run_checks("fixed", fixed_path, expect_fixed=True)
    print()
    if base_ok and fixed_ok:
        print("RESULT: PASS (baseline reproduces the bug; fixed version passes "
              "all checks)")
        return 0
    print("RESULT: FAIL (base_ok=%s fixed_ok=%s)" % (base_ok, fixed_ok))
    return 1


if __name__ == "__main__":
    sys.exit(main())
