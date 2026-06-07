"""Mock AI Adapter — 返回假数据"""
from ..mock_data.demo_data import (
    mock_story_bible,
    mock_character_bible,
    mock_scene_bible,
    mock_emotion_bible,
    mock_gamescript,
)
from .base import BaseTextAdapter


class MockTextAdapter(BaseTextAdapter):
    """阶段 0 使用的假数据生成器"""

    def analyze_text(self, text: str) -> dict:
        return {
            "story": mock_story_bible(),
            "characters": mock_character_bible(),
            "scenes": mock_scene_bible(),
            "emotions": mock_emotion_bible(),
        }

    def generate_story_candidates(self, text: str) -> list:
        return [{"version": "default", "content": mock_story_bible(), "confidence": 0.95}]

    def generate_character_candidates(self, text: str) -> list:
        return [{"version": "default", "content": mock_character_bible(), "confidence": 0.92}]

    def generate_scene_candidates(self, text: str) -> list:
        return [{"version": "default", "content": mock_scene_bible(), "confidence": 0.90}]

    def generate_emotion_candidates(self, text: str) -> list:
        return [{"version": "default", "content": mock_emotion_bible(), "confidence": 0.85}]

    def generate_gamescript(self, story, characters, scenes, emotions) -> dict:
        return mock_gamescript()
