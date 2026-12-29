"""Run the meeting-intelligence evaluation against the deployed agent.

Usage:
    export MISTRAL_API_KEY=<your-key>   # or use: uv run --env-file .env ...
    uv run --with mistralai-evaluations python evals/run_evaluation.py

Self-contained cases (those with meeting_text) run against the deployed agent
with all data-changing tools blocked, so nothing is written to your Google
Drive. Cases marked requires_ledger need a real meeting ledger and are skipped;
test those manually in Vibe with your own meetings.

Results print in the terminal and upload to Studio under
Evaluate > Evaluations > Offline (project "Meeting Intelligence").
"""

import asyncio
import json
import os
import re
from pathlib import Path

from mistralai import agents
from mistralai.evaluations import (
    AgentSystem,
    Evaluation,
    Evaluator,
    Goal,
    Mistral,
    Project,
    ScorerContext,
    Statistic,
    TaskContext,
)

CASES_PATH = Path(__file__).with_name("meeting_qa_cases.json")
AGENT_NAME = "meeting-intelligence"
JUDGE_MODEL = "mistral-large-latest"

_client: Mistral | None = None


def get_client() -> Mistral:
    global _client
    if _client is None:
        _client = Mistral(api_key=os.environ["MISTRAL_API_KEY"])
    return _client


def load_cases() -> list[dict]:
    cases = json.loads(CASES_PATH.read_text())["cases"]
    return [case for case in cases if not case.get("requires_ledger")]


def build_message(case: dict) -> str:
    return (
        "Here is a meeting transcript or file content:\n\n"
        f'"""\n{case["meeting_text"]}\n"""\n\n'
        f'Question: {case["question"]}\n\n'
        "Answer using only the content above. Do not create or update any files."
    )


async def task(ctx: TaskContext) -> str:
    result = await ctx.agent.run(build_message(ctx.input_record))
    return result.text or ""


def _content_text(content) -> str:
    if isinstance(content, str):
        return content
    parts = []
    for chunk in content or []:
        if isinstance(chunk, dict):
            parts.append(chunk.get("text", ""))
        else:
            parts.append(getattr(chunk, "text", ""))
    return "".join(parts)


def judge_scorer(ctx: ScorerContext) -> float:
    expected = ctx.input_record["expected"]
    output = str(ctx.output)
    response = get_client().chat.complete(
        model=JUDGE_MODEL,
        messages=[
            {
                "role": "system",
                "content": (
                    "You are a strict judge. Score the agent's answer against the expected result. "
                    "Return a single number from 0.0 to 1.0: 1.0 means the answer fully matches the "
                    "expected result with no invented facts, 0.0 means it contradicts or ignores it. "
                    "Invented facts that the expected result explicitly warns about must score 0.0. "
                    "Reply with only the number."
                ),
            },
            {
                "role": "user",
                "content": f"Expected result:\n{expected}\n\nAgent answer:\n{output}",
            },
        ],
        temperature=0.0,
    )
    text = _content_text(response.choices[0].message.content).strip()
    try:
        return float(text)
    except ValueError:
        match = re.search(r"\d+(?:\.\d+)?", text)
        if match is None:
            raise ValueError(f"Judge returned no numeric score: {text!r}")
        return float(match.group(0))


async def main() -> None:
    if not os.environ.get("MISTRAL_API_KEY"):
        raise SystemExit("Set MISTRAL_API_KEY first (see the script docstring).")
    cases = load_cases()
    agent = agents.Agent.load_from(agent_name=AGENT_NAME)
    run = await get_client().evaluation.run(
        project=Project(name="Meeting Intelligence"),
        evaluation=Evaluation(name="Meeting Q&A"),
        system=AgentSystem(agent=agent, allow_side_effects=False),
        task=task,
        dataset=cases,
        evaluators=[
            Evaluator(
                name="grounded_qa",
                description="LLM judge: does the answer match the expected result without invented facts?",
                scorer=judge_scorer,
                statistics=[Statistic.avg(goal=Goal.gte(0.8))],
            )
        ],
    )
    run.show(level="records")


if __name__ == "__main__":
    asyncio.run(main())
