# Billing voice demo agent

Consumer repo on `saleslumen[cx]` (PyPI) plus `pipecat-ai[deepgram,openrouter]`. Owns billing domain code and vendor modules: `config.py`, `providers.py`, `think.py`, `flow.py`, `tools.py`, `account.py`, `passcode.py`, `workflows/refund/`, `evals/`, and `bot.py`.

## Contract

- Author flows with `saleslumen.cx` types; validate with `uv run saleslumen cx validate flow:flow`; run with `uv run saleslumen cx run flow:flow --providers providers:build_services`.
- `bot.py` imports `flow` locally, lazy-loads consumer `config.load()`, builds STT/TTS/LLM, and calls `serve_flow` from `saleslumen.cx.voice.runner` with `stt`, `tts`, and `llm`.
- Do not duplicate SDK packages under this tree.

## Tests

```bash
uv run python -m unittest discover -s tests -t .
```