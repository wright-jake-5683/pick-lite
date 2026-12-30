"""Lets a model look for the fault in one recording: uv run look.py rec-01 --model qwen3:4b"""

import argparse
import asyncio
import json
from contextlib import nullcontext
from pathlib import Path

from pick_harness.loop import Limits, look_into
from pick_harness.models import pick
from pick_harness.server import robot
from pick_harness.trace import traced


def show(event):
    if event['what'] == 'tool':
        arguments = ', '.join(f'{k}={v!r}' for k, v in (event['arguments'] or {}).items() if k != 'recording')
        lines = event['text'].splitlines()
        print(f'  {event["name"]}({arguments})')
        print(f'      {"error: " if event["bad"] else ""}{lines[0][:90] if lines else ""}')


def ask_person(call):
    return input(f'  The model wants {call.name}({call.arguments}). Allow it? [y/N] ').strip().lower() == 'y'


async def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('recording')
    p.add_argument('--model', default='qwen3:4b', help='claude-…, a local one, or a log to play again')
    p.add_argument('--steps', type=int, default=Limits.steps)
    p.add_argument('--dollars', type=float, default=Limits.dollars)
    p.add_argument('--log', help='write each step into this file')
    p.add_argument('--trace', action='store_true', help='send each step to MLflow on localhost:5000')
    a = p.parse_args()
    events = []

    def write(event):
        events.append(event)
        show(event)

    limits = Limits(steps=a.steps, dollars=a.dollars)
    async with robot(a.recording) as (tools, run_tool):
        with traced(pick(a.model), run_tool, a.recording) if a.trace else nullcontext((pick(a.model), run_tool)) as x:
            result = await look_into(a.recording, x[0], tools, x[1], limits, ask_person, write)
    if a.log:
        Path(a.log).parent.mkdir(parents=True, exist_ok=True)
        Path(a.log).write_text(''.join(json.dumps(e) + '\n' for e in events))
    if result.report:
        print(f'{result.report.suspect}, from second {result.report.second:g}: {result.report.evidence}')
    else:
        print('no report')
    print(
        f'{result.ended}: {result.steps} steps, {result.tokens} tokens, {result.seconds:.0f} s, ${result.dollars:.3f}'
    )


asyncio.run(main())
