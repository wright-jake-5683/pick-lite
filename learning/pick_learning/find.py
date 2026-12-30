"""Counting what's right. Turning the map into pixels happens in the same file the robot uses."""

import sys
from pathlib import Path

import numpy as np

sys.path.append(str(Path(__file__).resolve().parents[2] / 'src' / 'part_detector'))  # needs no ROS
from part_detector.learned import peaks  # noqa: E402, F401


def compare(found, centers, limit=8.0):
    """How many were right, how many were made up, how many were missed. Right means closer than 8 pixels (8 mm)."""
    left, right = [tuple(c) for c in centers], 0
    for u, v, _ in sorted(found, key=lambda p: -p[2]):
        near = min(left, key=lambda c: np.hypot(c[0] - u, c[1] - v), default=None)
        if near is not None and np.hypot(near[0] - u, near[1] - v) < limit:
            left.remove(near)
            right += 1
    return right, len(found) - right, len(left)
