"""The task, shared by recording and running: pick up one part in MuJoCo and lift it."""

import sys
from pathlib import Path

import numpy as np

SRC = Path(__file__).resolve().parent.parent / 'src'
sys.path[:0] = [str(SRC / 'pick_sim'), str(SRC / 'wrist_camera')]  # these files need no ROS
from pick_sim.kinematics import step_toward, to_joints, to_point  # noqa: E402
from pick_sim.table import Table  # noqa: E402

FPS = 10
STEPS = 45  # 4.5 seconds for one part


class Task:
    def __init__(self, seed):
        rng = np.random.default_rng(seed)
        start = rng.uniform((0.20, -0.15, 0.25), (0.45, 0.15, 0.40))
        self.table = Table(SRC / 'pick_sim' / 'models' / 'table.xml', start, seed)
        self.suction = 0.0
        self.table.step(0.2)

    def state(self):
        """What the policy may know about the arm: four joints, and whether the suction is on."""
        return np.array([*self.table.joints(), self.suction], np.float32)

    def part(self):
        """What a camera would have found: the place of the part."""
        return np.array(self.table.part_places()[0][:2], np.float32)

    def act(self, action):
        self.suction = float(action[4] > 0.5)
        self.table.set_joints(action[:4])
        self.table.suction(self.suction)
        self.table.step(1 / FPS)

    def done(self):
        return self.table.part_places()[0][2] > 0.06  # lifted by at least 5 cm


class Teacher:
    """Knows the way by rules: above the part, down, suction, up."""

    def __init__(self, task):
        x, y = task.part()
        above, touch, lifted = (x, y, 0.12), (x, y, 0.02), (x, y, 0.14)
        # Suction only at the bottom. If it's on during the way down, that looks like the way up to the policy
        self.way = [(above, 0.0), (touch, 0.0), (touch, 0.0), (touch, 1.0), (touch, 1.0), (lifted, 1.0)]
        self.tip = to_point(*task.state()[:4])

    def next(self):
        goal, suction = self.way[0]
        self.tip = step_toward(self.tip, goal, 0.03)
        if self.tip == tuple(goal) and len(self.way) > 1:
            self.way.pop(0)
        return np.array([*to_joints(*self.tip), suction], np.float32)
