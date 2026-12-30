"""Twenty recordings with a known fault, several tries each:

uv run inspect eval evals.py --model none -T helper=qwen3:4b --epochs 3
"""

import json
import os
from pathlib import Path

from inspect_ai import Task, task
from inspect_ai.dataset import Sample
from inspect_ai.scorer import Score, accuracy, grouped, scorer, stderr
from inspect_ai.solver import solver
from pick_harness.loop import look_into
from pick_harness.models import pick
from pick_harness.rule import by_rule
from pick_harness.server import robot

CASES = Path(__file__).parent / os.environ.get('PICK_CASES', 'cases')


@solver
def looks(helper):
    async def solve(state, generate):
        async with robot(state.input_text) as (tools, run_tool):
            if helper == 'rule':
                report, more = await by_rule(state.input_text, run_tool), {'ended': 'reported', 'steps': 0}
            else:
                result = await look_into(state.input_text, pick(helper), tools, run_tool)
                report = result.report
                more = {k: getattr(result, k) for k in ('ended', 'steps', 'tokens', 'seconds', 'dollars', 'calls')}
        state.metadata |= {**more, 'report': report.model_dump() if report else None}
        return state

    return solve


@scorer(metrics=[grouped(accuracy(), 'kind'), stderr()])
def right_suspect():
    """Scored by a rule, since there's exactly one right answer. No second model needed."""

    async def score(state, target):
        report = state.metadata['report']
        said = report['suspect'] if report else f'no report ({state.metadata["ended"]})'
        return Score(value='C' if said == target.text else 'I', answer=said, explanation=json.dumps(report))

    return score


@task
def faults(helper='qwen3:4b'):
    answers = json.loads((CASES / 'answers.json').read_text())
    return Task(
        dataset=[Sample(id=name, input=name, target=kind, metadata={'kind': kind}) for name, kind in answers.items()],
        solver=looks(helper),
        scorer=right_suspect(),
    )
