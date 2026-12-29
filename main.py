from mistralai import agents

from meeting_intelligence.extractors import (
    detect_deadlines,
    extract_action_items,
    extract_participants,
    identify_decisions,
    identify_task_owners,
    summarize_discussion,
    track_unresolved_topics,
)
from meeting_intelligence.instructions import INSTRUCTIONS
from meeting_intelligence.ledger import format_ledger_entry
from meeting_intelligence.pre_read import compile_meeting_pre_read

TOOLS = [
    extract_participants,
    summarize_discussion,
    identify_decisions,
    extract_action_items,
    identify_task_owners,
    detect_deadlines,
    track_unresolved_topics,
    compile_meeting_pre_read,
    format_ledger_entry,
]

agent = agents.Agent(
    model="mistral-large-latest",
    name="meeting-intelligence",
    description="Conversational meeting intelligence over the meeting files in your Google Drive",
    instructions=INSTRUCTIONS,
    tools=TOOLS,
    connectors=[agents.connector("google_drive_mcp")],
    environment=agents.NoSandbox(),
    builtins=agents.Builtins(skills=False, subagents=False),
)
