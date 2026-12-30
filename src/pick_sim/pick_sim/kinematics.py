"""From a point to joint angles and back, for the arm in pick_description. No ROS in here.

All joints at 0: the arm stands straight up. The tool always points down, so the angles add up to 180 degrees.
"""

from math import acos, atan2, cos, dist, hypot, pi, sin

SHOULDER, ARM, TOOL = 0.20, 0.38, 0.12  # meters, as in arm.urdf.xacro
JOINTS = ('pan', 'lift', 'elbow', 'wrist')


def to_joints(x, y, z):
    """The four angles in radians that put the tip at this point."""
    reach, height = (hypot(x, y), z + TOOL - SHOULDER)  # where the wrist has to be, seen from the shoulder
    far = hypot(reach, height)
    if far > 2 * ARM:
        raise ValueError(f'({x:.2f}, {y:.2f}, {z:.2f}) is out of reach')
    elbow = 2 * acos(far / (2 * ARM))
    lift = atan2(reach, height) - elbow / 2
    return atan2(y, x), lift, elbow, pi - lift - elbow


def to_point(pan, lift, elbow, wrist):
    """Where the tip is with these angles."""
    a, b, c = lift, lift + elbow, lift + elbow + wrist
    reach = ARM * sin(a) + ARM * sin(b) + TOOL * sin(c)
    return (reach * cos(pan), reach * sin(pan), SHOULDER + ARM * cos(a) + ARM * cos(b) + TOOL * cos(c))


def reachable(x, y, z):
    """The same box as in arm_driver/motion.hpp."""
    return 0.15 <= x <= 0.55 and abs(y) <= 0.30 and 0.02 <= z <= 0.50


def step_toward(at, goal, max_step):
    """One step, never longer than max_step, as in arm_driver/motion.hpp."""
    d = dist(at, goal)
    return tuple(goal) if d <= max_step else tuple(a + max_step / d * (g - a) for a, g in zip(at, goal, strict=True))
