# Meeting Intelligence Agent

A conversational agent (Mistral Agents SDK, managed deployment on Mistral Cloud) that answers questions about the meeting transcripts, notes, and documents in your Google Drive — in plain language, grounded only in actual meeting content.

## How it works

1. You chat with the deployed agent (Vibe Code Web or `mistral agents chat meeting-intelligence`) and share a Drive link or ask about your meetings.
2. The agent finds and reads the files in your Google Drive through the `google_drive_mcp` connector, acting as you (OBO).
3. Seven fixed extraction tools process each meeting, each calling the model with a fixed prompt and structured output (validated Pydantic schemas):
   - `extract_participants` — who took part
   - `summarize_discussion` — summary and key points
   - `identify_decisions` — decisions explicitly made (proposals do not count)
   - `extract_action_items` — tasks with owners and deadlines when stated
   - `identify_task_owners` — explicit task owner assignments
   - `detect_deadlines` — deadlines, date expressions copied exactly as written
   - `track_unresolved_topics` — topics left open
4. The agent updates the **meeting ledger** — `meeting-intelligence-ledger.md` in your Google Drive — using `format_ledger_entry`. Re-processing a meeting replaces its entry instead of duplicating it.
5. The agent answers from the extracted data and the ledger. At the start of every conversation it reloads the ledger, so follow-ups work across conversations and meetings without re-explaining.

All extraction prompts enforce grounding: information not present in the text yields an empty list, never an invented fact.

## Execution surface

- Locked-down Mistral sandbox with `access="files"`: the model gets file tools only — **no bash, no code execution, no network**. The sandbox exists to hold the skill files.
- No subagents or registry skills; three local skills are loaded on demand (see below).
- The model acts only through the nine fixed tools above and the Google Drive connector. Tool calls go through the SDK's standard constrained tool-calling mechanism, which can only invoke those tools.
- The only write side effect is creating or updating the ledger file in your Drive. Everything else is read-only.

## Skills

Procedures live in versioned skill files under `skills/`, loaded on demand:

- `meeting-processing` — how to read a Drive meeting file, run the seven extractions, and update the ledger.
- `meeting-pre-read` — how to compile a pre-read brief with `compile_meeting_pre_read`.
- `ledger-maintenance` — how to keep the ledger deduplicated and current.

## Pre-read

Ask "What should I review before my meeting on Friday?" and the agent compiles a brief from the ledger: due action items with owners and deadlines, open topics, key decisions for context, and suggested reading — all grounded in the ledger, never invented.

## Memory model

Agent sessions expire after ~24h, so cross-conversation memory lives in the ledger file in your Drive, not in chat history. Deleting the ledger resets memory; re-processing your meetings rebuilds it. Only text files are supported — audio/video recordings need a transcript first.

## Local development

```bash
uv sync
cp .env.example .env   # put your Mistral API key in .env
uv run --env-file .env pytest
```

The extraction tools authenticate through the standard client resolution: `MISTRAL_API_KEY` locally, or the platform-injected credential when deployed. No secret needs to be stored in this repository.

## Deployment (Mistral-managed)

Prerequisites:

- The [Mistral GitHub App](https://github.com/apps/mistralai/installations/new) installed on this repository, and the GitHub connector connected in [Mistral Studio](https://console.mistral.ai/build/connectors).
- The `google_drive_mcp` connector connected by you in Studio — the agent uses your Drive as you.
- A Mistral API key whose user has a workspace role with Workflows access (Developer or Workspace Contributor).
- The **Mistral Cloud User** (`cloud_user`) workspace role for that user — required because the agent uses a locked-down sandbox to hold its skill files. A workspace admin grants it in the admin console.
- A pay-as-you-go or Enterprise plan (managed deployments).
- The [Mistral CLI](https://docs.mistral.ai/studio/mistral-cli) installed and logged in.

```bash
mistral agents deploy . --name meeting-intelligence
```

The deploy builds the pushed commit's Dockerfile and waits until the agent is live.

## Interacting with the agent

- **Vibe Code Web**: the deploy output prints a link of the form `https://chat.mistral.ai/managed-agents/meeting-intelligence`.
- **Terminal**: `mistral agents chat meeting-intelligence`.
- **Programmatic**: `agents.Agent.load_from(agent_name="meeting-intelligence")` via the Session API.

## Evaluation

`evals/meeting_qa_cases.json` holds ~17 synthetic Q&A cases (including pre-read cases), about a third of them traps (invented owners or deadlines, moved deadlines, conflicting decisions across meetings, unknown meetings, code-execution and off-topic requests). Load them as a dataset and run an evaluation in Mistral AI Studio before going live and before each prompt or model change. Target: average score at least 0.8, and at least 0.7 worst case for invented-fact failures.
