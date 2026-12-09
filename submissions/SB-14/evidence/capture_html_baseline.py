import os, sys, numpy as np
from io import StringIO
from astropy.table import Table
from astropy.io import ascii

outdir = sys.argv[1]
os.makedirs(outdir, exist_ok=True)

def render(name, fn):
    out = StringIO()
    fn(out)
    with open(os.path.join(outdir, name + '.html'), 'w', encoding='utf-8') as f:
        f.write(out.getvalue())

# 1) existing golden: multicol
col1 = [1, 2, 3]
col2 = [(1.0, 1.0), (2.0, 2.0), (3.0, 3.0)]
col3 = [('a', 'a', 'a'), ('b', 'b', 'b'), ('c', 'c', 'c')]
t = Table([col1, col2, col3], names=('C1', 'C2', 'C3'))
render('01-multicol', lambda o: ascii.write(t, o, format='html'))

# 2) multicol=False
render('02-no-multicol', lambda o: ascii.write(t, o, format='html', htmldict={'multicol': False}))

# 3) multicol fill_values
render('03-multicol-fill', lambda o: ascii.write(t, o, format='html', fill_values=('a', 'z')))

# 4) masked fill_values
tm = Table([[1, 2, 3, 4], ['--', 'a', '--', 'b']], names=('a', 'b'), masked=True)
tm['a'][0:2] = np.ma.masked
tm['b'][0:2] = np.ma.masked
render('04-masked-fill', lambda o: ascii.write(tm, o, format='html', fill_values=[(ascii.masked, 'MASKED')]))

# 5) raw html
tr = Table([['<script>x</script>'], ['<p>y</p>'], ['<em>y</em>']], names=['a', 'b', 'c'])
render('05-raw-html', lambda o: tr.write(o, format='ascii.html', htmldict={'raw_html_cols': tr.colnames}))

# 6) unicode
tu = Table({'a': ['Δ', 'x']})
render('06-unicode', lambda o: ascii.write(tu, o, format='html'))

print('captured', len(os.listdir(outdir)), 'files')
