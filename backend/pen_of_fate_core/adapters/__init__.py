"""Text adapter selection."""
from sqlalchemy.orm import Session

from ..llm_config import get_text_generation_config
from ..models import AIConfig
from .base import BaseTextAdapter
from .mock_adapter import MockTextAdapter


def get_text_adapter(db: Session, project_id: str) -> BaseTextAdapter:
    config = db.query(AIConfig).filter(
        AIConfig.project_id == project_id,
        AIConfig.is_active == "active",
    ).first()

    if config and config.api_key and config.provider in ("openai", "custom", "qwen"):
        from .openai_adapter import OpenAIAdapter
        return OpenAIAdapter(
            api_key=config.api_key,
            api_base=config.api_base,
            model=config.model_name,
        )

    env_config = get_text_generation_config()
    if env_config.is_configured:
        from .openai_adapter import OpenAIAdapter
        return OpenAIAdapter()

    return MockTextAdapter()


__all__ = ["BaseTextAdapter", "MockTextAdapter", "get_text_adapter"]
