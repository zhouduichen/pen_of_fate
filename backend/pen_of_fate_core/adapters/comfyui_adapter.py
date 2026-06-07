"""ComfyUI image-generation adapter.

This module keeps ComfyUI-specific details outside the application flow:
workflow conversion, prompt patching, upload/queue/history calls, and prompt
composition from the accepted text-analysis result.
"""
from __future__ import annotations

import copy
import mimetypes
import os
import time
import uuid
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import httpx


DEFAULT_NEGATIVE_PROMPT = (
    "low quality, worst quality, bad anatomy, bad hands, extra fingers, "
    "missing fingers, extra arms, extra legs, malformed limbs, deformed body, "
    "bad face, asymmetrical eyes, blurry, text, watermark, logo, signature, "
    "cropped body, out of frame"
)


class ComfyUIError(RuntimeError):
    """Raised when ComfyUI cannot complete the requested operation."""


@dataclass(frozen=True)
class ComfyUIConfig:
    base_url: str
    root_dir: Path
    workflow_path: Path
    timeout_seconds: float = 30.0


def get_comfyui_config() -> ComfyUIConfig:
    """Load ComfyUI connection settings from env, with local Windows defaults."""
    root = Path(os.environ.get("COMFYUI_ROOT", r"D:\ComfyUI")).resolve()
    workflow = Path(
        os.environ.get(
            "COMFYUI_WORKFLOW_PATH",
            str(root / "user" / "default" / "workflows" / "gal.json"),
        )
    ).resolve()
    return ComfyUIConfig(
        base_url=os.environ.get("COMFYUI_API_URL", "http://127.0.0.1:8188").rstrip("/"),
        root_dir=root,
        workflow_path=workflow,
        timeout_seconds=float(os.environ.get("COMFYUI_TIMEOUT_SECONDS", "30")),
    )


_WIDGET_MAPPINGS: dict[str, list[tuple[str, int]]] = {
    "KSampler": [
        ("seed", 0),
        ("steps", 2),
        ("cfg", 3),
        ("sampler_name", 4),
        ("scheduler", 5),
        ("denoise", 6),
    ],
    "KSamplerAdvanced": [
        ("add_noise", 0),
        ("noise_seed", 1),
        ("steps", 2),
        ("cfg", 3),
        ("sampler_name", 4),
        ("scheduler", 5),
        ("start_at_step", 6),
        ("end_at_step", 7),
        ("return_with_leftover_noise", 8),
    ],
    "LoadImage": [("image", 0)],
    "CLIPTextEncode": [("text", 0)],
    "CLIPTextEncodeSDXL": [("width", 0), ("height", 1), ("crop_w", 2), ("crop_h", 3), ("target_width", 4), ("target_height", 5), ("text_g", 6), ("text_l", 7)],
    "EmptyLatentImage": [("width", 0), ("height", 1), ("batch_size", 2)],
    "CheckpointLoaderSimple": [("ckpt_name", 0)],
    "LoraLoader": [("lora_name", 0), ("strength_model", 1), ("strength_clip", 2)],
    "LoraLoaderModelOnly": [("lora_name", 0), ("strength_model", 1)],
    "IPAdapterUnifiedLoader": [("preset", 0)],
    "IPAdapterAdvanced": [
        ("weight", 0),
        ("weight_type", 1),
        ("combine_embeds", 2),
        ("start_at", 3),
        ("end_at", 4),
        ("embeds_scaling", 5),
    ],
    "SaveImage": [("filename_prefix", 0)],
}


def load_workflow(path: str | Path) -> dict[str, Any]:
    """Read a ComfyUI workflow JSON file."""
    import json

    workflow_path = Path(path)
    if not workflow_path.is_file():
        raise ComfyUIError(f"ComfyUI workflow not found: {workflow_path}")
    return json.loads(workflow_path.read_text(encoding="utf-8"))


def build_api_prompt_from_workflow(workflow: dict[str, Any]) -> dict[str, Any]:
    """Convert a ComfyUI UI workflow into the API prompt graph.

    If the workflow is already an API prompt graph, a deep copy is returned.
    """
    if "nodes" not in workflow:
        if all(isinstance(v, dict) and "class_type" in v for v in workflow.values()):
            return copy.deepcopy(workflow)
        raise ComfyUIError("Unsupported ComfyUI workflow format")

    link_lookup = _build_link_lookup(workflow.get("links", []))
    api_prompt: dict[str, Any] = {}

    for node in workflow.get("nodes", []):
        node_id = str(node["id"])
        inputs: dict[str, Any] = {}

        for input_def in node.get("inputs", []):
            input_name = input_def.get("name", "")
            link_id = input_def.get("link")
            if link_id is not None:
                source = link_lookup.get(link_id)
                if source:
                    inputs[input_name] = [str(source[0]), source[1]]

        for input_name, value in _widget_values_for_node(node).items():
            if input_name not in inputs:
                inputs[input_name] = value

        api_prompt[node_id] = {
            "class_type": node.get("type", ""),
            "inputs": inputs,
        }

    return api_prompt


def patch_api_prompt(
    api_prompt: dict[str, Any],
    *,
    positive_prompt: str,
    negative_prompt: str = DEFAULT_NEGATIVE_PROMPT,
    load_image_name: str = "",
    output_prefix: str = "",
    lora_name: str = "",
    node_overrides: dict[str, dict[str, Any]] | None = None,
) -> dict[str, Any]:
    """Patch the API prompt graph in-place and return it for chaining."""
    positive_id, negative_id = _find_positive_negative_text_nodes(api_prompt)
    if positive_id:
        _set_text_prompt(api_prompt[positive_id], positive_prompt)
    if negative_id and negative_prompt:
        _set_text_prompt(api_prompt[negative_id], negative_prompt)

    if load_image_name:
        for node in api_prompt.values():
            if _class_type(node) == "LoadImage" and "image" in node.get("inputs", {}):
                node["inputs"]["image"] = load_image_name

    if output_prefix:
        for node in api_prompt.values():
            if "SaveImage" in _class_type(node):
                node.setdefault("inputs", {})["filename_prefix"] = output_prefix

    if lora_name:
        for node in api_prompt.values():
            node_class = _class_type(node).lower()
            if "lora" not in node_class:
                continue
            inputs = node.setdefault("inputs", {})
            for key in ("lora_name", "lora", "name"):
                if key in inputs:
                    inputs[key] = lora_name
                    break

    for node_id, overrides in (node_overrides or {}).items():
        key = str(node_id)
        if key not in api_prompt:
            raise ComfyUIError(f"Node override targets missing node: {node_id}")
        api_prompt[key].setdefault("inputs", {}).update(overrides)

    return api_prompt


def compose_character_prompt(
    *,
    story: dict[str, Any] | None,
    characters: list[dict[str, Any]] | dict[str, Any] | None,
    character_id: str = "",
    outfit_request: str = "",
    extra_prompt: str = "",
) -> str:
    """Build an image prompt from accepted text-analysis content."""
    normalized_characters = _normalize_characters(characters)
    character = _select_character(normalized_characters, character_id)
    story = story or {}

    parts = [
        "masterpiece, best quality, high quality",
        "anime style, visual novel character sprite",
        "solo, full body, standing, front view, looking at viewer",
        "clean lineart, detailed eyes, soft lighting, transparent or simple background",
    ]

    if character:
        if character.get("name"):
            parts.append(f"character name: {character['name']}")
        if character.get("appearance"):
            parts.append(f"appearance: {character['appearance']}")
        if character.get("personality"):
            parts.append(f"personality: {character['personality']}")

    if story.get("tone"):
        parts.append(f"story tone: {story['tone']}")
    if story.get("title"):
        parts.append(f"from visual novel: {story['title']}")
    if outfit_request:
        parts.append(f"outfit change: {outfit_request}")
    if extra_prompt:
        parts.append(extra_prompt)

    return ", ".join(str(p).strip() for p in parts if str(p).strip())


def extract_output_images(history_entry: dict[str, Any]) -> list[dict[str, str]]:
    """Return image descriptors from a ComfyUI history record."""
    if len(history_entry) == 1 and "outputs" not in history_entry:
        history_entry = next(iter(history_entry.values()))

    images: list[dict[str, str]] = []
    for output in (history_entry.get("outputs") or {}).values():
        for image in output.get("images", []) or []:
            filename = image.get("filename")
            if filename:
                images.append({
                    "filename": filename,
                    "subfolder": image.get("subfolder", ""),
                    "type": image.get("type", "output"),
                })
    return images


def find_lora_file(root_dir: str | Path, lora_name: str) -> Path | None:
    """Find a LoRA file by exact filename or stem under ComfyUI/models/loras."""
    if not lora_name:
        return None
    lora_dir = Path(root_dir) / "models" / "loras"
    if not lora_dir.is_dir():
        return None
    wanted = lora_name.lower()
    for path in lora_dir.rglob("*"):
        if not path.is_file() or path.suffix.lower() not in {".safetensors", ".ckpt", ".pt"}:
            continue
        if path.name.lower() == wanted or path.stem.lower() == wanted:
            return path
    return None


class ComfyUIClient:
    """Small synchronous client for the local ComfyUI HTTP API."""

    def __init__(self, base_url: str, timeout_seconds: float = 30.0):
        self.base_url = base_url.rstrip("/")
        self.timeout_seconds = timeout_seconds

    def health(self) -> dict[str, Any]:
        try:
            response = httpx.get(self._url("/prompt"), timeout=self.timeout_seconds)
            response.raise_for_status()
            return {"connected": True, "prompt": response.json()}
        except Exception as exc:  # pragma: no cover - exercised by integration use
            return {"connected": False, "error": str(exc)}

    def upload_image(self, image_path: str | Path) -> dict[str, Any]:
        path = Path(image_path)
        if not path.is_file():
            raise ComfyUIError(f"Reference image not found: {path}")

        mime_type = mimetypes.guess_type(path.name)[0] or "application/octet-stream"
        with path.open("rb") as image_file:
            response = httpx.post(
                self._url("/upload/image"),
                data={"type": "input", "overwrite": "true"},
                files={"image": (path.name, image_file, mime_type)},
                timeout=self.timeout_seconds,
            )
        response.raise_for_status()
        return response.json()

    def queue_prompt(self, api_prompt: dict[str, Any]) -> str:
        payload = {"prompt": api_prompt, "client_id": str(uuid.uuid4())}
        response = httpx.post(self._url("/prompt"), json=payload, timeout=self.timeout_seconds)
        response.raise_for_status()
        data = response.json()
        if data.get("node_errors"):
            raise ComfyUIError(f"ComfyUI rejected workflow: {data['node_errors']}")
        prompt_id = data.get("prompt_id")
        if not prompt_id:
            raise ComfyUIError(f"ComfyUI did not return prompt_id: {data}")
        return prompt_id

    def wait_for_history(
        self,
        prompt_id: str,
        *,
        timeout_seconds: float = 600,
        poll_interval_seconds: float = 2,
    ) -> dict[str, Any]:
        deadline = time.time() + timeout_seconds
        while time.time() < deadline:
            response = httpx.get(self._url(f"/history/{prompt_id}"), timeout=self.timeout_seconds)
            response.raise_for_status()
            data = response.json()
            entry = data.get(prompt_id)
            if entry:
                status = (entry.get("status") or {})
                status_text = status.get("status_str") or status.get("status")
                if status_text in ("error", "failed"):
                    raise ComfyUIError(f"ComfyUI workflow failed: {status}")
                if entry.get("outputs"):
                    return entry
            time.sleep(poll_interval_seconds)
        raise ComfyUIError(f"Timed out waiting for ComfyUI prompt {prompt_id}")

    def download_output_image(self, image: dict[str, str], destination: str | Path) -> Path:
        dest = Path(destination)
        dest.parent.mkdir(parents=True, exist_ok=True)
        response = httpx.get(
            self._url("/view"),
            params={
                "filename": image["filename"],
                "subfolder": image.get("subfolder", ""),
                "type": image.get("type", "output"),
            },
            timeout=self.timeout_seconds,
        )
        response.raise_for_status()
        dest.write_bytes(response.content)
        return dest

    def _url(self, path: str) -> str:
        return f"{self.base_url}{path}"


def _build_link_lookup(links: list[Any]) -> dict[Any, tuple[Any, int]]:
    lookup: dict[Any, tuple[Any, int]] = {}
    for link in links:
        if isinstance(link, dict):
            lookup[link.get("id")] = (link.get("origin_id"), int(link.get("origin_slot", 0)))
        elif isinstance(link, (list, tuple)) and len(link) >= 3:
            lookup[link[0]] = (link[1], int(link[2]))
    return lookup


def _widget_values_for_node(node: dict[str, Any]) -> dict[str, Any]:
    node_type = node.get("type", "")
    values = list(node.get("widgets_values") or [])
    mapping = _WIDGET_MAPPINGS.get(node_type)
    if mapping:
        return {name: values[index] for name, index in mapping if index < len(values)}

    widget_inputs = [
        inp.get("name", "")
        for inp in node.get("inputs", [])
        if inp.get("widget") and inp.get("type") != "IMAGEUPLOAD" and inp.get("name") != "upload"
    ]
    return {
        input_name: values[index]
        for index, input_name in enumerate(widget_inputs)
        if input_name and index < len(values)
    }


def _find_positive_negative_text_nodes(api_prompt: dict[str, Any]) -> tuple[str | None, str | None]:
    for node in api_prompt.values():
        if "KSampler" not in _class_type(node):
            continue
        positive = node.get("inputs", {}).get("positive")
        negative = node.get("inputs", {}).get("negative")
        pos_id = str(positive[0]) if isinstance(positive, list) and positive else None
        neg_id = str(negative[0]) if isinstance(negative, list) and negative else None
        return pos_id, neg_id

    text_nodes = [
        node_id
        for node_id, node in api_prompt.items()
        if "TextEncode" in _class_type(node) and _has_text_input(node)
    ]
    positive_id = text_nodes[0] if text_nodes else None
    negative_id = text_nodes[1] if len(text_nodes) > 1 else None
    return positive_id, negative_id


def _set_text_prompt(node: dict[str, Any], text: str) -> None:
    inputs = node.setdefault("inputs", {})
    if "text" in inputs:
        inputs["text"] = text
    elif "text_g" in inputs or "text_l" in inputs:
        inputs["text_g"] = text
        inputs["text_l"] = text


def _has_text_input(node: dict[str, Any]) -> bool:
    inputs = node.get("inputs", {})
    return any(key in inputs for key in ("text", "text_g", "text_l"))


def _class_type(node: dict[str, Any]) -> str:
    return str(node.get("class_type", ""))


def _normalize_characters(characters: list[dict[str, Any]] | dict[str, Any] | None) -> list[dict[str, Any]]:
    if isinstance(characters, list):
        return [c for c in characters if isinstance(c, dict)]
    if isinstance(characters, dict):
        for key in ("characters", "items", "content"):
            value = characters.get(key)
            if isinstance(value, list):
                return [c for c in value if isinstance(c, dict)]
    return []


def _select_character(characters: list[dict[str, Any]], character_id: str) -> dict[str, Any]:
    if character_id:
        for character in characters:
            if character.get("id") == character_id or character.get("name") == character_id:
                return character
    return characters[0] if characters else {}
