"""Three kinds of models behind one small interface: hosted, local, and recorded.

start(system, question) begins a conversation, ask(tools) returns an Answer, give(results) hands back what the
tools have said. Each class keeps its conversation in the format of its provider and only ever adds to it.
"""

import json
import os
from dataclasses import asdict, dataclass, field

# dollars for a million tokens, in and out. Prices change: look them up before you rely on them (December 2026).
PRICES = {'claude-opus-5-6': (4.00, 20.00), 'claude-sonnet-5-6': (2.00, 10.00), 'claude-haiku-5-5': (0.10, 0.50)}


@dataclass
class Call:
    id: str
    name: str
    arguments: dict | None  # None: what the model wrote wasn't valid JSON


@dataclass
class Answer:
    text: str = ''
    calls: list[Call] = field(default_factory=list)
    tokens_in: int = 0
    tokens_out: int = 0
    dollars: float = 0.0
    stopped: str = 'done'  # done, tools, or why it broke off


class Hosted:
    """Claude over the internet. Signs in with `ant auth login` or ANTHROPIC_API_KEY."""

    def __init__(self, name='claude-opus-5-6'):
        import anthropic

        self.name, self.client = name, anthropic.AsyncAnthropic()

    def start(self, system, question):
        self.system, self.messages = system, [{'role': 'user', 'content': question}]

    async def ask(self, tools):
        reply = await self.client.messages.create(
            model=self.name,
            max_tokens=16000,
            system=self.system,
            messages=self.messages,
            tools=[{'name': t['name'], 'description': t['description'], 'input_schema': t['schema']} for t in tools],
        )
        self.messages.append({'role': 'assistant', 'content': reply.content})  # all of it, not only the text
        a, b = reply.usage.input_tokens, reply.usage.output_tokens
        price = PRICES[self.name]
        return Answer(
            text=''.join(block.text for block in reply.content if block.type == 'text'),
            calls=[Call(b.id, b.name, b.input) for b in reply.content if b.type == 'tool_use'],
            tokens_in=a,
            tokens_out=b,
            dollars=(a * price[0] + b * price[1]) / 1e6,
            stopped={'end_turn': 'done', 'tool_use': 'tools'}.get(reply.stop_reason, reply.stop_reason),
        )

    def give(self, results):
        blocks = [
            {'type': 'tool_result', 'tool_use_id': call.id, 'content': text, 'is_error': bad}
            for call, text, bad in results
        ]
        self.messages.append({'role': 'user', 'content': blocks})

    def say(self, text):
        self.messages.append({'role': 'user', 'content': text})


class Local:
    """A model on your own computer, through Ollama or vLLM. Both speak OpenAI's language."""

    def __init__(self, name='qwen3:4b'):
        import openai

        address = os.environ.get('LOCAL_MODEL_URL', 'http://localhost:11434/v1')
        self.name, self.client = name, openai.AsyncOpenAI(base_url=address, api_key='not-needed')
        # none, low, medium or high: how long it thinks first. On a processor, thinking takes minutes
        self.more = {'reasoning_effort': os.environ['LOCAL_THINKING']} if 'LOCAL_THINKING' in os.environ else {}

    def start(self, system, question):
        self.messages = [{'role': 'system', 'content': system}, {'role': 'user', 'content': question}]

    async def ask(self, tools):
        reply = await self.client.chat.completions.create(
            model=self.name,
            messages=self.messages,
            max_tokens=2000,  # a small model sometimes finds no end
            **self.more,
            tools=[
                {
                    'type': 'function',
                    'function': {'name': t['name'], 'description': t['description'], 'parameters': t['schema']},
                }
                for t in tools
            ],
        )
        choice = reply.choices[0]
        self.messages.append(choice.message.model_dump(exclude_none=True))
        calls = []
        for call in choice.message.tool_calls or []:
            try:
                arguments = json.loads(call.function.arguments)
            except json.JSONDecodeError:
                arguments = None
            calls.append(Call(call.id, call.function.name, arguments))
        return Answer(
            text=choice.message.content or '',
            calls=calls,
            tokens_in=reply.usage.prompt_tokens,
            tokens_out=reply.usage.completion_tokens,
            stopped='tools' if calls else {'stop': 'done'}.get(choice.finish_reason, choice.finish_reason),
        )

    def give(self, results):
        for call, text, _ in results:
            self.messages.append({'role': 'tool', 'tool_call_id': call.id, 'content': text})

    def say(self, text):
        self.messages.append({'role': 'user', 'content': text})


class Recorded:
    """Plays the answers from a log once more, in the same order. Costs nothing and needs no model."""

    def __init__(self, file):
        self.name = f'recorded:{file}'
        with open(file) as lines:
            self.answers = [e['answer'] for e in map(json.loads, lines) if e['what'] == 'answer']

    def start(self, system, question):
        self.at = 0

    async def ask(self, tools):
        if self.at == len(self.answers):
            return Answer(stopped='the recording is over')
        saved = dict(self.answers[self.at])
        self.at += 1
        return Answer(**{**saved, 'calls': [Call(**c) for c in saved['calls']], 'dollars': 0.0})

    def give(self, results):
        pass

    def say(self, text):
        pass


def pick(wish):
    """claude-…: hosted. A file ending in .jsonl: recorded. Everything else: local."""
    if wish.startswith('claude-'):
        return Hosted(wish)
    return Recorded(wish) if wish.endswith('.jsonl') else Local(wish)


as_dict = asdict
