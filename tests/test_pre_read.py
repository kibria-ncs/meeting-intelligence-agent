import asyncio
from types import SimpleNamespace

import pytest
from mistralai import agents

from meeting_intelligence import extractors, pre_read
from meeting_intelligence.schemas import PreReadResult

LEDGER = "## Meeting: design sync\n### Action items\n- draft form — owner: Bob — deadline: Friday"


class FakeChat:
    def __init__(self, parsed):
        self.parsed = parsed
        self.calls = []

    async def parse_async(self, response_format, **kwargs):
        self.calls.append({"response_format": response_format, **kwargs})
        message = SimpleNamespace(parsed=self.parsed)
        return SimpleNamespace(choices=[SimpleNamespace(message=message)])


class FakeClient:
    def __init__(self, parsed):
        self.chat = FakeChat(parsed)


def run(coro):
    return asyncio.run(coro)


def test_pre_read_returns_structured_result(monkeypatch):
    expected = PreReadResult()
    client = FakeClient(expected)
    monkeypatch.setattr(extractors, "_get_client", lambda: client)
    result = run(pre_read.compile_meeting_pre_read(LEDGER, "design review on Friday"))
    assert result is expected
    call = client.chat.calls[0]
    assert call["response_format"] is PreReadResult
    assert "design review on Friday" in call["messages"][1]["content"]
    assert LEDGER in call["messages"][1]["content"]
    assert "ONLY information explicitly stated" in call["messages"][0]["content"]


def test_pre_read_rejects_empty_ledger():
    with pytest.raises(agents.ToolError, match="ledger is empty"):
        run(pre_read.compile_meeting_pre_read("  ", "design review"))
