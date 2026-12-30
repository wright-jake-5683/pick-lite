"""The table in MuJoCo: arm, camera, suction cup and parts. No ROS in here."""

import os
import platform

import numpy as np

if platform.system() == 'Linux':
    os.environ.setdefault('MUJOCO_GL', 'egl')  # draws without a window, also over SSH
import mujoco  # noqa: E402

from pick_sim.kinematics import to_joints  # noqa: E402
from wrist_camera import scene  # noqa: E402

MOTORS, SUCTION = slice(0, 4), 4


class Table:
    def __init__(self, model_file, start, seed=1):
        self.model = mujoco.MjModel.from_xml_path(str(model_file))
        self.data = mujoco.MjData(self.model)
        self.parts = [i for i in range(self.model.nbody) if self.model.body(i).name.startswith('part')]
        self.data.qpos[MOTORS] = self.data.ctrl[MOTORS] = to_joints(*start)
        self.scatter(np.random.default_rng(seed))
        self.renderer, self.painted, self.rng = None, False, np.random.default_rng(seed)

    def scatter(self, rng):
        """New places for the parts, at least 5 cm apart."""
        places = []
        while len(places) < len(self.parts):
            new = rng.uniform((0.22, -0.18), (0.48, 0.14))
            if all(np.linalg.norm(new - p) > 0.05 for p in places):
                places.append(new)
        for body, (x, y) in zip(self.parts, places, strict=True):
            at = self.model.jnt_qposadr[self.model.body_jntadr[body]]
            self.data.qpos[at : at + 7] = x, y, 0.01, 1, 0, 0, 0
        mujoco.mj_forward(self.model, self.data)

    def step(self, seconds):
        mujoco.mj_step(self.model, self.data, round(seconds / self.model.opt.timestep))

    def set_joints(self, angles):
        self.data.ctrl[MOTORS] = angles

    def joints(self):
        return tuple(self.data.qpos[MOTORS])

    def suction(self, on):
        self.data.ctrl[SUCTION] = float(on)

    def part_places(self):
        return [tuple(self.data.xpos[i]) for i in self.parts]

    def in_tray(self):
        return sum(abs(x - 0.35) < 0.09 and abs(y - 0.26) < 0.045 for x, y, _ in self.part_places())

    def picture(self, camera='wrist', width=640, height=480):
        """What the camera sees, in gray."""
        if self.renderer is None and not self.painted:
            try:
                self.renderer = mujoco.Renderer(self.model, height, width)
            except Exception as why:  # each system has its own kind of error here
                print(f'No 3D pictures on this computer ({why}), so the parts are painted instead.', flush=True)
                self.painted = True
        if self.painted:
            return scene.draw([(x, y) for x, y, _ in self.part_places()], self.rng)
        self.renderer.update_scene(self.data, camera)
        return (self.renderer.render() @ (0.299, 0.587, 0.114)).astype(np.uint8)
