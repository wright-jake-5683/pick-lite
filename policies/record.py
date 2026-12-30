"""Records demonstrations as a LeRobot dataset: uv run record.py [episodes] [folder]"""

import shutil
import sys
from pathlib import Path

from lerobot.datasets import LeRobotDataset
from task import FPS, STEPS, Task, Teacher

NAMES = ['pan', 'lift', 'elbow', 'wrist', 'suction']
FEATURES = {
    'observation.state': {'dtype': 'float32', 'shape': (5,), 'names': NAMES},
    'observation.environment_state': {'dtype': 'float32', 'shape': (2,), 'names': ['part_x', 'part_y']},
    'action': {'dtype': 'float32', 'shape': (5,), 'names': NAMES},
}


def main(episodes=50, folder='data/lift-a-part'):
    shutil.rmtree(folder, ignore_errors=True)
    data = LeRobotDataset.create('local/lift-a-part', FPS, FEATURES, root=Path(folder), use_videos=False)
    good = 0
    for seed in range(int(episodes)):
        task = Task(seed)
        teacher = Teacher(task)
        for _ in range(STEPS):
            action = teacher.next()
            seen = {'observation.state': task.state(), 'observation.environment_state': task.part()}
            data.add_frame({**seen, 'action': action, 'task': 'lift the part'})
            task.act(action)
        if task.done():
            data.save_episode()
            good += 1
        else:
            data.clear_episode_buffer()  # a failed demonstration teaches the wrong thing
    data.finalize()
    print(f'{good} of {episodes} demonstrations kept, {data.num_frames} frames in {folder}')


if __name__ == '__main__':
    main(*sys.argv[1:])
