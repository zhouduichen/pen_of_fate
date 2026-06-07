"""OpenAI API 文本适配器"""
import json, os
from .base import BaseTextAdapter
from ..llm_config import get_text_generation_config


class OpenAIAdapter(BaseTextAdapter):
    """调用 OpenAI 兼容 API 进行文本分析。"""

    def __init__(self, api_key: str = "", api_base: str = "", model: str = ""):
        env_config = get_text_generation_config()
        self.api_key = api_key or env_config.api_key
        self.api_base = (api_base or env_config.api_base).rstrip("/")
        self.model = model or env_config.model

    def _call_api(self, system_prompt: str, user_prompt: str) -> dict:
        """调用 OpenAI chat completions API。"""
        import requests

        url = f"{self.api_base}/chat/completions" if self.api_base else "https://api.openai.com/v1/chat/completions"
        headers = {"Authorization": f"Bearer {self.api_key}", "Content-Type": "application/json"}

        payload = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            "temperature": 0.7,
            "response_format": {"type": "json_object"},
        }

        resp = requests.post(url, json=payload, headers=headers, timeout=120)
        resp.raise_for_status()
        data = resp.json()
        content = data["choices"][0]["message"]["content"]
        return json.loads(content)

    def analyze_text(self, text: str) -> dict:
        """分析文本生成故事/角色/场景/情绪结构。"""
        system = """你是一个 Galgame 剧本分析助手。分析用户提供的文本，输出 JSON，格式如下：
{
  "story": {"title": "...", "genre": "...", "tone": "...", "summary": "...", "chapters": ["..."]},
  "characters": [{"id": "char_xxx", "name": "...", "importance": "主角", "personality": "...", "appearance": "..."}],
  "scenes": [{"id": "scene_xxx", "name": "...", "description": "...", "tags": ["..."], "atmosphere": "..."}],
  "emotions": {"basic_tags": ["happy","sad","angry","calm","surprised","fearful","disgusted"], "nodes": [{"id": "emotion_xxx", "type": "...", "intensity": 0.5}]}
}"""
        return self._call_api(system, text[:8000])

    def generate_gamescript(self, story: dict, characters: list, scenes: list, emotions: dict) -> dict:
        """基于 Bible 生成 GameScript JSON。"""
        bibles = json.dumps({"story": story, "characters": characters, "scenes": scenes, "emotions": emotions}, ensure_ascii=False)

        system = """你是一个 Galgame 剧本生成器。根据提供的 Bible 数据，生成可播放的 GameScript JSON。
每个 node 包含背景、台词、选项。格式：
{
  "nodes": [
    {
      "id": "node_001",
      "chapter_id": "chapter_1",
      "scene_id": "scene_xxx",
      "background_ref": "",
      "bgm_ref": "",
      "lines": [
        {"id": "line_001", "character_id": "", "text": "旁白", "emotion": "daily"},
        {"id": "line_002", "character_id": "char_xxx", "text": "台词", "emotion": "happy", "expression": "smile"}
      ],
      "choices": []
    }
  ],
  "metadata": {"title": "...", "total_nodes": 0}
}
注意：character_id 使用角色的 id 字段。expression 用英文。"""
        return self._call_api(system, f"请根据以下 Bible 生成 5-8 个节点的 GameScript：\n{bibles}")
