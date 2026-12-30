from math import pi

import pytest
from pick_sim.kinematics import reachable, step_toward, to_joints, to_point

CORNERS = [(x, y, z) for x in (0.15, 0.35, 0.55) for y in (-0.30, 0.0, 0.30) for z in (0.02, 0.25, 0.50)]


@pytest.mark.parametrize('point', CORNERS)
def test_there_and_back(point):
    joints = to_joints(*point)
    assert to_point(*joints) == pytest.approx(point)
    assert sum(joints[1:]) == pytest.approx(pi)  # the tool points down


def test_the_whole_box_fits_the_joint_limits():
    limits = ((-2.8, 2.8), (-1.6, 1.9), (0, 2.9), (-1.0, 3.0))
    for point in CORNERS:
        assert reachable(*point)
        for angle, (low, high) in zip(to_joints(*point), limits, strict=True):
            assert low < angle < high


def test_too_far():
    with pytest.raises(ValueError):
        to_joints(1.0, 0.0, 0.1)


def test_a_step_is_never_too_long():
    assert step_toward((0, 0, 0), (1, 0, 0), 0.002) == pytest.approx((0.002, 0, 0))
    assert step_toward((0, 0, 0), (0.001, 0, 0), 0.002) == (0.001, 0, 0)
