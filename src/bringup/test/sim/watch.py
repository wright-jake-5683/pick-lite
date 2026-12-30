"""Watches a running simulation: python3 watch.py pick|sort. Ends with 0 when the arm has done its work.

pick: the gripper stands above the part that was chosen (Gazebo). sort: three parts lie in the tray (MuJoCo).
"""

import math
import sys
import time

import rclpy
from geometry_msgs.msg import PoseStamped
from std_srvs.srv import SetBool

from pick_interfaces.msg import Parts


def main(job, limit):
    rclpy.init()
    node, seen, start = rclpy.create_node('watch'), {}, time.monotonic()
    node.create_subscription(PoseStamped, 'arm/command', lambda m: seen.update(goal=m.pose.position), 10)
    node.create_subscription(PoseStamped, 'arm/pose', lambda m: seen.update(at=m.pose.position), 10)
    node.create_subscription(Parts, 'parts', lambda m: seen.update(parts=m.parts), 10)

    def wait(condition, what):
        while not condition():
            if time.monotonic() - start > limit:
                sys.exit(f'FAIL: waited {limit} s for {what}. Seen so far: {sorted(seen)}')
            rclpy.spin_once(node, timeout_sec=0.05)
        print(f'{time.monotonic() - start:5.1f} s  {what}', flush=True)

    enable = node.create_client(SetBool, 'arm/enable')
    wait(lambda: {'parts', 'at', 'goal'} <= seen.keys(), 'parts, a command and a pose')
    wait(enable.service_is_ready, '/arm/enable')
    answer = enable.call_async(SetBool.Request(data=True))
    wait(answer.done, 'arm enabled')
    if job == 'sort':
        wait(lambda: sum(p.y > 0.20 for p in seen['parts']) == 3, 'three parts in the tray')
    else:

        def off():
            a, b = seen['at'], seen['goal']
            return math.dist((a.x, a.y, a.z), (b.x, b.y, b.z))

        wait(lambda: off() < 0.005, 'gripper above the part')
    rclpy.shutdown()


if __name__ == '__main__':
    main(sys.argv[1], float(sys.argv[2]) if len(sys.argv) > 2 else 90)
