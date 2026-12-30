"""Finding parts with a trained model. Needs OpenCV and one ONNX file, no PyTorch and no ROS."""

import cv2
import numpy as np

STEP = 8  # the model answers with one cell for every 8 by 8 pixels


def peaks(heat, threshold=0.5):
    """(u, v, score) of every cell that's above the threshold and the brightest around it."""
    heat = heat + np.arange(heat.size).reshape(heat.shape) * 1e-7  # no two cells are ever equally bright
    padded = np.pad(heat, 1, constant_values=-1)
    around = np.max([np.roll(padded, (i, j), (0, 1)) for i in (-1, 0, 1) for j in (-1, 0, 1)], axis=0)[1:-1, 1:-1]
    found = []
    for r, c in np.argwhere((heat >= around) & (heat > threshold)):
        window = padded[r : r + 3, c : c + 3].clip(0)
        dv, du = (window * np.mgrid[-1:2, -1:2]).sum((1, 2)) / window.sum()  # between the cells
        found.append(((c + 0.5 + du) * STEP, (r + 0.5 + dv) * STEP, min(1.0, float(heat[r, c]))))
    return sorted(found, key=lambda p: -p[2])


class Model:
    def __init__(self, file):
        self.net = cv2.dnn.readNetFromONNX(str(file))

    def find_parts(self, gray, threshold=0.5):
        """The same answer as find.find_parts: pixel centers and a score, the best first."""
        self.net.setInput(gray[None, None].astype(np.float32) / 255)
        return peaks(self.net.forward()[0, 0], threshold)
