import io
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from mpl_toolkits.axes_grid1.inset_locator import inset_axes

fig, (ax, ax2) = plt.subplots(1, 2, figsize=[5.5, 2.8])
axins = inset_axes(ax, width=1.3, height=0.9)

buf = io.BytesIO()
fig.savefig(buf, format="png", bbox_inches="tight")
assert buf.getbuffer().nbytes > 0
assert axins in fig.axes
assert axins.figure is fig
print("AC1 PASS: png bytes =", buf.getbuffer().nbytes)
