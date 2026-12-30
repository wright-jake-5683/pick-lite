"""Connects to the MCP servers in ros/. They run with ROS's Python, we run with ours."""

import os
from contextlib import asynccontextmanager
from pathlib import Path

from mcp import Client, StdioServerParameters

ROS = Path(__file__).parent.parent / 'ros'


@asynccontextmanager
async def robot(file='server.py', without=('look_live',)):
    """Gives (tools, run_tool) for the loop. For recordings, the look at the running robot would only mislead."""
    # The server gets only what ROS needs from our environment. The keys for the model stay here.
    env = {k: v for k, v in os.environ.items() if k.startswith(('ROS_', 'RMW_', 'PICK_'))}
    async with Client(StdioServerParameters(command=str(ROS / 'run.sh'), args=[file], env=env)) as client:
        listed = (await client.list_tools()).tools
        tools = [
            {'name': t.name, 'description': t.description, 'schema': t.input_schema}
            for t in listed
            if t.name not in without
        ]

        async def run_tool(name, arguments):
            answer = await client.call_tool(name, arguments)
            return ''.join(c.text for c in answer.content if c.type == 'text'), bool(answer.is_error)

        yield tools, run_tool
