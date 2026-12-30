"""The loop: ask the model, run the tools it wants, give back the results, and stop in time."""

import asyncio
import json
import time
from dataclasses import dataclass, field

from pydantic import ValidationError

from pick_harness.models import as_dict
from pick_harness.report import SYSTEM, TOOL, Report

FREE = {'list_topics', 'read_messages', 'search_log', 'look_live'}  # may be used without asking a person


@dataclass
class Limits:
    steps: int = 12
    seconds: float = 300
    dollars: float = 0.25
    repeats: int = 3  # the same call with the same arguments


@dataclass
class Result:
    report: Report | None = None
    ended: str = ''
    steps: int = 0
    tokens: int = 0
    dollars: float = 0.0
    seconds: float = 0.0
    calls: list = field(default_factory=list)


def nobody(call):
    """The default for calls that need a yes: there is no person here, so the answer is no."""
    return False


async def look_into(recording, model, tools, run_tool, limits=None, approve=nobody, write=lambda event: None):
    """tools: name, description and schema of each. run_tool(name, arguments) returns (text, went_wrong)."""
    limits, result, began, asked = limits or Limits(), Result(), time.monotonic(), {}
    known = {t['name'] for t in tools}
    model.start(SYSTEM, f'What is wrong in the recording "{recording}"?')
    write({'what': 'start', 'recording': recording, 'model': model.name})

    while True:
        result.seconds = time.monotonic() - began
        if result.steps >= limits.steps:
            result.ended = 'too many steps'
        elif result.seconds > limits.seconds:
            result.ended = 'too much time'
        elif result.dollars > limits.dollars:
            result.ended = 'too much money'
        if result.ended:
            break

        try:  # the time that's left also applies while we're waiting
            answer = await asyncio.wait_for(model.ask([*tools, TOOL]), limits.seconds - result.seconds)
        except TimeoutError:
            result.ended = 'too much time'
            break
        result.steps += 1
        result.tokens += answer.tokens_in + answer.tokens_out
        result.dollars += answer.dollars
        write({'what': 'answer', 'answer': as_dict(answer)})
        if answer.stopped == 'done':  # it talks instead of handing in the form
            model.say('Please use the tools, and hand in your result with report.')
            continue
        if answer.stopped != 'tools':  # cut off, refused, or anything we don't know
            result.ended = answer.stopped
            break

        results = []
        for call in answer.calls:
            result.calls.append(call.name)
            key = call.name + json.dumps(call.arguments, sort_keys=True)
            asked[key] = asked.get(key, 0) + 1
            if asked[key] >= limits.repeats:
                result.ended = 'going round in circles'
            if call.arguments is None:
                text, bad = 'Those arguments are not valid JSON.', True
            elif call.name == 'report':
                try:
                    result.report = Report(**call.arguments)
                    result.ended = 'reported'
                    text, bad = 'Thank you.', False
                except ValidationError as e:
                    text, bad = '; '.join(f'{x["loc"][0]}: {x["msg"]}' for x in e.errors()), True
            elif call.name not in known:
                text, bad = f'There is no tool "{call.name}". There are: {", ".join(sorted(known))}.', True
            elif call.name not in FREE and not approve(call):
                text, bad = 'A person has said no to this.', True
            else:
                text, bad = await run_tool(call.name, call.arguments)
                if asked[key] > 1:
                    text += '\n(You have asked exactly this before. Look somewhere else, or call report.)'
            write({'what': 'tool', 'name': call.name, 'arguments': call.arguments, 'text': text, 'bad': bad})
            results.append((call, text, bad))
        if result.ended:
            break
        model.give(results)

    result.seconds = time.monotonic() - began
    write({'what': 'end', 'ended': result.ended, 'report': result.report and result.report.model_dump()})
    return result
