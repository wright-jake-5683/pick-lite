"""A small network: a picture goes in, a map comes out that's bright where a part is."""

from torch import nn


def block(channels_in, channels_out, stride):
    return nn.Sequential(
        nn.Conv2d(channels_in, channels_out, 3, stride, 1, bias=False), nn.BatchNorm2d(channels_out), nn.ReLU()
    )


def make_model(width=16):
    return nn.Sequential(
        block(1, width, 2),
        block(width, 2 * width, 2),
        block(2 * width, 2 * width, 2),
        block(2 * width, 2 * width, 1),
        nn.Conv2d(2 * width, 1, 1),
    )
