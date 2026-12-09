"""AC-2: gid still unique/drawn for an arrow + framed AnnotationBbox."""
import io
import xml.etree.ElementTree as ET

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.offsetbox import AnnotationBbox, OffsetImage

fig, ax = plt.subplots()
imagebox = OffsetImage(np.ones((4, 4, 3)), zoom=2)
ab = AnnotationBbox(imagebox, (0.5, 0.5),
                    arrowprops=dict(arrowstyle="->"), frameon=True)
ab.set_gid("My_label")
ax.add_artist(ab)

buf = io.BytesIO()
fig.savefig(buf, format="svg")
svg = buf.getvalue().decode("utf-8")

ns = "{http://www.w3.org/2000/svg}"
tree = ET.fromstring(svg)
groups = tree.findall(f".//{ns}g[@id='My_label']")
print("groups with id My_label:", len(groups))
assert len(groups) == 1
assert len(groups[0]) > 0
assert 'id="None"' not in svg
print("AC-2 PASS")
