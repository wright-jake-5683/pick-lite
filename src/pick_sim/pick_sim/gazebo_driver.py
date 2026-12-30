"""The driver for the arm in Gazebo: turns points into joint angles for ros2_control."""

from sensor_msgs.msg import JointState
from std_msgs.msg import Float64MultiArray

from pick_sim.driver import SimDriver, run
from pick_sim.kinematics import JOINTS


class GazeboDriver(SimDriver):
    def __init__(self):
        super().__init__('arm_driver')
        self.angles = None
        self.motors = self.create_publisher(Float64MultiArray, 'motors/commands', 10)
        self.create_subscription(JointState, 'joint_states', self.on_joints, 10)

    def on_joints(self, msg):
        found = dict(zip(msg.name, msg.position, strict=True))
        if all(j in found for j in JOINTS):
            self.angles = tuple(found[j] for j in JOINTS)

    def send_joints(self, angles):
        self.motors.publish(Float64MultiArray(data=angles))

    def read_joints(self):
        return self.angles


def main():
    run(GazeboDriver)
