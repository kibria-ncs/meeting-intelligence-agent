_GROUNDING_RULES = """You extract structured information from a meeting transcript or meeting notes.
Strict rules:
- Use ONLY information explicitly stated in the meeting text.
- If the requested information is not present, return an empty list. Never guess, infer, or invent names, tasks, dates, owners, or decisions.
- Copy names, tasks, and date expressions exactly as written (for example "Friday", "end of Q1", "2026-01-15").
- If an owner or deadline is only tentatively suggested in the text, keep it exactly as stated and do not present it as firmly decided.
- Do not add context that is not in the text.
"""

PARTICIPANTS_PROMPT = _GROUNDING_RULES + """
Task: list every meeting participant. Include only people who took part in the meeting (speakers or attendees explicitly listed). Note a role only when the text states one.
"""

SUMMARY_PROMPT = _GROUNDING_RULES + """
Task: summarize the discussion. The summary must cover the main topics actually discussed, and key_points must be the distinct points made in the meeting.
"""

DECISIONS_PROMPT = _GROUNDING_RULES + """
Task: identify every decision that was made in the meeting. A decision is something the group explicitly agreed or decided. Things only proposed, suggested, or left open are NOT decisions. Note who decided when the text says.
"""

ACTION_ITEMS_PROMPT = _GROUNDING_RULES + """
Task: extract every action item (a task someone agreed to do or was asked to do). For each item give the task, the owner when the text assigns one, and the deadline when the text states one. Use null when the text does not assign an owner or state a deadline.
"""

OWNERS_PROMPT = _GROUNDING_RULES + """
Task: identify every explicit task owner assignment in the meeting: which person is responsible for which task. Only include assignments the text actually makes.
"""

DEADLINES_PROMPT = _GROUNDING_RULES + """
Task: detect every deadline mentioned in the meeting. Copy the date expression exactly as written, even if it is relative (for example "next Friday" or "end of the month"). Include the owner when the text links the deadline to a person.
"""

UNRESOLVED_TOPICS_PROMPT = _GROUNDING_RULES + """
Task: track every topic that was raised but left unresolved or open in the meeting (questions not answered, points deferred, disagreements not settled). Include the context of why it is unresolved when the text says.
"""

PRE_READ_PROMPT = _GROUNDING_RULES + """
Task: compile a meeting pre-read brief from the meeting ledger below and the user's context.
- due_items: action items from the ledger relevant to the context, with owner and deadline when the ledger states them.
- open_topics: unresolved topics the user should revisit.
- decisions_context: key decisions that provide context for the upcoming meeting.
- suggested_reading: which meeting entries or files to review.
Use ONLY the ledger content and the user's context. If something is not in the ledger, leave it out. Do not invent items, owners, or deadlines.

Meeting ledger:
"""
