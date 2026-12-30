"""Sends each step to MLflow, so that a run can be looked at as a tree in the browser."""

from contextlib import contextmanager

import mlflow
from mlflow.entities import SpanType


@contextmanager
def traced(model, run_tool, recording):
    """Gives (model, run_tool) that report each call. Everything inside belongs to one tree."""
    mlflow.set_tracking_uri('http://localhost:5000')
    mlflow.set_experiment('pick-harness')
    ask = model.ask

    async def traced_ask(tools):
        with mlflow.start_span('ask the model', span_type=SpanType.LLM) as span:
            answer = await ask(tools)
            span.set_outputs(answer)
            span.set_attributes({'tokens in': answer.tokens_in, 'tokens out': answer.tokens_out})
            return answer

    async def traced_tool(name, arguments):
        with mlflow.start_span(name, span_type=SpanType.TOOL) as span:
            span.set_inputs(arguments)
            text, bad = await run_tool(name, arguments)
            span.set_outputs({'text': text, 'went wrong': bad})
            return text, bad

    model.ask = traced_ask
    with mlflow.start_span(recording, span_type=SpanType.AGENT) as whole:
        whole.set_inputs({'recording': recording, 'model': model.name})
        yield model, traced_tool
