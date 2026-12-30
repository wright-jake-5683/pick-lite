"""The tools as an MCP server. Runs with ROS's Python: ros/run.sh server.py"""

import functools

from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import ToolError
from mcp.types import ToolAnnotations
from tools import ALL

mcp = MCPServer(
    'pick-lite',
    instructions='Read-only look at recordings of pick-lite and at the running robot. Start with list_topics.',
    log_level='WARNING',
)


def explained(tool):
    """Mistakes of the caller go back with their text. Without this, the model only reads "Error executing tool"."""

    @functools.wraps(tool)
    def run(*args, **kwargs):
        try:
            return tool(*args, **kwargs)
        except ValueError as e:
            raise ToolError(str(e)) from None

    return run


for tool in ALL:
    mcp.tool(annotations=ToolAnnotations(read_only_hint=True), structured_output=False)(explained(tool))

if __name__ == '__main__':
    mcp.run()
