"""AC-2..AC-5 checks for SB-21 (inset_axes with bbox_inches='tight')."""
import io

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from mpl_toolkits.axes_grid1.inset_locator import (
    inset_axes, zoomed_inset_axes, mark_inset)


def save_tight(fig):
    buf = io.BytesIO()
    fig.savefig(buf, format="png", bbox_inches="tight")
    size = buf.getbuffer().nbytes
    assert size > 0, "empty PNG"
    return size


def check_ac2():
    fig, ax = plt.subplots()
    axins = inset_axes(ax, width=1.0, height=0.9)
    locator = axins.get_axes_locator()
    # The locator is not attached as an artist, so its own figure is unset;
    # the renderer=None contract must be resolved from the parent Axes.
    assert locator.figure is None
    bbox = locator(axins, None)
    extents = np.asarray(bbox.extents, dtype=float)
    assert np.all(np.isfinite(extents)), extents
    assert bbox.width > 0 and bbox.height > 0, bbox
    print("AC2 PASS: locator(axins, None) ->", extents.tolist())


def check_ac3():
    fig, ax = plt.subplots(figsize=(5.5, 2.8))
    axins = inset_axes(ax, width=1.3, height=0.9)
    fig.canvas.draw()
    parent = ax.get_window_extent()
    inset = axins.get_window_extent()
    assert inset.width > 0 and inset.height > 0, inset
    tol = 1e-6
    assert inset.x0 >= parent.x0 - tol, (inset, parent)
    assert inset.y0 >= parent.y0 - tol, (inset, parent)
    assert inset.x1 <= parent.x1 + tol, (inset, parent)
    assert inset.y1 <= parent.y1 + tol, (inset, parent)
    print("AC3 PASS: inset", inset.extents.tolist(),
          "inside parent", parent.extents.tolist())


def check_ac4():
    # Relative sizes.
    fig, ax = plt.subplots()
    inset_axes(ax, width="50%", height="50%", loc="upper right")
    print("AC4a PASS: png bytes =", save_tight(fig))

    # Explicit bbox_to_anchor + bbox_transform.
    fig, ax = plt.subplots()
    inset_axes(ax, width="50%", height="50%", loc="upper right",
               bbox_to_anchor=(0, 0, 1, 1), bbox_transform=ax.transAxes)
    print("AC4b PASS: png bytes =", save_tight(fig))

    # Numeric sizes, custom borderpad/axes_class-compatible kwargs.
    fig, ax = plt.subplots()
    inset_axes(ax, width=1.0, height=0.8, loc="lower left", borderpad=1)
    print("AC4c PASS: png bytes =", save_tight(fig))


def check_ac5():
    fig, ax = plt.subplots()
    axins = zoomed_inset_axes(ax, 2, loc="upper right")
    mark_inset(ax, axins, loc1=2, loc2=4, fc="none", ec="0.5")
    assert axins.get_axes_locator()(axins, None).width > 0
    print("AC5 PASS: png bytes =", save_tight(fig))


if __name__ == "__main__":
    check_ac2()
    check_ac3()
    check_ac4()
    check_ac5()
    print("ALL AC2-AC5 PASS")
