import importlib.util
from pathlib import Path
from types import SimpleNamespace

import pytest

SPEC = importlib.util.spec_from_file_location(
    "run_evaluation",
    Path(__file__).parent.parent / "evals" / "run_evaluation.py",
)
run_evaluation = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(run_evaluation)


def test_content_text_from_string():
    assert run_evaluation._content_text("0.8") == "0.8"


def test_content_text_from_dict_chunks():
    chunks = [{"type": "text", "text": "0."}, {"type": "text", "text": "8"}]
    assert run_evaluation._content_text(chunks) == "0.8"


def test_content_text_from_objects():
    chunks = [SimpleNamespace(text="1.0"), SimpleNamespace(text="")]
    assert run_evaluation._content_text(chunks) == "1.0"


def test_content_text_none():
    assert run_evaluation._content_text(None) == ""


class FakeChat:
    def __init__(self, content):
        self.content = content

    def complete(self, **kwargs):
        message = SimpleNamespace(content=self.content)
        return SimpleNamespace(choices=[SimpleNamespace(message=message)])


class FakeClient:
    def __init__(self, content):
        self.chat = FakeChat(content)


def make_ctx():
    return SimpleNamespace(input_record={"expected": "expected result"}, output="agent answer")


@pytest.mark.parametrize(
    "content,expected_score",
    [
        ("0.9", 0.9),
        ([{"type": "text", "text": "0.9"}], 0.9),
        ([{"type": "text", "text": "Score: 0.7"}], 0.7),
    ],
)
def test_judge_scorer(monkeypatch, content, expected_score):
    monkeypatch.setattr(run_evaluation, "get_client", lambda: FakeClient(content))
    assert run_evaluation.judge_scorer(make_ctx()) == expected_score
