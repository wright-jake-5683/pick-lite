"""Connects to the MCP servers in ros/. They run with ROS's Python, we run with ours."""

import os
from contextlib import asynccontextmanager
from pathlib import Path

from mcp import Client, StdioServerParameters

ROS = Path(__file__).parent.parent / 'ros'


def known(schema, recording):
    """Takes out what we fill in ourselves."""
    if not recording:
        return schema
    return {
        **schema,
        'properties': {k: v for k, v in schema['properties'].items() if k != 'recording'},
        'required': [k for k in schema.get('required', []) if k != 'recording'],
    }


@asynccontextmanager
async def robot(recording=None, file='server.py', without=('look_live',)):
    """Gives (tools, run_tool) for the loop. For recordings, the look at the running robot would only mislead.

    With a recording, the model isn't asked for its name: we know it, and it can't look into any other one.
    """
    # The server gets only what ROS needs from our environment. The keys for the model stay here.
    env = {k: v for k, v in os.environ.items() if k.startswith(('ROS_', 'RMW_', 'PICK_'))}
    async with Client(StdioServerParameters(command=str(ROS / 'run.sh'), args=[file], env=env)) as client:
        listed = (await client.list_tools()).tools
        tools = [
            {'name': t.name, 'description': t.description, 'schema': known(t.input_schema, recording)}
            for t in listed
            if t.name not in without
        ]

        async def run_tool(name, arguments):
            answer = await client.call_tool(name, {**arguments, 'recording': recording} if recording else arguments)
            return ''.join(c.text for c in answer.content if c.type == 'text'), bool(answer.is_error)

        yield tools, run_tool
