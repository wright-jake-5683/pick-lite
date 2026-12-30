"""The lowest layer in MuJoCo: takes the place of the pretend camera and of the driver."""

from ament_index_python.packages import get_package_share_path
from cv_bridge import CvBridge
from rclpy.qos import qos_profile_sensor_data
from sensor_msgs.msg import Image
from std_srvs.srv import SetBool

from pick_sim.driver import RATE, START, SimDriver, run
from pick_sim.table import Table


class MujocoTable(SimDriver):
    def __init__(self):
        super().__init__('table_sim')
        seed = self.declare_parameter('seed', 1).value
        self.table = Table(get_package_share_path('pick_sim') / 'models' / 'table.xml', START, seed)
        self.bridge = CvBridge()
        self.images = self.create_publisher(Image, 'wrist/image', qos_profile_sensor_data)
        self.create_service(SetBool, 'gripper/suction', self.on_suction)
        self.create_timer(1.0 / self.declare_parameter('rate', 10.0).value, self.take_picture)
        self.get_logger().info(f'{len(self.table.parts)} parts on the table in MuJoCo')

    def send_joints(self, angles):
        self.table.set_joints(angles)
        self.table.step(1 / RATE)

    def read_joints(self):
        return self.table.joints()

    def on_suction(self, request, response):
        self.table.suction(request.data)
        response.success, response.message = (True, 'suction on' if request.data else 'suction off')
        return response

    def take_picture(self):
        msg = self.bridge.cv2_to_imgmsg(self.table.picture(), 'mono8')
        msg.header.stamp, msg.header.frame_id = (self.get_clock().now().to_msg(), 'wrist_camera')
        self.images.publish(msg)


def main():
    run(MujocoTable)
