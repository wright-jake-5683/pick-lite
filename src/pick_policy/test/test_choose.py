from pick_policy.choose import Patience, choose


def test_nearest_wins():
    assert choose([(0.40, 0.0, 0.9), (0.25, 0.1, 0.8)]) == (0.25, 0.1, 0.8)


def test_unsure_parts_are_left_alone():
    assert choose([(0.25, 0.1, 0.4), (0.40, 0.0, 0.9)]) == (0.40, 0.0, 0.9)


def test_nothing_there():
    assert choose([]) is None


def test_stays_with_a_part_the_arm_is_covering():
    near, far = (0.29, -0.03, 0.9), (0.40, -0.15, 0.9)
    p = Patience(5.0)
    assert p.choose([near, far], now=0.0) == near
    assert p.choose([far], now=1.0) == near  # covered, not gone
    assert p.choose([far], now=5.5) == far  # gone for too long
