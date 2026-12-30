from pick_policy.sort import HOME, SLOTS, on_table, steps


def test_the_tray_does_not_count():
    assert on_table([(0.3, 0.0, 0.9), (0.35, 0.26, 0.9)]) == [(0.3, 0.0, 0.9)]


def test_holds_from_the_part_to_the_tray():
    way = steps((0.3, 0.1, 0.9), 0)
    held = [goal for goal, hold in way if hold]
    assert held[0][:2] == (0.3, 0.1) and held[-1][:2] == SLOTS[0]
    assert way[-1] == (HOME, False)


def test_each_part_gets_its_own_slot():
    assert len({steps((0.3, 0, 0.9), n)[4][0] for n in range(3)}) == 3
