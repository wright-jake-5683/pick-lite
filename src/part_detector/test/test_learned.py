from pathlib import Path

import cv2
import numpy as np
from part_detector.learned import Model

FILE = Path(__file__).parent / 'detector.onnx'  # a small one, only for this test


def test_finds_the_part_and_leaves_the_coin():
    picture = np.full((480, 640), 50, np.uint8)
    cv2.circle(picture, (200, 150), 14, 110, -1)  # a part, darker than the rule's threshold
    cv2.circle(picture, (420, 300), 14, 200, -1)  # a coin: just as large, but with a ring
    cv2.circle(picture, (420, 300), 9, 120, 2)
    found = Model(FILE).find_parts(picture)
    assert len(found) == 1
    assert np.hypot(found[0][0] - 200, found[0][1] - 150) < 4
