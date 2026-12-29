from typing import Annotated

from mistralai import agents
from pydantic import Field

from . import prompts
from .extractors import run_extraction
from .schemas import PreReadResult


@agents.tool(model_access="direct", annotations=agents.ToolAnnotations(read_only_hint=True))
async def compile_meeting_pre_read(
    ledger_text: Annotated[str, Field(description="Full content of the meeting ledger")],
    context: Annotated[str, Field(description="The user's context: the upcoming meeting, date, or question that frames the pre-read")],
) -> PreReadResult:
    """Compile a meeting pre-read brief from the ledger: due action items, open topics, key decisions, and suggested reading."""
    if not ledger_text or not ledger_text.strip():
        raise agents.ToolError("The meeting ledger is empty. Process a meeting first, or tell the user there is nothing to read.")
    return await run_extraction(
        prompts.PRE_READ_PROMPT,
        f"{ledger_text}\n\nUser context: {context}",
        PreReadResult,
    )
