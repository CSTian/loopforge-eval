# acceptance_html_formats.py —— 在 base 提交的 astropy 源码树中运行
import numpy as np
from io import StringIO
from astropy.table import Table

def render(t, **kwargs):
    out = StringIO()
    t.write(out, format="html", **kwargs)
    return out.getvalue()

# AC-1
t = Table([(1.23875234858e-24, 3.2348748432e-15), (2, 4)], names=('a', 'b'))
s = render(t, formats={'a': lambda x: f'{x:.2e}'})
assert '<td>1.24e-24</td>' in s and '<td>3.23e-15</td>' in s
assert '<td>1.23875234858e-24</td>' not in s

# AC-2
s = render(Table({'a': [1.23456, 2.34567]}), formats={'a': '%.2f'})
assert '<td>1.23</td>' in s and '<td>2.35</td>' in s

# AC-3
t = Table([np.array([[1.11, 2.22], [3.33, 4.44]])], names=['a'])
s = render(t, formats={'a': '%.1f'})
for v in ('1.1', '2.2', '3.3', '4.4'):
    assert f'<td>{v}</td>' in s, v
assert '1.11' not in s and '<th colspan="2">a</th>' in s

# AC-4
t = Table({'a': [1.24, 2.36]})
t['a'].info.format = '%.1f'
s = render(t)
assert '<td>1.2</td>' in s and '<td>2.4</td>' in s

# AC-5
s = render(Table({'a': [1]}), formats={'a': lambda x: '<b>x</b>'})
assert '&lt;b&gt;x&lt;/b&gt;' in s and '<b>x</b>' not in s

# AC-6
s = render(Table({'a': [1.234, 2.345]}), formats={'a': '%.2f'},
           fill_values=[('1.23', 'X')])
assert '<td>X</td>' in s and '<td>2.35</td>' in s

print("ALL ACCEPTANCE CHECKS PASSED")
