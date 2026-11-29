# Contributing

This repository is the billing voice **application** on `saleslumen[cx]` (`../saleslumen/python/saleslumen`). Edit domain code at the repo root: `flow.py`, `tools.py`, `account.py`, `passcode.py`, and `workflows/refund/`.

## Validate

```bash
uv sync
uv run saleslumen cx validate flow:flow
uv run saleslumen cx run flow:flow
```

## Tests

```bash
uv run python -m unittest discover -s tests -t .
```

Harness tests import `TestHarness` from `saleslumen.cx.testing.harness` and `flow` from the local `flow` module.

## Config

Do not commit `.env`. The SDK’s `config.load()` is env-only; `bot.py` calls `load_dotenv` at import and `load()` inside `bot()`.