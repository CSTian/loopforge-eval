"""AC-1: AnnotationBbox gid appears in the SVG output as a unique group."""
import io
import xml.etree.ElementTree as ET

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.offsetbox import AnnotationBbox, OffsetImage

fig, ax = plt.subplots()
imagebox = OffsetImage(np.ones((4, 4, 3)), zoom=2)
ab = AnnotationBbox(imagebox, (0.5, 0.5))
ab.set_gid("My_label")
ax.add_artist(ab)

buf = io.BytesIO()
fig.savefig(buf, format="svg")
svg = buf.getvalue().decode("utf-8")

present = 'id="My_label"' in svg
print("gid in svg:", present)
assert ab.get_gid() == "My_label"
assert present, 'AnnotationBbox gid "My_label" missing from SVG'

ns = "{http://www.w3.org/2000/svg}"
tree = ET.fromstring(svg)
groups = tree.findall(f".//{ns}g[@id='My_label']")
print("groups with id My_label:", len(groups))
assert len(groups) == 1, "gid must occur exactly once"
assert len(groups[0]) > 0, "gid group must contain drawn content"
assert 'id="None"' not in svg
print("AC-1 PASS")
