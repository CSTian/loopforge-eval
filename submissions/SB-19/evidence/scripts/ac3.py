"""AC-3: one gid-bearing and one gid-less AnnotationBbox in the same figure."""
import io
import xml.etree.ElementTree as ET

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.offsetbox import AnnotationBbox, OffsetImage

fig, ax = plt.subplots()
ab1 = AnnotationBbox(OffsetImage(np.ones((4, 4, 3)), zoom=2), (0.25, 0.5))
ab1.set_gid("gid_a")
ab2 = AnnotationBbox(OffsetImage(np.zeros((4, 4, 3)), zoom=2), (0.75, 0.5))
ax.add_artist(ab1)
ax.add_artist(ab2)

buf = io.BytesIO()
fig.savefig(buf, format="svg")
svg = buf.getvalue().decode("utf-8")

ns = "{http://www.w3.org/2000/svg}"
tree = ET.fromstring(svg)
groups = tree.findall(f".//{ns}g[@id='gid_a']")
print("groups with id gid_a:", len(groups))
assert len(groups) == 1, "gid_a must occur exactly once"
assert 'id="None"' not in svg, "unset gid must not produce id=None"
# Both offset images must be drawn.
assert len(tree.findall(f".//{ns}image")) >= 2
print("AC-3 PASS")
