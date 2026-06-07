"""文本 AI 适配器抽象基类"""
from abc import ABC, abstractmethod
from typing import Optional


class BaseTextAdapter(ABC):
    """所有文本 AI 适配器的基类。子类必须实现 analyze_text 和 generate_gamescript。"""

    @abstractmethod
    def analyze_text(self, text: str) -> dict:
        """分析文本，返回 {story, characters, scenes, emotions}"""
        ...

    @abstractmethod
    def generate_gamescript(self, story: dict, characters: list, scenes: list, emotions: dict) -> dict:
        """基于已确认的 Bible 生成 GameScript JSON"""
        ...

    def generate_story_candidates(self, text: str) -> list:
        """默认通过 analyze_text 提取故事候选"""
        result = self.analyze_text(text)
        story = result.get("story", {})
        return [{"version": "default", "content": story, "confidence": 0.8}]

    def generate_character_candidates(self, text: str) -> list:
        result = self.analyze_text(text)
        characters = result.get("characters", [])
        return [{"version": "default", "content": characters, "confidence": 0.8}]

    def generate_scene_candidates(self, text: str) -> list:
        result = self.analyze_text(text)
        scenes = result.get("scenes", [])
        return [{"version": "default", "content": scenes, "confidence": 0.8}]

    def generate_emotion_candidates(self, text: str) -> list:
        result = self.analyze_text(text)
        emotions = result.get("emotions", {})
        return [{"version": "default", "content": emotions, "confidence": 0.8}]
