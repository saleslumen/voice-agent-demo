# Billing Support Voice App Agent

## Scope and Non-Ownership

Consumer voice application built on [`saleslumen[cx]`](https://pypi.org/project/saleslumen/) and `pipecat-ai[deepgram,openrouter]==1.17.0`.

**Owns:** Billing domain flow (`flow.py`), verification tools (`tools.py`, `account.py`, `passcode.py`), Deepgram Flux/Think and OpenRouter vendor wiring (`config.py`, `providers.py`, `think.py`), thin runner entrypoint (`bot.py`), refund workflow artifacts (`workflows/refund/`), scripted/simulated evals (`evals/`), and consumer tests (`tests/`).

**Does not own:** The `saleslumen.cx` runtime, Flow compiler, Workflows HTTP/SSE client, `/live` UI, or `TestHarness` (all owned by `saleslumen-python`). Never duplicate SDK code in this repository.

## Contract and Invariants

- **Flow definition (`flow.py`):** Uses `saleslumen.cx` primitives only (`Agent`, `Workflow`, `End`, `Flow`, `Handoff`, `HandoffArg`, `Idle`, `Skill`). `SALESLUMEN_SKILL` is declared once on `Flow.global_skills`.
- **Typed tools (`tools.py`):** `find_account` and `check_passcode` take `CallContext[BillingState]` and return `ToolOutput[VerifyOutcome]`. Digits count only when present in `ctx.last_user_utterance`. Three account misses or three bad passcodes emit `VerifyOutcome.refused` → `end_goodbye`.
- **Import-safe entrypoint (`bot.py`):** Registers `/live` routes at import without calling `config.load()`, so importing `bot` never requires API keys. Inside `bot(runner_args)`, loads `config.load()`, constructs `stt`/`tts`/`llm`, and awaits `serve_flow(...)`.
- **Provider factory (`providers.py`):** Exposes `build_services()` returning `(stt, tts, llm)` for `saleslumen cx run flow:flow --providers providers:build_services`.
- **Deepgram Think constraint (`think.py`):** Think rejects requests with no user message (HTTP 400). Entry greeting (`verify.say`) and idle prompts bypass the LLM so the first Think request always includes a caller utterance.
- **Deployment id safety:** Keep `scripts/REPLACE_WITH_DEPLOYMENT_ID` in committed `workflows/refund/revision.json`. Never commit `.env` or real deployment ids.

## Commands

```bash
uv sync
uv run saleslumen cx validate flow:flow
uv run python -m unittest discover -s tests -t .
uv run python bot.py -t webrtc
uv run saleslumen cx run flow:flow --providers providers:build_services -t webrtc
uv run pipecat eval suite evals/suite.yaml
```

## Done Definition

- `uv run saleslumen cx validate flow:flow` exits 0.
- `uv run python -m unittest discover -s tests -t .` passes (including `tests/test_bot_import.py`).
- Zero blank lines inside function/method bodies in `bot.py`, `flow.py`, `tools.py`, `account.py`, `passcode.py`, `config.py`, `providers.py`, and `think.py`.
- `.env` and `.env.example` stay aligned and uncommitted.
