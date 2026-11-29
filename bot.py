"""One voice call. Entrypoint only."""

from functools import cache
from pathlib import Path

from dotenv import load_dotenv
from pipecat.runner.run import app

from flow import flow
from saleslumen.cx.live.routes import register
from saleslumen.cx.voice.runner import serve_flow

ROOT = Path(__file__).resolve().parent
load_dotenv(ROOT / ".env")


@cache
def _flow():
    return flow


def _register():
    live_flow = _flow()
    register(app, flow=live_flow, global_names=tuple(item.name for item in live_flow.global_handoffs))


_register()


async def bot(runner_args):
    from config import load
    from providers import build_llm, build_stt, build_tts
    settings = load()
    stt = build_stt(settings)
    tts = build_tts(settings)
    llm = build_llm(settings)
    await serve_flow(runner_args, _flow(), settings, stt=stt, tts=tts, llm=llm)


if __name__ == "__main__":
    from pipecat.runner.run import main
    main()