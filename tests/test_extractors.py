import asyncio
from types import SimpleNamespace

import pytest
from mistralai import agents

from meeting_intelligence import extractors
from meeting_intelligence.schemas import (
    ActionItemsResult,
    DeadlinesResult,
    DecisionsResult,
    OwnersResult,
    ParticipantsResult,
    SummaryResult,
    UnresolvedTopicsResult,
)

MEETING_TEXT = "Alice: I will send the report by Friday. Bob: I will review the budget."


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


def make_client(parsed):
    return FakeClient(parsed)


TOOL_CASES = [
    (extractors.extract_participants, ParticipantsResult()),
    (extractors.summarize_discussion, SummaryResult()),
    (extractors.identify_decisions, DecisionsResult()),
    (extractors.extract_action_items, ActionItemsResult()),
    (extractors.identify_task_owners, OwnersResult()),
    (extractors.detect_deadlines, DeadlinesResult()),
    (extractors.track_unresolved_topics, UnresolvedTopicsResult()),
]


@pytest.mark.parametrize("tool,expected", TOOL_CASES, ids=[t[0].name for t in TOOL_CASES])
def test_tool_returns_structured_result(monkeypatch, tool, expected):
    client = make_client(expected)
    monkeypatch.setattr(extractors, "_get_client", lambda: client)
    result = run(tool(MEETING_TEXT))
    assert result is expected
    call = client.chat.calls[0]
    assert call["response_format"] is type(expected)
    assert call["model"] == extractors.EXTRACTION_MODEL
    system_prompt = call["messages"][0]["content"]
    assert "ONLY information explicitly stated" in system_prompt
    assert call["messages"][1] == {"role": "user", "content": MEETING_TEXT}


@pytest.mark.parametrize("tool,expected", TOOL_CASES, ids=[t[0].name for t in TOOL_CASES])
def test_tool_rejects_empty_text(tool, expected):
    with pytest.raises(agents.ToolError, match="empty"):
        run(tool("   "))


def test_missing_api_key_raises_tool_error(monkeypatch):
    monkeypatch.delenv("MISTRAL_API_KEY", raising=False)
    monkeypatch.delenv("MISTRAL_SA_TOKEN_PATH", raising=False)
    with pytest.raises(agents.ToolError, match="No Mistral credential"):
        run(extractors.extract_action_items(MEETING_TEXT))


def test_client_from_env_key(monkeypatch):
    monkeypatch.setenv("MISTRAL_API_KEY", "test-key")
    monkeypatch.delenv("MISTRAL_SA_TOKEN_PATH", raising=False)
    client = extractors._get_client()
    assert client is not None


def test_unreadable_model_result_raises_tool_error(monkeypatch):
    client = make_client(None)
    monkeypatch.setattr(extractors, "_get_client", lambda: client)
    with pytest.raises(agents.ToolError, match="unreadable"):
        run(extractors.extract_action_items(MEETING_TEXT))


def test_run_extraction_accepts_injected_client():
    expected = ActionItemsResult()
    client = make_client(expected)
    result = run(extractors.run_extraction("prompt", MEETING_TEXT, ActionItemsResult, client=client))
    assert result is expected
