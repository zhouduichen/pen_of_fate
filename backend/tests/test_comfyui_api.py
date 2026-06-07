"""ComfyUI API integration tests with a fake local ComfyUI client."""

import json
import uuid
from pathlib import Path

from conftest import TestingSessionLocal
from pen_of_fate_core.models import ActiveRef, Asset, ContentVersion, GenerationJob


def _workflow_file(tmp_path: Path) -> Path:
    workflow = {
        "nodes": [
            {
                "id": 1,
                "type": "CLIPTextEncode",
                "inputs": [{"name": "text", "widget": {"name": "text"}, "link": None}],
                "widgets_values": ["old positive"],
            },
            {
                "id": 2,
                "type": "CLIPTextEncode",
                "inputs": [{"name": "text", "widget": {"name": "text"}, "link": None}],
                "widgets_values": ["old negative"],
            },
            {
                "id": 3,
                "type": "KSampler",
                "inputs": [
                    {"name": "positive", "link": 10},
                    {"name": "negative", "link": 11},
                    {"name": "seed", "widget": {"name": "seed"}, "link": None},
                    {"name": "steps", "widget": {"name": "steps"}, "link": None},
                    {"name": "cfg", "widget": {"name": "cfg"}, "link": None},
                    {"name": "sampler_name", "widget": {"name": "sampler_name"}, "link": None},
                    {"name": "scheduler", "widget": {"name": "scheduler"}, "link": None},
                    {"name": "denoise", "widget": {"name": "denoise"}, "link": None},
                ],
                "widgets_values": [123, "fixed", 20, 7, "euler", "normal", 1],
            },
            {
                "id": 4,
                "type": "LoadImage",
                "inputs": [{"name": "image", "widget": {"name": "image"}, "link": None}],
                "widgets_values": ["old.png"],
            },
            {
                "id": 5,
                "type": "SaveImage",
                "inputs": [{"name": "filename_prefix", "widget": {"name": "filename_prefix"}, "link": None}],
                "widgets_values": ["ComfyUI"],
            },
        ],
        "links": [
            [10, 1, 0, 3, 0, "CONDITIONING"],
            [11, 2, 0, 3, 1, "CONDITIONING"],
        ],
    }
    path = tmp_path / "workflow.json"
    path.write_text(json.dumps(workflow), encoding="utf-8")
    return path


def _create_active_version(project_id: str, ref_type: str, content):
    db = TestingSessionLocal()
    version = ContentVersion(
        id=str(uuid.uuid4()),
        project_id=project_id,
        entity_type=ref_type,
        entity_id=f"{ref_type}_default",
        version_number=1,
        content_json=content,
        created_reason="test",
    )
    db.add(version)
    db.flush()
    db.add(ActiveRef(
        id=str(uuid.uuid4()),
        project_id=project_id,
        ref_type=ref_type,
        ref_key="default",
        active_version_id=version.id,
    ))
    db.commit()
    db.close()


def test_generate_image_queues_comfyui_workflow_and_registers_generated_asset(client, test_project, tmp_path, monkeypatch):
    from pen_of_fate_core.adapters.comfyui_adapter import ComfyUIConfig
    from pen_of_fate_core.routers import comfyui as comfyui_router

    workflow_path = _workflow_file(tmp_path)
    captured = {}

    class FakeComfyUIClient:
        def __init__(self, base_url, timeout_seconds=30):
            captured["base_url"] = base_url

        def upload_image(self, image_path):
            captured["uploaded_reference_exists"] = Path(image_path).is_file()
            return {"name": "reference_uploaded.png", "subfolder": "", "type": "input"}

        def queue_prompt(self, api_prompt):
            captured["api_prompt"] = api_prompt
            return "prompt-123"

        def wait_for_history(self, prompt_id, **kwargs):
            captured["prompt_id"] = prompt_id
            return {"outputs": {"5": {"images": [{"filename": "result.png", "subfolder": "", "type": "output"}]}}}

        def download_output_image(self, image, destination):
            Path(destination).write_bytes(b"generated-image")
            return Path(destination)

    monkeypatch.setattr(
        comfyui_router,
        "get_comfyui_config",
        lambda: ComfyUIConfig(
            base_url="http://127.0.0.1:8188",
            root_dir=tmp_path,
            workflow_path=workflow_path,
            timeout_seconds=1,
        ),
    )
    monkeypatch.setattr(comfyui_router, "ComfyUIClient", FakeComfyUIClient)

    _create_active_version(test_project.id, "story", {"title": "夏日约定", "tone": "温柔校园"})
    _create_active_version(test_project.id, "character", [
        {"id": "char_akari", "name": "明里", "appearance": "黑色长发", "personality": "害羞认真"}
    ])

    reference = client.post(
        f"/api/projects/{test_project.id}/assets/upload",
        data={"asset_type": "character_sprite", "owner_type": "character", "owner_id": "char_akari"},
        files={"file": ("ref.png", b"reference-image", "image/png")},
    ).json()

    response = client.post(
        f"/api/projects/{test_project.id}/comfyui/generate-image",
        json={
            "reference_asset_id": reference["id"],
            "character_id": "char_akari",
            "outfit_request": "白色连衣裙，浅蓝丝带",
            "extra_prompt": "standing pose",
        },
    )

    assert response.status_code == 200
    data = response.json()
    assert data["asset"]["source"] == "ai_generated"
    assert data["job"]["status"] == "success"
    assert captured["uploaded_reference_exists"] is True
    assert captured["api_prompt"]["1"]["inputs"]["text"].find("白色连衣裙") >= 0
    assert captured["api_prompt"]["1"]["inputs"]["text"].find("明里") >= 0
    assert captured["api_prompt"]["4"]["inputs"]["image"] == "reference_uploaded.png"

    db = TestingSessionLocal()
    generated = db.query(Asset).filter(Asset.id == data["asset"]["id"]).first()
    job = db.query(GenerationJob).filter(GenerationJob.id == data["job"]["id"]).first()
    db.close()

    assert generated is not None
    assert generated.metadata_json["reference_asset_id"] == reference["id"]
    assert "白色连衣裙" in generated.metadata_json["positive_prompt"]
    assert job.output_json["asset_id"] == generated.id


def test_train_lora_registers_reference_profile_when_no_training_workflow(client, test_project):
    reference = client.post(
        f"/api/projects/{test_project.id}/assets/upload",
        data={"asset_type": "character_sprite", "owner_type": "character", "owner_id": "char_akari"},
        files={"file": ("ref.png", b"reference-image", "image/png")},
    ).json()

    response = client.post(
        f"/api/projects/{test_project.id}/comfyui/train-lora",
        json={
            "reference_asset_id": reference["id"],
            "character_id": "char_akari",
            "trigger_word": "akari_visual",
            "lora_name": "akari_lora",
        },
    )

    assert response.status_code == 200
    data = response.json()
    assert data["profile"]["mode"] == "reference_adapter"
    assert data["profile"]["lora_name"] == "akari_lora"
    assert data["job"]["status"] == "success"

    db = TestingSessionLocal()
    updated = db.query(Asset).filter(Asset.id == reference["id"]).first()
    db.close()

    assert updated.metadata_json["comfyui_profile"]["trigger_word"] == "akari_visual"
