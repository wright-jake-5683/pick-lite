import numpy as np
import torch
from pick_learning.data import Tables, draw_table, to_heat
from pick_learning.find import compare, peaks


def test_there_and_back():
    for seed in range(20):
        _, centers = draw_table(np.random.default_rng(seed))
        assert compare(peaks(to_heat(centers)), centers) == (len(centers), 0, 0)


def test_made_up_and_missed():
    assert compare([(100, 100, 0.9), (300, 300, 0.8)], [(102, 99), (500, 200)]) == (1, 1, 1)


def test_the_same_number_gives_the_same_picture():
    a, b = (draw_table(np.random.default_rng((1, 5)))[0] for _ in range(2))
    assert (a == b).all()


def test_numbers_that_every_card_knows():
    picture, heat = Tables(4, seed=1)[0]
    assert (picture.dtype, heat.dtype) == (torch.float32, torch.float32)  # Apple's MPS has no float64
