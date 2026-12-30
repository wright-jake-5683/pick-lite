from pick_policy.choose import choose


def test_nearest_wins():
    assert choose([(0.40, 0.0, 0.9), (0.25, 0.1, 0.8)]) == (0.25, 0.1, 0.8)


def test_unsure_parts_are_left_alone():
    assert choose([(0.25, 0.1, 0.4), (0.40, 0.0, 0.9)]) == (0.40, 0.0, 0.9)


def test_nothing_there():
    assert choose([]) is None
