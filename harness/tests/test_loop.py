"""Tests of the harness itself. They need neither a model nor ROS: the answers are prepared."""

import asyncio

from pick_harness.loop import Limits, look_into
from pick_harness.models import Answer, Call, Recorded

TOOLS = [{'name': n, 'description': '', 'schema': {}} for n in ('list_topics', 'stop_arm')]
GOOD = {'suspect': 'camera_stops', 'second': 6.4, 'evidence': 'no pictures after 6.4 s'}


def answers(*calls, dollars=0.0):
    """A model that always answers with the calls given, one after the other, and then repeats the last one."""
    model = Recorded('/dev/null')
    model.given = []

    async def ask(tools):
        name, arguments = calls[min(model.at, len(calls) - 1)]
        model.at += 1
        return Answer(calls=[Call(str(model.at), name, arguments)], dollars=dollars, stopped='tools')

    model.ask, model.give = ask, model.given.extend
    return model


def run(model, limits=None, **more):
    used = []

    async def run_tool(name, arguments):
        used.append(name)
        return 'fine', False

    return asyncio.run(look_into('rec-01', model, TOOLS, run_tool, limits, **more)), used


def test_a_good_report_ends_it():
    result, used = run(answers(('list_topics', {}), ('report', GOOD)))
    assert (result.ended, result.steps, used) == ('reported', 2, ['list_topics'])


def test_a_bad_report_goes_back_with_a_reason():
    model = answers(('report', {**GOOD, 'suspect': 'broken'}), ('report', GOOD))
    result, _ = run(model)
    assert result.ended == 'reported' and result.steps == 2
    assert 'suspect' in model.given[0][1] and model.given[0][2]


def test_it_stops_when_going_round_in_circles():
    result, used = run(answers(('list_topics', {})))
    assert result.ended == 'going round in circles' and result.report is None and len(used) == 3


def test_steps_and_money_are_limited():
    many = [('list_topics', {'n': i}) for i in range(99)]
    assert run(answers(*many), Limits(steps=5))[0].steps == 5
    assert run(answers(*many, dollars=0.10))[0].ended == 'too much money'


def test_an_answer_that_never_comes():
    model = answers(('list_topics', {}))
    model.ask = lambda tools: asyncio.sleep(60)
    assert run(model, Limits(seconds=0.05))[0].ended == 'too much time'


def test_acting_needs_a_yes():
    calls = ('stop_arm', {'reason': 'x'}), ('report', GOOD)
    assert run(answers(*calls))[1] == []
    assert run(answers(*calls), approve=lambda call: True)[1] == ['stop_arm']


def test_an_unknown_tool_and_broken_json_dont_crash_it():
    model = answers(('enable_arm', {}), ('list_topics', None), ('report', GOOD))
    result, used = run(model)
    assert result.ended == 'reported' and used == []
    assert 'There is no tool' in model.given[0][1] and 'not valid JSON' in model.given[1][1]
