"""From the map back to pixels, and counting what's right. Only NumPy, so it also runs next to ROS."""

import numpy as np

STEP = 8


def peaks(heat, threshold=0.5):
    """(u, v, score) of every cell that's above the threshold and the brightest around it."""
    heat = heat + np.arange(heat.size).reshape(heat.shape) * 1e-7  # no two cells are ever equally bright
    padded = np.pad(heat, 1, constant_values=-1)
    around = np.max([np.roll(padded, (i, j), (0, 1)) for i in (-1, 0, 1) for j in (-1, 0, 1)], axis=0)[1:-1, 1:-1]
    found = []
    for r, c in np.argwhere((heat >= around) & (heat > threshold)):
        window = padded[r : r + 3, c : c + 3].clip(0)
        dv, du = (window * np.mgrid[-1:2, -1:2]).sum((1, 2)) / window.sum()  # between the cells
        found.append(((c + 0.5 + du) * STEP, (r + 0.5 + dv) * STEP, float(heat[r, c])))
    return found


def compare(found, centers, limit=8.0):
    """How many were right, how many were made up, how many were missed. Right means closer than 8 pixels (8 mm)."""
    left, right = [tuple(c) for c in centers], 0
    for u, v, _ in sorted(found, key=lambda p: -p[2]):
        near = min(left, key=lambda c: np.hypot(c[0] - u, c[1] - v), default=None)
        if near is not None and np.hypot(near[0] - u, near[1] - v) < limit:
            left.remove(near)
            right += 1
    return right, len(found) - right, len(left)
