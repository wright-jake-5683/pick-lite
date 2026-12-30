"""A second server, for the one thing the helper may do besides looking: stop the arm. The loop asks a person first.

There's deliberately no tool for enabling the arm. Whoever wants to do that is standing next to it.
"""

import rclpy
from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import ToolError
from mcp.types import ToolAnnotations
from std_srvs.srv import SetBool

mcp = MCPServer('pick-lite-act', log_level='WARNING')


@mcp.tool(annotations=ToolAnnotations(read_only_hint=False, destructive_hint=False, idempotent_hint=True))
def stop_arm(reason: str) -> str:
    """Stops the arm of the robot that's running now. A person is asked first and sees your reason."""
    if not rclpy.ok():
        rclpy.init()
    node = rclpy.create_node('pick_harness_acts')
    try:
        client = node.create_client(SetBool, '/arm/enable')
        if not client.wait_for_service(timeout_sec=3):
            raise ToolError('No arm is running: nobody offers /arm/enable.')
        future = client.call_async(SetBool.Request(data=False))
        rclpy.spin_until_future_complete(node, future, timeout_sec=3)
        if future.result() is None:
            raise ToolError('The arm did not answer within 3 seconds.')
        return future.result().message
    finally:
        node.destroy_node()


if __name__ == '__main__':
    mcp.run()
