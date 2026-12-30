"""Turns a checkpoint into an ONNX file that runs without PyTorch: python -m pick_learning.export runs/.../best.pt"""

import sys
from pathlib import Path

import cv2
import numpy as np
import torch

from pick_learning.data import draw_table
from pick_learning.model import make_model


def main(checkpoint, target='detector.onnx'):
    state = torch.load(checkpoint, map_location='cpu', weights_only=True)
    model = make_model(state['width'])
    model.load_state_dict(state['model'])
    model.eval()
    picture = torch.from_numpy(draw_table(np.random.default_rng(0))[0])[None, None].float() / 255
    names = {'input_names': ['picture'], 'output_names': ['heat']}
    torch.onnx.export(model, (picture,), target, **names, dynamo=False, opset_version=12)
    net = cv2.dnn.readNetFromONNX(target)
    net.setInput(picture.numpy())
    difference = np.abs(net.forward() - model(picture).detach().numpy()).max()
    print(f'{target}: {Path(target).stat().st_size / 1e3:.0f} KB, largest difference to PyTorch {difference:.6f}')


if __name__ == '__main__':
    main(*sys.argv[1:])
