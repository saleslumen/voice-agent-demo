"""Typed process configuration for Deepgram, OpenRouter, and Saleslumen."""

from typing import Literal, Self

from pydantic import ValidationError, field_validator, model_validator
from saleslumen.cx.voice.config import Config as CxConfig
from saleslumen.cx.voice.config import ConfigError, Required

SttProvider = Literal["deepgram-flux"]
TtsProvider = Literal["deepgram-flux"]
LlmProvider = Literal["deepgram", "openrouter"]


class Config(CxConfig):
    """Closed settings for one billing voice process."""

    stt_provider: SttProvider = "deepgram-flux"
    tts_provider: TtsProvider = "deepgram-flux"
    llm_provider: LlmProvider = "deepgram"
    deepgram_api_key: Required
    deepgram_voice: str = "flux-alexis-en"
    deepgram_llm_model: str = "think-fast"
    openrouter_api_key: str = ""
    openrouter_model: str = "openai/gpt-4.1"
    @field_validator("deepgram_voice")
    @classmethod
    def flux_voice(cls, value: str) -> str:
        if not value.startswith("flux-"):
            raise ValueError("DEEPGRAM_VOICE must be a Flux voice, such as flux-alexis-en")
        return value
    @model_validator(mode="after")
    def openrouter_key_when_selected(self) -> Self:
        if self.llm_provider == "openrouter" and self.openrouter_api_key == "":
            raise ValueError("OPENROUTER_API_KEY is required when LLM_PROVIDER=openrouter")
        return self


def load() -> Config:
    """Read configuration from the environment and reject unknown providers."""
    try:
        return Config(_env_file=None)
    except ValidationError as exc:
        raise ConfigError(_validation_message(exc)) from exc


def _validation_message(exc: ValidationError) -> str:
    return "\n".join(_error_line(error) for error in exc.errors())


def _error_line(error) -> str:
    msg = error["msg"].removeprefix("Value error, ")
    if not error["loc"]:
        return msg
    return f"{str(error['loc'][-1]).upper()}: {msg}"