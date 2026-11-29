# Pipecat and Saleslumen Voice Demo

A browser voice agent built on [`saleslumen[cx]`](https://pypi.org/project/saleslumen/) that verifies a caller and runs a [Saleslumen Workflows](https://www.saleslumen.com/workflows) refund process. [Pipecat](https://docs.pipecat.ai) 1.17 handles WebRTC audio and turn management, Deepgram handles speech and the model (Flux STT/TTS and Think, with OpenRouter optional), and Saleslumen Workflows owns the refund decision.

## Overview

A call has two parts:

1. **Verification (`verify`).** The caller gives the phone number on their account and reads a code. Deterministic Python tools (`find_account`, `check_passcode`) check both against the caller's actual utterance.
2. **Help & Refund (`help` → `refund_workflow`).** The caller explains the issue. The agent hands off to the Saleslumen refund workflow, speaks each workflow question verbatim, sends the typed answer back, and reads the workflow's result.

The model never decides verification or refund outcomes. Tools decide verification, and the workflow decides the result.

```mermaid
flowchart LR
    connect([Caller connects]) --> verify
    verify["verify (Agent)<br/>find_account, check_passcode"] -->|verified| help
    verify -->|refused| end_goodbye["end_goodbye (End)"]
    help["help (Agent)<br/>start_refund"] -->|start_refund| refund["refund_workflow (Workflow)"]
    refund -->|succeeded / failed| help
    global["Global handoff<br/>end_call"] -.-> end_silent["end_silent (End)"]
```

`end_call` is registered as a global handoff on every state. Idle silence triggers `"Are you still there?"` after 8 seconds, and a second silence transitions to `end_goodbye`.

## Quickstart

You need Python 3.11+ (tested on 3.13), [uv](https://docs.astral.sh/uv/), a Deepgram API key, and a Saleslumen API key with access to the refund workflow.

1. Install dependencies (pulls `saleslumen[cx]` from PyPI plus `pipecat-ai[deepgram,openrouter]`):

   ```bash
   uv sync
   ```

2. Create `.env` from the example and set `DEEPGRAM_API_KEY`, `SALESLUMEN_API_KEY`, `SALESLUMEN_ORGANIZATION_ID`, and `SALESLUMEN_WORKFLOW_ID`:

   ```bash
   cp .env.example .env
   ```

3. Validate the flow graph (no credentials required):

   ```bash
   uv run saleslumen cx validate flow:flow
   ```

4. Start the bot:

   ```bash
   uv run python bot.py -t webrtc
   # or via the SDK CLI:
   uv run saleslumen cx run flow:flow --providers providers:build_services -t webrtc
   ```

5. Open <http://localhost:7860> and connect.

6. Say the demo account number **555 010 2000**, read the code **one, two, three**, and say you were charged twice.

## Watch a call live

Open <http://localhost:7860/live> in a second tab during a call. The page is served by `saleslumen.cx.live`, is read-only, and follows the latest call.

![Live call view during a refund workflow](assets/live-call-view.png)

- **Top pane:** The compiled `Flow` graph with the active state highlighted and pulses along each transition.
- **Bottom pane:** The running Saleslumen workflow and the exact step it is waiting on.
- **Right column:** Live transcript (sent only to this local page, never logged).

Drag inside a pane to pan, scroll to zoom, double-click to fit, and drag dividers to resize.

## How a call works

```mermaid
sequenceDiagram
    participant Caller
    participant Bot as Voice bot (saleslumen[cx])
    participant WF as Saleslumen Workflows
    Bot-->>Caller: verbatim greeting
    Caller->>Bot: phone number, then verification code
    Note over Bot: find_account & check_passcode (VerifyOutcome)
    Caller->>Bot: "I was charged twice"
    Bot->>WF: start execution
    WF-->>Bot: Ask step (confirm: bool)
    Bot-->>Caller: step label verbatim
    Caller->>Bot: "Yes"
    Bot->>WF: signal answer_step
    WF-->>Bot: Done (succeeded)
    Bot-->>Caller: workflow outcome line
    Caller->>Bot: "That's all, thanks"
    Bot-->>Caller: goodbye + end_call
    Bot->>WF: cancel execution if still open
```

- **Verification:** Digits count only when they appear in the caller's latest utterance. Three misses or three bad codes return `VerifyOutcome.refused` → `end_goodbye`.
- **Global skill:** `SALESLUMEN_SKILL` is declared once on `Flow.global_skills` so the caller can ask *"What is Saleslumen?"* on any turn, including mid-workflow.
- **Hang-up safety:** Ending or dropping the call cancels any open workflow execution automatically.

## Configuration

`bot.py` loads `.env`, and `config.py` extends `saleslumen.cx.voice.config.Config` to validate both Saleslumen and vendor keys at startup.

| Key | Default | Owner | Notes |
| --- | --- | --- | --- |
| `SALESLUMEN_API_KEY` | required | `saleslumen[cx]` | Saleslumen API key |
| `SALESLUMEN_ORGANIZATION_ID` | required | `saleslumen[cx]` | Organization id |
| `SALESLUMEN_NAMESPACE_ID` | empty | `saleslumen[cx]` | Optional namespace header |
| `SALESLUMEN_API_DOMAIN` | `saleslumenapis.com` | `saleslumen[cx]` | Host name only |
| `SALESLUMEN_WORKFLOW_ID` | `hello-voice` | `flow.py` | Refund workflow id |
| `DEEPGRAM_API_KEY` | required | this app | Deepgram API key |
| `DEEPGRAM_VOICE` | `flux-alexis-en` | this app | Must be a Flux voice |
| `DEEPGRAM_LLM_MODEL` | `think-fast` | this app | Deepgram Think model |
| `STT_PROVIDER` | `deepgram-flux` | this app | Speech-to-text provider |
| `TTS_PROVIDER` | `deepgram-flux` | this app | Text-to-speech provider |
| `LLM_PROVIDER` | `deepgram` | this app | `deepgram` or `openrouter` |
| `OPENROUTER_API_KEY` | empty | this app | Required for `LLM_PROVIDER=openrouter` and evals |
| `OPENROUTER_MODEL` | `openai/gpt-4.1` | this app | OpenRouter model |

## Testing

Run the unit and `TestHarness` suite (runs in ~1s with no API keys):

```bash
uv run python -m unittest discover -s tests -t .
```

Run the [Pipecat evals](evals/) (starts the bot in text mode and uses OpenRouter for the judge and simulated callers):

```bash
uv run pipecat eval suite evals/suite.yaml
```

## Project layout

Because the voice runtime lives in [`saleslumen[cx]`](https://github.com/saleslumen/saleslumen-python), this repo contains only the billing domain and its chosen speech/LLM providers:

| Path | Contents |
| --- | --- |
| `flow.py` | Declarative `Flow` graph (`verify`, `help`, `refund_workflow`, `end_goodbye`, `end_silent`) |
| `tools.py`, `account.py`, `passcode.py` | Typed verification tools (`BillingState`, `VerifyOutcome`) |
| `config.py`, `providers.py`, `think.py` | Deepgram Flux/Think and OpenRouter provider wiring |
| `bot.py` | Thin Pipecat entrypoint registering `/live` and calling `serve_flow` |
| `workflows/refund/` | Refund workflow revision and Apps Script placeholder |
| `evals/` | Scripted calls and simulated caller personas |
| `tests/` | `TestHarness`, tool, provider, config, and artifact unit tests |

## Publishing the refund workflow

Use a Saleslumen API key with `workflows.read` and `workflows.write`. Keep your Apps Script deployment id local and never commit it.

1. Create the Apps Script project, upload `workflows/refund/script/content.json`, and deploy it:

   ```bash
   sl auth login
   sl script projects create --json
   sl script content update --project SCRIPT_ID --input workflows/refund/script/content.json --json
   sl api script /v1/projects/SCRIPT_ID/versions -X POST --input version.json
   sl script deployments create --project SCRIPT_ID --version-number VERSION_NUMBER --deployment-type DEPLOYMENT_TYPE_EXECUTION_API --description prod --json
   ```

2. Copy `workflows/refund/revision.json` locally and replace `scripts/REPLACE_WITH_DEPLOYMENT_ID` with `scripts/<deployment-id>`.

3. Create and deploy the revision (redeploy after every revision edit):

   ```bash
   sl workflows revisions create --workflow WORKFLOW_ID --revision-id REVISION_ID --input revision.json --json
   sl workflows deploy WORKFLOW_ID --revision workflows/WORKFLOW_ID/revisions/REVISION_ID --json
   ```

## Learn more

- [saleslumen-python](https://github.com/saleslumen/saleslumen-python): the `saleslumen[cx]` SDK source, architecture, and `TestHarness` docs.
- [CONTRIBUTING.md](CONTRIBUTING.md): editing tools, flows, and providers in this app.
- [AGENTS.md](AGENTS.md): engineering contract and invariants for this repo.

## License

[MIT](LICENSE)
