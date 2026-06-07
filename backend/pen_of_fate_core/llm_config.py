"""LLM provider configuration helpers."""
from __future__ import annotations

import os
from dataclasses import dataclass

from .paths import BACKEND_DIR

_DOTENV_LOADED = False


@dataclass(frozen=True)
class ProviderConfig:
    api_key: str
    api_base: str
    model: str

    @property
    def is_configured(self) -> bool:
        return bool(self.api_key)


def load_local_env() -> None:
    """Load backend/.env without overriding real environment variables."""
    global _DOTENV_LOADED
    if _DOTENV_LOADED:
        return
    if os.environ.get("PEN_OF_FATE_TEST"):
        _DOTENV_LOADED = True
        return

    env_path = BACKEND_DIR / ".env"
    if env_path.is_file():
        for raw_line in env_path.read_text(encoding="utf-8").splitlines():
            line = raw_line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, value = line.split("=", 1)
            os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))

    _DOTENV_LOADED = True


def _first_env(*names: str, default: str = "") -> str:
    load_local_env()
    for name in names:
        value = os.environ.get(name, "")
        if value:
            return value
    return default


def get_text_generation_config() -> ProviderConfig:
    provider = _first_env("TEXT_GENERATION_PROVIDER", default="deepseek").lower().strip()

    if provider == "qwen":
        return ProviderConfig(
            api_key=_first_env("TEXT_GENERATION_API_KEY", "QWEN_API_KEY"),
            api_base=_first_env(
                "TEXT_GENERATION_API_BASE",
                "QWEN_API_BASE",
                default="https://dashscope.aliyuncs.com/compatible-mode/v1",
            ).rstrip("/"),
            model=_first_env("TEXT_GENERATION_MODEL", default="qwen-plus"),
        )

    # deepseek / openai / custom
    return ProviderConfig(
        api_key=_first_env("TEXT_GENERATION_API_KEY", "DEEPSEEK_API_KEY", "OPENAI_API_KEY"),
        api_base=_first_env(
            "TEXT_GENERATION_API_BASE",
            "DEEPSEEK_API_BASE",
            "OPENAI_API_BASE",
            default="https://api.deepseek.com",
        ).rstrip("/"),
        model=_first_env("TEXT_GENERATION_MODEL", "DEEPSEEK_MODEL", "OPENAI_MODEL", default="deepseek-chat"),
    )


def get_embedding_config() -> ProviderConfig:
    return ProviderConfig(
        api_key=_first_env("EMBEDDING_API_KEY", "QWEN_API_KEY"),
        api_base=_first_env(
            "EMBEDDING_API_BASE",
            "QWEN_API_BASE",
            default="https://dashscope.aliyuncs.com/compatible-mode/v1",
        ).rstrip("/"),
        model=_first_env("EMBEDDING_MODEL", default="text-embedding-v4"),
    )


def get_rerank_config() -> ProviderConfig:
    return ProviderConfig(
        api_key=_first_env("RERANK_API_KEY", "QWEN_API_KEY"),
        api_base=_first_env(
            "RERANK_API_BASE",
            "QWEN_API_BASE",
            default="https://dashscope.aliyuncs.com/compatible-mode/v1",
        ).rstrip("/"),
        model=_first_env("RERANK_MODEL", default="qwen3-rerank"),
    )
