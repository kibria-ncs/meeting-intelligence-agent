from meeting_intelligence.schemas import ActionItem, DecisionsResult


def test_action_item_owner_and_deadline_optional():
    item = ActionItem(task="Write docs")
    assert item.owner is None
    assert item.deadline is None


def test_decisions_result_default_empty():
    result = DecisionsResult()
    assert result.decisions == []
