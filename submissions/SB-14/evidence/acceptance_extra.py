"""Supplementary checks for the HTML writer ``formats`` fix (FR-1/FR-8/FR-9)."""
import warnings
from io import StringIO

import numpy as np
from astropy.table import Table
from astropy.io import ascii
from astropy.utils.exceptions import AstropyWarning


def render(t, **kwargs):
    out = StringIO()
    ascii.write(t, out, format='html', **kwargs)
    return out.getvalue()


# ascii.write entry point (FR-1)
s = render(Table({'a': [1.23456, 2.34567]}), formats={'a': '%.2f'})
assert '<td>1.23</td>' in s and '<td>2.35</td>' in s
print('OK ascii.write entry point')

# multicol=False keeps whole-column string semantics (FR-3)
t = Table([np.array([[1.11, 2.22], [3.33, 4.44]])], names=['a'])
s = render(t, formats={'a': '%.1f'}, htmldict={'multicol': False})
assert '1.1 .. 2.2' in s and '3.3 .. 4.4' in s
print('OK multicol=False whole-column formatting')

# Unknown column name: only ui.py warns once, no duplicate HTML warning (FR-8)
t = Table({'a': [1.0]})
with warnings.catch_warnings(record=True) as caught:
    warnings.simplefilter('always')
    s = render(t, formats={'nope': '%.2f'})
astro = [w for w in caught if issubclass(w.category, AstropyWarning)]
assert len(astro) == 1, [str(w.message) for w in astro]
assert '<td>1.0</td>' in s
print('OK unknown column warns once (AstropyWarning)')

# raw_html_cols + formats: formatting happens before raw-HTML cleaning (FR-5)
t = Table({'a': [1]})
s = render(t, formats={'a': lambda x: '<b>x</b>'}, htmldict={'raw_html_cols': ['a']})
assert '<b>x</b>' in s
print('OK raw_html_cols path keeps formatted HTML')

print('ALL EXTRA CHECKS PASSED')
