import numpy as np

from wrist_camera import scene


def test_a_part_is_bright_and_the_table_dark():
    picture = scene.draw([(0.35, 0.0)], np.random.default_rng(0))
    assert picture.shape == (480, 640, 3)
    assert picture[240, 320].min() > 150 and picture[20, 20].max() < 90


def test_same_seed_same_table():
    assert scene.new_parts(np.random.default_rng(5)) == scene.new_parts(np.random.default_rng(5))
