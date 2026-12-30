"""Lets a trained policy try tables it has never seen: uv run run.py <checkpoint folder> [tries]"""

import sys

import torch
from lerobot.policies import make_pre_post_processors
from lerobot.policies.act import ACTPolicy
from task import STEPS, Task


def main(checkpoint, tries=50):
    policy = ACTPolicy.from_pretrained(checkpoint)
    before, after = make_pre_post_processors(policy.config, pretrained_path=checkpoint)
    good = 0
    for seed in range(1000, 1000 + int(tries)):  # the demonstrations used 0, 1, 2, ...
        task = Task(seed)
        policy.reset()
        for _ in range(STEPS):
            seen = {'observation.state': task.state(), 'observation.environment_state': task.part()}
            batch = before({k: torch.from_numpy(v) for k, v in seen.items()})
            with torch.no_grad():
                action = after(policy.select_action(batch))
            task.act(action.squeeze(0).cpu().numpy())
        good += task.done()
    print(f'{good} of {tries} parts lifted')


if __name__ == '__main__':
    main(*sys.argv[1:])
