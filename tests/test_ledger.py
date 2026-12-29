from meeting_intelligence.ledger import LEDGER_FILE_NAME, format_ledger_entry
from meeting_intelligence.schemas import (
    ActionItem,
    ActionItemsResult,
    Deadline,
    DeadlinesResult,
    Decision,
    DecisionsResult,
    OwnerAssignment,
    OwnersResult,
    Participant,
    ParticipantsResult,
    SummaryResult,
    UnresolvedTopic,
    UnresolvedTopicsResult,
)


def full_results():
    return dict(
        participants=ParticipantsResult(participants=[Participant(name="Alice", role="PM"), Participant(name="Bob")]),
        summary=SummaryResult(summary="Discussed the Q3 plan.", key_points=["Budget approved", "Report due"]),
        decisions=DecisionsResult(decisions=[Decision(title="Ship on Monday", detail="Full scope", decided_by=["Alice", "Bob"])]),
        action_items=ActionItemsResult(action_items=[
            ActionItem(task="Send report", owner="Alice", deadline="Friday"),
            ActionItem(task="Review budget"),
        ]),
        owners=OwnersResult(owners=[OwnerAssignment(task="Send report", owner="Alice")]),
        deadlines=DeadlinesResult(deadlines=[Deadline(item="Send report", date="Friday", owner="Alice")]),
        unresolved_topics=UnresolvedTopicsResult(topics=[UnresolvedTopic(topic="Hiring plan", context="deferred to next meeting")]),
    )


def test_ledger_file_name():
    assert LEDGER_FILE_NAME == "meeting-intelligence-ledger.md"


def test_format_ledger_entry_full():
    entry = format_ledger_entry("Q3 planning notes", **full_results())
    assert entry.startswith("## Meeting: Q3 planning notes")
    assert "- Alice (PM)" in entry
    assert "- Bob" in entry
    assert "Discussed the Q3 plan." in entry
    assert "- **Ship on Monday** — Full scope (decided by: Alice, Bob)" in entry
    assert "- Send report — owner: Alice — deadline: Friday" in entry
    assert "- Review budget — owner: unassigned" in entry
    assert "- Send report → Alice" in entry
    assert "- Send report — Friday (owner: Alice)" in entry
    assert "- Hiring plan — deferred to next meeting" in entry


def test_format_ledger_entry_empty_sections():
    entry = format_ledger_entry(
        "empty meeting",
        participants=ParticipantsResult(),
        summary=SummaryResult(),
        decisions=DecisionsResult(),
        action_items=ActionItemsResult(),
        owners=OwnersResult(),
        deadlines=DeadlinesResult(),
        unresolved_topics=UnresolvedTopicsResult(),
    )
    assert entry.count("_None recorded._") == 8
