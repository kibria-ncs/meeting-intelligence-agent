from pathlib import Path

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

SKILLS = Path(__file__).with_name("skills")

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
    # Locked-down sandbox: file tools only, no bash and no network. It holds the
    # skill files; the model has no code execution.
    environment=agents.MistralSandbox(access="files"),
    builtins=agents.Builtins(subagents=False),
    skills=[
        agents.LocalSkillBundle.from_directory(SKILLS / "meeting-processing"),
        agents.LocalSkillBundle.from_directory(SKILLS / "meeting-pre-read"),
        agents.LocalSkillBundle.from_directory(SKILLS / "ledger-maintenance"),
    ],
)
