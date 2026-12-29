import main


def test_agent_definition():
    assert main.agent.name == "meeting-intelligence"
    tool_names = {tool.name for tool in main.TOOLS}
    assert tool_names == {
        "extract_participants",
        "summarize_discussion",
        "identify_decisions",
        "extract_action_items",
        "identify_task_owners",
        "detect_deadlines",
        "track_unresolved_topics",
        "compile_meeting_pre_read",
        "format_ledger_entry",
    }


def test_tools_are_read_only():
    for tool in main.TOOLS:
        assert tool.annotations.read_only_hint is True, tool.name
