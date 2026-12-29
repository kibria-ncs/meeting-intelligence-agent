---
name: meeting-processing
description: Process a meeting file from Google Drive. Use when the user shares a meeting link or file name, or asks about a specific meeting.
---

## Processing a meeting file

1. Find the file in Google Drive with the connector tools and read its text. Only text files (transcripts, notes, documents) are supported; if the file is a recording (audio or video), tell the user you need a transcript first.
2. Call all seven extraction tools with the file's text: extract_participants, summarize_discussion, identify_decisions, extract_action_items, identify_task_owners, detect_deadlines, track_unresolved_topics.
3. Update the ledger following the ledger-maintenance skill: read the current ledger, then create or update the ledger file in Drive so it contains the meeting's entry formatted by format_ledger_entry. Create the ledger file if it does not exist.
