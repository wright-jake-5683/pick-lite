"""Pictures of a table with parts and coins, drawn on the spot, together with the right answer."""

import cv2
import numpy as np
import torch
from torch.utils.data import Dataset

HEIGHT, WIDTH, STEP = 480, 640, 8  # the answer has one cell for every 8 by 8 pixels


def draw_table(rng, parts=None, coins=None):
    """A picture and the pixel centers of the parts. Parts are plain discs. Coins have a ring and don't count."""
    picture = np.full((HEIGHT, WIDTH), rng.uniform(35, 75), np.float32)
    picture += np.linspace(0, rng.uniform(-20, 20), WIDTH, dtype=np.float32)  # light from one side
    parts = int(rng.integers(0, 6)) if parts is None else parts
    coins = int(rng.integers(0, 4)) if coins is None else coins
    places = []
    while len(places) < parts + coins:
        new = rng.uniform((30, 30), (WIDTH - 30, HEIGHT - 30))
        if all(np.hypot(*(new - p)) > 45 for p in places):
            places.append(new)
    for i, (u, v) in enumerate(places):
        center, bright = (round(u), round(v)), float(rng.uniform(100, 230))  # some of them darker than 120
        cv2.circle(picture, center, 14, bright, -1)
        if i >= parts:
            cv2.circle(picture, center, 9, bright * 0.6, 2)
    picture += rng.normal(0, rng.uniform(2, 8), picture.shape)
    return np.clip(picture, 0, 255).astype(np.uint8), np.round(np.array(places[:parts]).reshape(-1, 2))


def to_heat(centers):
    """The right answer as a small picture: 1 in the middle of each part, falling off around it."""
    v, u = np.mgrid[0 : HEIGHT // STEP, 0 : WIDTH // STEP] * STEP + STEP / 2
    heat = np.zeros((HEIGHT // STEP, WIDTH // STEP), np.float32)
    for cu, cv in centers:
        heat = np.maximum(heat, np.exp(-((u - cu) ** 2 + (v - cv) ** 2) / (2 * 8.0**2)))
    return heat.astype(np.float32)  # Apple's MPS doesn't know float64


class Tables(Dataset):
    """The same number always gives the same picture, so a run can be repeated."""

    def __init__(self, count, seed):
        self.count, self.seed = count, seed

    def __len__(self):
        return self.count

    def __getitem__(self, i):
        picture, centers = draw_table(np.random.default_rng((self.seed, i)))
        return torch.from_numpy(picture)[None].float() / 255, torch.from_numpy(to_heat(centers))[None]
