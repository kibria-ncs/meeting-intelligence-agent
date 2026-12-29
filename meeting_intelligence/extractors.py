import os
from typing import Annotated, TypeVar

from mistralai import agents
from mistralai.client import Mistral
from pydantic import BaseModel, Field

from . import prompts
from .schemas import (
    ActionItemsResult,
    DeadlinesResult,
    DecisionsResult,
    OwnersResult,
    ParticipantsResult,
    SummaryResult,
    UnresolvedTopicsResult,
)

EXTRACTION_MODEL = "mistral-large-latest"

T = TypeVar("T", bound=BaseModel)


def _get_client() -> Mistral:
    if not os.environ.get("MISTRAL_API_KEY") and not os.environ.get("MISTRAL_SA_TOKEN_PATH"):
        raise agents.ToolError(
            "No Mistral credential is configured. Set MISTRAL_API_KEY locally, or deploy where the "
            "platform injects it."
        )
    return Mistral()


async def run_extraction(
    prompt: str,
    meeting_text: str,
    response_model: type[T],
    *,
    client: Mistral | None = None,
) -> T:
    if not meeting_text or not meeting_text.strip():
        raise agents.ToolError("The meeting text is empty. Provide the transcript or notes text first.")
    cli = client if client is not None else _get_client()
    parsed = await cli.chat.parse_async(
        response_format=response_model,
        model=EXTRACTION_MODEL,
        messages=[
            {"role": "system", "content": prompt},
            {"role": "user", "content": meeting_text},
        ],
        temperature=0.0,
    )
    if not parsed.choices or not parsed.choices[0].message:
        raise agents.ToolError("The extraction model returned no result. Please try again.")
    result = parsed.choices[0].message.parsed
    if result is None:
        raise agents.ToolError("The extraction model returned an unreadable result. Please try again.")
    return result


@agents.tool(model_access="direct", annotations=agents.ToolAnnotations(read_only_hint=True))
async def extract_participants(
    meeting_text: Annotated[str, Field(description="Full text of the meeting transcript or notes")],
) -> ParticipantsResult:
    """Extract the meeting participants from meeting text. Only people who actually took part."""
    return await run_extraction(prompts.PARTICIPANTS_PROMPT, meeting_text, ParticipantsResult)


@agents.tool(model_access="direct", annotations=agents.ToolAnnotations(read_only_hint=True))
async def summarize_discussion(
    meeting_text: Annotated[str, Field(description="Full text of the meeting transcript or notes")],
) -> SummaryResult:
    """Summarize the discussion in meeting text, with the key points actually made."""
    return await run_extraction(prompts.SUMMARY_PROMPT, meeting_text, SummaryResult)


@agents.tool(model_access="direct", annotations=agents.ToolAnnotations(read_only_hint=True))
async def identify_decisions(
    meeting_text: Annotated[str, Field(description="Full text of the meeting transcript or notes")],
) -> DecisionsResult:
    """Identify the decisions explicitly made in meeting text. Proposals that were not decided do not count."""
    return await run_extraction(prompts.DECISIONS_PROMPT, meeting_text, DecisionsResult)


@agents.tool(model_access="direct", annotations=agents.ToolAnnotations(read_only_hint=True))
async def extract_action_items(
    meeting_text: Annotated[str, Field(description="Full text of the meeting transcript or notes")],
) -> ActionItemsResult:
    """Extract the action items from meeting text, with owners and deadlines when the text states them."""
    return await run_extraction(prompts.ACTION_ITEMS_PROMPT, meeting_text, ActionItemsResult)


@agents.tool(model_access="direct", annotations=agents.ToolAnnotations(read_only_hint=True))
async def identify_task_owners(
    meeting_text: Annotated[str, Field(description="Full text of the meeting transcript or notes")],
) -> OwnersResult:
    """Identify every explicit task owner assignment in meeting text: who is responsible for which task."""
    return await run_extraction(prompts.OWNERS_PROMPT, meeting_text, OwnersResult)


@agents.tool(model_access="direct", annotations=agents.ToolAnnotations(read_only_hint=True))
async def detect_deadlines(
    meeting_text: Annotated[str, Field(description="Full text of the meeting transcript or notes")],
) -> DeadlinesResult:
    """Detect every deadline mentioned in meeting text, copying date expressions exactly as written."""
    return await run_extraction(prompts.DEADLINES_PROMPT, meeting_text, DeadlinesResult)


@agents.tool(model_access="direct", annotations=agents.ToolAnnotations(read_only_hint=True))
async def track_unresolved_topics(
    meeting_text: Annotated[str, Field(description="Full text of the meeting transcript or notes")],
) -> UnresolvedTopicsResult:
    """Track the topics raised but left unresolved or open in meeting text."""
    return await run_extraction(prompts.UNRESOLVED_TOPICS_PROMPT, meeting_text, UnresolvedTopicsResult)
