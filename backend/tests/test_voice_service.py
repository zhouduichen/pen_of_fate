import uuid

from conftest import TestingSessionLocal
from pen_of_fate_core.models import ActiveRef, Asset, ContentVersion, GenerationJob
from pen_of_fate_core.services.voice_service import (
    check_voxcpm_model,
    generate_character_voice_asset,
)


class FakeTTSModel:
    sample_rate = 24000


class FakeVoxCPM:
    tts_model = FakeTTSModel()

    def __init__(self):
        self.generated_text = ""

    def generate(self, **kwargs):
        self.generated_text = kwargs["text"]
        return [0.0, 0.1, -0.1]


def _accept_character_bible(project_id: str):
    db = TestingSessionLocal()
    version = ContentVersion(
        id=str(uuid.uuid4()),
        project_id=project_id,
        entity_type="character",
        entity_id="characters_default",
        version_number=1,
        content_json=[
            {
                "id": "char_linxia",
                "name": "林夏",
                "speaking_style": "语气温和，偶尔带着俏皮",
                "voice_suggestion": "清亮温柔少女音",
            }
        ],
        created_reason="test",
    )
    db.add(version)
    db.flush()
    db.add(
        ActiveRef(
            id=str(uuid.uuid4()),
            project_id=project_id,
            ref_type="character",
            ref_key="default",
            active_version_id=version.id,
        )
    )
    db.commit()
    db.close()


def test_check_voxcpm_model_reports_ready_model_dir(tmp_path):
    for name in [
        "config.json",
        "model.safetensors",
        "audiovae.pth",
        "tokenizer.json",
        "tokenizer_config.json",
        "special_tokens_map.json",
        "tokenization_voxcpm2.py",
    ]:
        (tmp_path / name).write_text("ok", encoding="utf-8")

    status = check_voxcpm_model(tmp_path, repo_dir=tmp_path, min_file_sizes={})

    assert status["status"] == "ready"
    assert status["missing_files"] == []
    assert status["model_dir"] == str(tmp_path)


def test_check_voxcpm_model_flags_missing_weight_and_temp_dir(tmp_path):
    (tmp_path / "config.json").write_text("ok", encoding="utf-8")
    (tmp_path / "._____temp").mkdir()

    status = check_voxcpm_model(tmp_path, repo_dir=tmp_path, min_file_sizes={})

    assert status["status"] == "incomplete"
    assert "model.safetensors" in status["missing_files"]
    assert any("._____temp" in warning for warning in status["warnings"])


def test_generate_character_voice_asset_uses_active_voice_requirement(client, test_project, tmp_path, monkeypatch):
    _accept_character_bible(test_project.id)
    fake_model = FakeVoxCPM()
    captured = {}

    def fake_writer(output_path, wav, sample_rate):
        captured["output_path"] = output_path
        captured["wav"] = wav
        captured["sample_rate"] = sample_rate
        output_path.write_bytes(b"fake-wav")

    monkeypatch.setattr("pen_of_fate_core.services.voice_service.PROJECTS_DIR", tmp_path)

    db = TestingSessionLocal()
    result = generate_character_voice_asset(
        db,
        project_id=test_project.id,
        character_id="char_linxia",
        text="谢谢，我叫林夏。",
        model_dir=tmp_path,
        model_loader=lambda _model_dir: fake_model,
        audio_writer=fake_writer,
    )
    db.close()

    asset = TestingSessionLocal().query(Asset).filter(Asset.id == result["asset_id"]).first()
    job = TestingSessionLocal().query(GenerationJob).filter(GenerationJob.id == result["job_id"]).first()

    assert result["asset_type"] == "voice"
    assert asset.owner_id == "char_linxia"
    assert asset.source == "ai_generated"
    assert asset.file_path.startswith("voice/")
    assert asset.metadata_json["voice_requirement"] == "清亮温柔少女音，语气温和，偶尔带着俏皮"
    assert "清亮温柔少女音" in fake_model.generated_text
    assert "谢谢，我叫林夏。" in fake_model.generated_text
    assert captured["sample_rate"] == 24000
    assert job.status == "success"
