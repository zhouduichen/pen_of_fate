"""Pen of Fate — adapters package"""
from sqlalchemy.orm import Session
from ..models import AIConfig
from .base import BaseTextAdapter
from .mock_adapter import MockTextAdapter


def get_text_adapter(db: Session, project_id: str) -> BaseTextAdapter:
    """根据项目配置返回合适的文本适配器。未配置时返回 MockTextAdapter。"""
    config = db.query(AIConfig).filter(
        AIConfig.project_id == project_id,
        AIConfig.is_active == "active",
    ).first()

    if config and config.api_key:
        if config.provider in ("openai", "custom"):
            from .openai_adapter import OpenAIAdapter
            return OpenAIAdapter(
                api_key=config.api_key,
                api_base=config.api_base,
                model=config.model_name,
            )
        # 可在此扩展其他 provider

    return MockTextAdapter()


__all__ = ["BaseTextAdapter", "MockTextAdapter", "get_text_adapter"]
