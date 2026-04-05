---
title: OpenEnv Email Triage
emoji: 📧
colorFrom: blue
colorTo: indigo
sdk: docker
pinned: false
app_port: 7860
---
# OpenEnv Email Triage Environment

## Environment Description & Motivation
This repository provides a rigorously typed **OpenEnv** compliant real-world task simulation: **Email Triage**. Managing an inbox is a concrete task humans perform daily. Unlike toy games, email triage requires natural language understanding, context retention, structured tool execution, and multi-step reasoning. This environment allows AI agents to read, classify, reply, and delete emails systematically. Building this to OpenEnv specs standardizes the data structures (using Pydantic) and exposes a predictable lifecycle: `reset()`, `step()`, and `state()`.

## Observations & Action Spaces

### Observation Space
The agent receives a heavily typed Pydantic `Observation` containing:
- `emails`: A list of visible email objects in the current folder.
- `current_folder`: A string representing the active folder (`INBOX`, `SPAM`, `WORK`, `PERSONAL`, `TRASH`).
- `last_action_status`: A human-readable string offering feedback on the prior action state, aiding the RL loop or LLM reasoning.

### Action Space
The agent interacts using a Pydantic `Action` model featuring:
- `action_type`: Literal string matching `READ`, `MOVE`, `REPLY`, `DELETE`, `SWITCH_FOLDER`, or `DONE`.
- `email_id`: The target email ID for specific interactions.
- `folder_name`: Target directory for movement.
- `reply_body`: Text data used when `action_type = REPLY`.

### Reward Structure
The environment emits scaled float `Reward`s for partial trajectory progress to mitigate sparse reward hurdles:
- +0.05 for reading an unread email (exploratory reward).
- +0.10 for valid structural actions.
- -0.10 penalty for invalid parameters, infinite loops, or hallucinations targeting missing emails.
- +[0.0 - 10.0] dense final score scaled at termination based on programmatic Graders.

## Task Descriptions

The environment contains 3 configurable Task objectives driven by programmatic graders spanning difficulties:

1. **Easy:** `Delete Spam`. The agent starts in an inbox containing a standard work message and a blatant phishing attempt. *Objective:* Identify the spam and successfully MOVE or DELETE it to the TRASH folder without harming the real email.
2. **Medium:** `Reply Check`. The agent finds a system security request in the inbox demanding a daily validation code. *Objective:* Read the prompt and successfully REPLY with the requested code.
3. **Hard:** `Full Triage`. A cluttered inbox with 5+ diverse emails. *Objective:* The agent must correctly categorize an invoice into `WORK`, promotional material into `TRASH/SPAM`, family updates into `PERSONAL`, and reply "Approved" to an urgent executive request.

## Setup and Usage Instructions

### Docker (Hugging Face Spaces Ready)
This repository contains a pre-configured `Dockerfile` for remote execution and HF integration.

```bash
docker build -t openenv-triage .
docker run -p 7860:7860 openenv-triage
```
The container exposes a standard HTTP API using FastAPI on `0.0.0.0:7860`, allowing Hugging Face to detect it as live and enabling remote RL execution. You can `POST` to `/reset/{task_name}` or `/step/{session_id}`.

### Local Development
1. Install requirements:
```bash
pip install -r requirements.txt
```
2. Run standard validations (if the `openenv` CLI is installed):
```bash
openenv validate
```
3. Execute the baseline:
```bash
export OPENAI_API_KEY="your-api-key"
python baseline.py
```

## Baseline Scores

Baseline tests were conducted using the script `baseline.py` powered by the `gpt-4o` OpenAI API model utilizing native function calling for action mapping:

- **Easy (Delete Spam):** 1.0 / 1.0
- **Medium (Reply to Security Request):** 1.0 / 1.0
- **Hard (Full Triage):** 1.0 / 1.0

The baseline accurately demonstrates complete capability to interpret the Pydantic structured output expectations and resolve all simulated textual logic puzzles perfectly over the state boundary trajectories.
