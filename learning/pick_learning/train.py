"""Trains the detector: uv run python -m pick_learning.train [setting=value ...]"""

import random
import subprocess
import time
from pathlib import Path

import hydra
import numpy as np
import torch
from hydra.core.hydra_config import HydraConfig
from torch.utils.data import DataLoader
from torch.utils.tensorboard import SummaryWriter

from pick_learning.data import Tables, draw_table
from pick_learning.find import compare, peaks
from pick_learning.model import make_model


def pick_device(wish='auto'):
    if wish != 'auto':
        return torch.device(wish)
    if torch.cuda.is_available():
        return torch.device('cuda')
    return torch.device('mps' if torch.backends.mps.is_available() else 'cpu')


def loss_of(guess, heat):
    """Squared error, and the few cells with a part count ten times as much as the empty table."""
    return ((guess - heat) ** 2 * (1 + 9 * heat)).mean()


@torch.no_grad()
def examine(model, device, count=100, seed=999):
    """Precision and recall on pictures that never appear in the training."""
    model.eval()
    right = wrong = missed = 0
    for i in range(count):
        picture, centers = draw_table(np.random.default_rng((seed, i)))
        heat = model(torch.from_numpy(picture)[None, None].float().to(device) / 255)[0, 0].cpu().numpy()
        r, w, m = compare(peaks(heat), centers)
        right, wrong, missed = right + r, wrong + w, missed + m
    model.train()
    return right / max(1, right + wrong), right / max(1, right + missed)


@hydra.main(version_base=None, config_path='../settings', config_name='train')
def main(cfg):
    random.seed(cfg.seed), np.random.seed(cfg.seed), torch.manual_seed(cfg.seed)
    device, folder = pick_device(cfg.device), Path(HydraConfig.get().runtime.output_dir)
    commit = subprocess.run(['git', 'rev-parse', '--short', 'HEAD'], capture_output=True, text=True).stdout.strip()
    print(f'device {device}, torch {torch.__version__}, commit {commit or "none"}, folder {folder}')

    data = Tables(cfg.batch if cfg.overfit else cfg.pictures, cfg.seed)
    loader = DataLoader(data, cfg.batch, shuffle=not cfg.overfit, num_workers=cfg.workers, drop_last=True)
    model = make_model(cfg.width).to(device)
    optimizer = torch.optim.AdamW(model.parameters(), cfg.lr)
    first, step, best = 0, 0, 0.0
    if cfg.resume:
        old = torch.load(cfg.resume, map_location=device, weights_only=True)
        model.load_state_dict(old['model'])
        optimizer.load_state_dict(old['optimizer'])
        first, step, best = old['epoch'] + 1, old['step'], old['best']
        print(f'continuing after epoch {old["epoch"]}')

    with SummaryWriter(folder) as board:
        for epoch in range(first, cfg.epochs):
            start = time.time()
            for picture, heat in loader:
                loss = loss_of(model(picture.to(device)), heat.to(device))
                optimizer.zero_grad()
                loss.backward()
                optimizer.step()
                board.add_scalar('loss', loss.item(), step)
                step += 1
            if cfg.overfit:
                print(f'epoch {epoch}: loss {loss.item():.5f}') if epoch % 20 == 19 else None
                continue
            precision, recall = examine(model, device)
            board.add_scalar('precision', precision, step)
            board.add_scalar('recall', recall, step)
            took = time.time() - start
            print(
                f'epoch {epoch}: loss {loss.item():.5f}  precision {precision:.3f}  recall {recall:.3f}  {took:.0f} s'
            )
            state = {'model': model.state_dict(), 'optimizer': optimizer.state_dict()}
            state |= {'epoch': epoch, 'step': step, 'best': max(best, precision + recall), 'width': cfg.width}
            torch.save(state, folder / 'last.pt')
            if precision + recall >= best:
                best = precision + recall
                torch.save(state, folder / 'best.pt')


if __name__ == '__main__':
    main()
