"""AC-4: invisible / clipped AnnotationBbox must not emit its gid group."""
import io
import xml.etree.ElementTree as ET

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.offsetbox import AnnotationBbox, OffsetImage

fig, ax = plt.subplots()
ax.set_xlim(0, 1)
ax.set_ylim(0, 1)
ax.plot([0, 1], [0, 1], gid="line_gid")

hidden = AnnotationBbox(OffsetImage(np.ones((4, 4, 3)), zoom=2), (0.5, 0.5))
hidden.set_gid("hidden_gid")
hidden.set_visible(False)
ax.add_artist(hidden)

clipped = AnnotationBbox(OffsetImage(np.ones((4, 4, 3)), zoom=2), (5.0, 5.0),
                         annotation_clip=True)
clipped.set_gid("clipped_gid")
ax.add_artist(clipped)

buf = io.BytesIO()
fig.savefig(buf, format="svg")
svg = buf.getvalue().decode("utf-8")

assert 'id="hidden_gid"' not in svg
assert 'id="clipped_gid"' not in svg
assert 'line_gid' in svg, "unrelated artist gid must be unaffected"

ns = "{http://www.w3.org/2000/svg}"
tree = ET.fromstring(svg)  # SVG remains well-formed
assert len(tree.findall(f".//{ns}g[@id='line_gid']")) == 1
print("AC-4 PASS")
