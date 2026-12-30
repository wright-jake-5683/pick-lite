"""The pretend table: where the parts lie, and what a camera above it would see. No ROS in here."""

import cv2
import numpy as np

WIDTH, HEIGHT = 640, 480
PIXELS_PER_METER = 1000
CENTER_X = 0.35  # meters in front of the arm's base: the middle of the picture


def new_parts(rng, count=3):
    """Random places for the parts, in meters from the arm's base."""
    return [(float(rng.uniform(0.20, 0.50)), float(rng.uniform(-0.22, 0.22))) for _ in range(count)]


def to_pixel(x, y):
    """From meters to the picture. Forward is up, left is left."""
    return round(WIDTH / 2 - y * PIXELS_PER_METER), round(HEIGHT / 2 - (x - CENTER_X) * PIXELS_PER_METER)


def draw(parts, rng):
    picture = np.full((HEIGHT, WIDTH), 48, np.uint8)  # gray: a third of the size of color
    for x, y in parts:
        cv2.circle(picture, to_pixel(x, y), 14, 200, -1)
    noise = rng.normal(0, 4, picture.shape)
    return np.clip(picture + noise, 0, 255).astype(np.uint8)
