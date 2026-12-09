# Test-only compatibility shim for exercising 2018-era astropy on Python 3.11.
# Not part of the candidate patch.
import collections
import collections.abc
import sys
import types

for _n in ('Mapping', 'MutableMapping', 'Sequence', 'MutableSequence',
           'Iterable', 'Iterator', 'Set', 'MutableSet', 'Callable',
           'Hashable', 'Sized', 'Container'):
    if not hasattr(collections, _n):
        setattr(collections, _n, getattr(collections.abc, _n))

# astropy/__init__.py requires astropy.utils._compiler (normally a C extension).
# Supply an importable stand-in so the pure-Python units code can be exercised.
_m = types.ModuleType('astropy.utils._compiler')
_m.compiler = 'gcc (test shim)'
sys.modules.setdefault('astropy.utils._compiler', _m)
