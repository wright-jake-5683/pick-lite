"""Listens to /wrist/image and publishes what lies on the table on /parts."""
import rclpy
from cv_bridge import CvBridge
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from sensor_msgs.msg import Image

from part_detector.find import find_parts, to_meters
from pick_interfaces.msg import Part, Parts


class Detector(Node):
    def __init__(self):
        super().__init__('part_detector')
        self.declare_parameter('threshold', 120)
        self.bridge = CvBridge()
        self.pub = self.create_publisher(Parts, 'parts', 10)
        self.create_subscription(Image, 'wrist/image', self.on_image, qos_profile_sensor_data)

    def on_image(self, msg):
        picture = self.bridge.imgmsg_to_cv2(msg, 'bgr8')
        out = Parts()
        out.header.stamp = msg.header.stamp    # the time of the picture, not of the calculation
        out.header.frame_id = 'base'
        for u, v, score in find_parts(picture, self.get_parameter('threshold').value):
            x, y = to_meters(u, v)
            out.parts.append(Part(x=x, y=y, score=score))
        self.pub.publish(out)
        self.get_logger().info(f'{len(out.parts)} parts', throttle_duration_sec=5.0)


def main():
    rclpy.init()
    node = Detector()
    try:
        rclpy.spin(node)
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    except Exception:
        if rclpy.ok():    # while ROS shuts down, a last message may fail; that's no fault
            raise
    finally:
        node.destroy_node()
        rclpy.try_shutdown()


if __name__ == '__main__':
    main()
