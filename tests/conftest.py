"""Shared fakes. No test touches the network or needs an API key."""

import json
from types import SimpleNamespace

import pytest

from groundcheck.judge import JudgeError
from groundcheck.models import AppResponse, Context, GoldenItem


class FakeJudge:
    """Scripted judge: queue replies per schema name; a JudgeError instance is raised."""

    model = "fake-judge"

    def __init__(self, **replies):
        self.replies = {name: list(queue) for name, queue in replies.items()}
        self.prompts = []
        self.tokens_used = 0

    def complete_json(self, prompt, schema, check=None):
        self.prompts.append(prompt)
        queue = self.replies.get(schema.__name__)
        assert queue, f"unexpected {schema.__name__} call"
        reply = queue.pop(0)
        if isinstance(reply, JudgeError):
            raise reply
        result = schema.model_validate(reply)
        if check:
            check(result)
        self.tokens_used += 10
        return result


def claims(*texts):
    return {"claims": list(texts)}


def verdicts(*labels):
    return {"verdicts": [{"index": i, "label": label} for i, label in enumerate(labels, 1)]}


class FakeGroq:
    """Stands in for the Groq SDK client. Each reply is a string or an exception."""

    def __init__(self, *replies):
        self.replies = list(replies)
        self.calls = []
        self.chat = SimpleNamespace(completions=SimpleNamespace(create=self._create))

    def _create(self, **kwargs):
        self.calls.append(kwargs)
        reply = self.replies.pop(0)
        if isinstance(reply, Exception):
            raise reply
        content = reply if isinstance(reply, str) else json.dumps(reply)
        return SimpleNamespace(
            choices=[SimpleNamespace(message=SimpleNamespace(content=content))],
            usage=SimpleNamespace(total_tokens=7),
        )


@pytest.fixture
def context():
    return Context(id="c1", source="odyssey.txt", text="Ariadne gave Theseus a clew of   thread.")


def make_item(**overrides):
    data = {
        "id": "x-1",
        "app": "test",
        "question": "Who gave Theseus the thread?",
        "answerable": True,
        "reference_answer": "Ariadne",
    }
    data.update(overrides)
    if not data["answerable"]:
        data["reference_answer"] = None
    return GoldenItem.model_validate(data)


def adapter_for(answer, *contexts):
    def run(question):
        return AppResponse(answer=answer, contexts=list(contexts))

    return run
