# Contributing to the Billing Voice Demo

This repository is a consumer application built on [`saleslumen[cx]`](https://pypi.org/project/saleslumen/). SDK runtime changes belong in [saleslumen/saleslumen-python](https://github.com/saleslumen/saleslumen-python); billing domain and Deepgram/OpenRouter provider changes belong here.

## Editing the Flow or Tools

- **`flow.py`:** Add states, `Handoff`s, `Skill`s, or `Idle` rules using `saleslumen.cx` types.
- **`tools.py`:** Implement async tools taking `ctx: CallContext[BillingState]` and returning `ToolOutput[VerifyOutcome]` (or a new `StrEnum`). Route every enum member on the owning `Agent.routes`.
- **`providers.py` / `config.py`:** Swap or add speech/LLM providers here without changing `flow.py`.

## Validation and Tests

```bash
uv sync
uv run saleslumen cx validate flow:flow
uv run python -m unittest discover -s tests -t .
```

Run scripted and simulated Pipecat evals (requires `OPENROUTER_API_KEY` and Saleslumen/Deepgram keys in `.env`):

```bash
uv run pipecat eval suite evals/suite.yaml
```

## Configuration Hygiene

- Never commit `.env` or real Apps Script deployment ids.
- Keep `config.load()` reading process environment variables only; `bot.py` owns calling `load_dotenv()`.
- Keep function and method bodies compact with no internal blank lines.
