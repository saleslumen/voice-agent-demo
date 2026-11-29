# Billing support voice (consumer)

Small Saleslumen voice app on [`saleslumen[cx]`](https://pypi.org/project/saleslumen/). This repo owns Deepgram Flux STT/TTS, Deepgram Think, and optional OpenRouter (`pipecat-ai[deepgram,openrouter]`).

## Layout

- `flow.py` — billing `Flow` graph (`system_prompt`, verify → refund workflow → help)
- `tools.py`, `account.py`, `passcode.py` — domain tools and lookups
- `config.py`, `providers.py`, `think.py` — vendor configuration and service builders
- `workflows/refund/` — granted workflow revision and Apps Script placeholder
- `bot.py` — Pipecat entry; registers live routes and calls `serve_flow` with injected services

## Validate and run

```bash
uv sync
uv run saleslumen cx validate flow:flow
uv run saleslumen cx run flow:flow --providers providers:build_services -t webrtc
```

`providers:build_services` loads consumer `config.load()` and returns `(stt, tts, llm)`.

## Test

```bash
uv run python -m unittest discover -s tests -t .
```