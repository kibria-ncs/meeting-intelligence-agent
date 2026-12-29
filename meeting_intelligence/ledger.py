from mistralai import agents

from .schemas import (
    ActionItemsResult,
    DeadlinesResult,
    DecisionsResult,
    OwnersResult,
    ParticipantsResult,
    SummaryResult,
    UnresolvedTopicsResult,
)

LEDGER_FILE_NAME = "meeting-intelligence-ledger.md"

_NONE = "_None recorded._"


def _list(items: list[str]) -> list[str]:
    return items if items else [_NONE]


@agents.tool(model_access="direct", annotations=agents.ToolAnnotations(read_only_hint=True))
def format_ledger_entry(
    meeting_ref: str,
    participants: ParticipantsResult,
    summary: SummaryResult,
    decisions: DecisionsResult,
    action_items: ActionItemsResult,
    owners: OwnersResult,
    deadlines: DeadlinesResult,
    unresolved_topics: UnresolvedTopicsResult,
) -> str:
    """Format one meeting's extracted data as a markdown entry for the meeting ledger.

    meeting_ref identifies the meeting (Drive file name or link). The returned markdown
    is what gets written to the ledger file meeting-intelligence-ledger.md in Google Drive.
    """
    lines = [f"## Meeting: {meeting_ref}", "", "### Participants", ""]
    lines += _list([
        f"- {p.name} ({p.role})" if p.role else f"- {p.name}"
        for p in participants.participants
    ])
    lines += ["", "### Summary", "", summary.summary or _NONE, ""]
    lines += _list([f"- {point}" for point in summary.key_points])
    lines += ["", "### Decisions", ""]
    lines += _list([
        f"- **{d.title}**" + (f" — {d.detail}" if d.detail else "")
        + (f" (decided by: {', '.join(d.decided_by)})" if d.decided_by else "")
        for d in decisions.decisions
    ])
    lines += ["", "### Action items", ""]
    lines += _list([
        f"- {item.task}"
        + (f" — owner: {item.owner}" if item.owner else " — owner: unassigned")
        + (f" — deadline: {item.deadline}" if item.deadline else "")
        for item in action_items.action_items
    ])
    lines += ["", "### Task owners", ""]
    lines += _list([f"- {o.task} → {o.owner}" for o in owners.owners])
    lines += ["", "### Deadlines", ""]
    lines += _list([
        f"- {d.item} — {d.date}" + (f" (owner: {d.owner})" if d.owner else "")
        for d in deadlines.deadlines
    ])
    lines += ["", "### Unresolved topics", ""]
    lines += _list([
        f"- {t.topic}" + (f" — {t.context}" if t.context else "")
        for t in unresolved_topics.topics
    ])
    return "\n".join(lines)
