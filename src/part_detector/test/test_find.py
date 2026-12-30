import cv2
import numpy as np
import pytest
from part_detector.find import find_parts, to_meters


def table(*spots, radius=14):
    picture = np.full((480, 640, 3), 48, np.uint8)
    for spot in spots:
        cv2.circle(picture, spot, radius, (200, 200, 200), -1)
    return picture


def test_finds_every_part():
    found = find_parts(table((100, 100), (320, 240), (500, 400)))
    assert sorted((round(u), round(v)) for u, v, _ in found) == [(100, 100), (320, 240), (500, 400)]


def test_empty_table():
    assert find_parts(table()) == []


def test_a_speck_is_not_a_part():
    assert find_parts(table((200, 200), radius=3)) == []


@pytest.mark.parametrize(
    'pixel, meters', [((320, 240), (0.35, 0.0)), ((220, 240), (0.35, 0.10)), ((320, 140), (0.45, 0.0))]
)
def test_pixels_to_meters(pixel, meters):
    assert to_meters(*pixel) == pytest.approx(meters)
