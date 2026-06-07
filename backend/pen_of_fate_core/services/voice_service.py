"""VoxCPM voice generation and asset registration."""
from __future__ import annotations

import hashlib
import importlib.util
import os
import re
import sys
import uuid
from datetime import datetime
from functools import lru_cache
from pathlib import Path
from typing import Any, Callable

from sqlalchemy.orm import Session

from ..models import ActiveRef, Asset, ContentVersion, GenerationJob
from ..paths import PROJECTS_DIR

DEFAULT_VOXCPM_REPO_DIR = Path(os.environ.get("VOXCPM_REPO_DIR", r"D:\VoxCPM-main\VoxCPM-main"))
DEFAULT_VOXCPM_MODEL_DIR = Path(os.environ.get("VOXCPM_MODEL_DIR", r"D:\VoxCPM-main\models\VoxCPM2"))

REQUIRED_MODEL_FILES = [
    "config.json",
    "model.safetensors",
    "audiovae.pth",
    "tokenizer.json",
    "tokenizer_config.json",
    "special_tokens_map.json",
    "tokenization_voxcpm2.py",
]

DEFAULT_MIN_FILE_SIZES = {
    "model.safetensors": 1_000_000_000,
    "audiovae.pth": 50_000_000,
    "tokenizer.json": 1_000_000,
}


def check_voxcpm_model(
    model_dir: str | Path | None = None,
    repo_dir: str | Path | None = None,
    min_file_sizes: dict[str, int] | None = None,
) -> dict[str, Any]:
    """Check local VoxCPM model files without loading the model."""
    model_path = Path(model_dir or DEFAULT_VOXCPM_MODEL_DIR).resolve()
    repo_path = Path(repo_dir or DEFAULT_VOXCPM_REPO_DIR).resolve()
    size_thresholds = DEFAULT_MIN_FILE_SIZES if min_file_sizes is None else min_file_sizes

    missing_files: list[str] = []
    undersized_files: list[dict[str, Any]] = []
    file_sizes: dict[str, int] = {}

    for name in REQUIRED_MODEL_FILES:
        path = model_path / name
        if not path.is_file():
            missing_files.append(name)
            continue
        size = path.stat().st_size
        file_sizes[name] = size
        minimum = size_thresholds.get(name)
        if minimum and size < minimum:
            undersized_files.append({"name": name, "size": size, "minimum": minimum})

    warnings: list[str] = []
    if model_path.is_dir():
        temp_dirs = [p.name for p in model_path.iterdir() if p.is_dir() and "temp" in p.name.lower()]
        for temp_dir in temp_dirs:
            warnings.append(f"Found temporary download directory: {temp_dir}")
    else:
        warnings.append("Model directory does not exist")

    src_dir = repo_path / "src"
    module_available = importlib.util.find_spec("voxcpm") is not None or (src_dir / "voxcpm").is_dir()
    soundfile_available = importlib.util.find_spec("soundfile") is not None

    status = "ready" if not missing_files and not undersized_files else "incomplete"
    runtime_ready = status == "ready" and module_available and soundfile_available
    if not module_available:
        warnings.append("Python package 'voxcpm' is not importable and repo src was not found")
    if not soundfile_available:
        warnings.append("Python package 'soundfile' is not importable")

    return {
        "status": status,
        "runtime_ready": runtime_ready,
        "model_dir": str(model_path),
        "repo_dir": str(repo_path),
        "required_files": REQUIRED_MODEL_FILES,
        "missing_files": missing_files,
        "undersized_files": undersized_files,
        "file_sizes": file_sizes,
        "module_available": module_available,
        "soundfile_available": soundfile_available,
        "warnings": warnings,
    }


def _ensure_voxcpm_import_path(repo_dir: Path = DEFAULT_VOXCPM_REPO_DIR) -> None:
    src_dir = repo_dir / "src"
    if importlib.util.find_spec("voxcpm") is None and (src_dir / "voxcpm").is_dir():
        sys.path.insert(0, str(src_dir))


@lru_cache(maxsize=1)
def _load_voxcpm_model(model_dir: str):
    _ensure_voxcpm_import_path()
    from voxcpm import VoxCPM

    device = os.environ.get("VOXCPM_DEVICE") or None
    return VoxCPM.from_pretrained(
        str(model_dir),
        load_denoiser=False,
        local_files_only=True,
        optimize=False,
        device=device,
    )


def _write_wav(output_path: Path, wav: Any, sample_rate: int) -> None:
    import soundfile as sf

    sf.write(str(output_path), wav, sample_rate)


def _get_active_content(db: Session, project_id: str, ref_type: str) -> Any:
    active = db.query(ActiveRef).filter(
        ActiveRef.project_id == project_id,
        ActiveRef.ref_type == ref_type,
    ).first()
    if not active:
        return None
    version = db.query(ContentVersion).filter(ContentVersion.id == active.active_version_id).first()
    return version.content_json if version else None


def get_active_character_profiles(db: Session, project_id: str) -> list[dict[str, Any]]:
    content = _get_active_content(db, project_id, "character")
    if isinstance(content, list):
        return [item for item in content if isinstance(item, dict)]
    if isinstance(content, dict):
        characters = content.get("characters", [])
        if isinstance(characters, list):
            return [item for item in characters if isinstance(item, dict)]
    return []


def _find_character_profile(db: Session, project_id: str, character_id: str) -> dict[str, Any]:
    for profile in get_active_character_profiles(db, project_id):
        if profile.get("id") == character_id:
            return profile
    raise ValueError(f"Character '{character_id}' has no active voice profile")


def _build_voice_requirement(profile: dict[str, Any], override: str = "") -> str:
    if override.strip():
        return override.strip()

    parts = []
    for key in ("voice_suggestion", "speaking_style"):
        value = str(profile.get(key, "")).strip()
        if value and value not in parts:
            parts.append(value)
    return "，".join(parts)


def _pick_sample_text(db: Session, project_id: str, profile: dict[str, Any], explicit_text: str = "") -> str:
    if explicit_text.strip():
        return explicit_text.strip()

    gamescript = _get_active_content(db, project_id, "gamescript")
    character_id = profile.get("id", "")
    if isinstance(gamescript, dict):
        for node in gamescript.get("nodes", []):
            if not isinstance(node, dict):
                continue
            for line in node.get("lines", []):
                if (
                    isinstance(line, dict)
                    and line.get("character_id") == character_id
                    and str(line.get("text", "")).strip()
                ):
                    return str(line["text"]).strip()

    name = str(profile.get("name") or character_id or "角色").strip()
    return f"你好，我是{name}，很高兴与你相遇。"


def _build_voxcpm_text(text: str, voice_requirement: str) -> str:
    if voice_requirement:
        return f"({voice_requirement}){text}"
    return text


def _safe_filename_part(value: str) -> str:
    cleaned = re.sub(r"[^A-Za-z0-9_-]+", "_", value).strip("_")
    return cleaned or "character"


def _project_voice_dir(project_id: str) -> Path:
    voice_dir = Path(PROJECTS_DIR) / project_id / "assets" / "voice"
    voice_dir.mkdir(parents=True, exist_ok=True)
    return voice_dir


def _hash_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()[:16]


def generate_character_voice_asset(
    db: Session,
    project_id: str,
    character_id: str,
    text: str = "",
    voice_requirement: str = "",
    cfg_value: float = 2.0,
    inference_timesteps: int = 10,
    model_dir: str | Path | None = None,
    model_loader: Callable[[Path], Any] | None = None,
    audio_writer: Callable[[Path, Any, int], None] | None = None,
) -> dict[str, Any]:
    """Generate one character voice sample and register it as a voice asset."""
    profile = _find_character_profile(db, project_id, character_id)
    resolved_requirement = _build_voice_requirement(profile, voice_requirement)
    resolved_text = _pick_sample_text(db, project_id, profile, text)
    prompt_text = _build_voxcpm_text(resolved_text, resolved_requirement)

    job = GenerationJob(
        id=str(uuid.uuid4()),
        project_id=project_id,
        job_type="voice_generation",
        status="running",
        progress=10,
        input_json={
            "character_id": character_id,
            "text": resolved_text,
            "voice_requirement": resolved_requirement,
            "model_dir": str(Path(model_dir or DEFAULT_VOXCPM_MODEL_DIR).resolve()),
            "cfg_value": cfg_value,
            "inference_timesteps": inference_timesteps,
        },
        started_at=datetime.utcnow(),
    )
    db.add(job)
    db.commit()
    db.refresh(job)

    try:
        model_path = Path(model_dir or DEFAULT_VOXCPM_MODEL_DIR).resolve()
        if model_loader is None:
            model_status = check_voxcpm_model(model_path)
            if model_status["status"] != "ready":
                raise RuntimeError(f"VoxCPM model is incomplete: {model_status}")
            model_loader = lambda path: _load_voxcpm_model(str(path))

        writer = audio_writer or _write_wav
        model = model_loader(model_path)
        wav = model.generate(
            text=prompt_text,
            cfg_value=cfg_value,
            inference_timesteps=inference_timesteps,
        )
        sample_rate = int(getattr(getattr(model, "tts_model", None), "sample_rate", 48000))

        filename = f"voice_{_safe_filename_part(character_id)}_{uuid.uuid4().hex[:10]}.wav"
        output_path = _project_voice_dir(project_id) / filename
        writer(output_path, wav, sample_rate)

        rel_path = f"voice/{filename}"
        asset = Asset(
            id=str(uuid.uuid4()),
            project_id=project_id,
            asset_type="voice",
            owner_type="character",
            owner_id=character_id,
            file_path=rel_path,
            thumbnail_path="",
            hash=_hash_file(output_path),
            source="ai_generated",
            status="active",
            metadata_json={
                "character_name": profile.get("name", ""),
                "text": resolved_text,
                "voice_requirement": resolved_requirement,
                "prompt_text": prompt_text,
                "model_dir": str(model_path),
                "sample_rate": sample_rate,
                "cfg_value": cfg_value,
                "inference_timesteps": inference_timesteps,
                "generation_job_id": job.id,
            },
        )
        db.add(asset)

        job.status = "success"
        job.progress = 100
        job.output_json = {"asset_id": asset.id, "file_path": rel_path}
        job.finished_at = datetime.utcnow()
        db.commit()
        db.refresh(asset)
        db.refresh(job)

        return {
            "job_id": job.id,
            "asset_id": asset.id,
            "asset_type": asset.asset_type,
            "file_path": asset.file_path,
            "file_url": f"/api/files/{project_id}/{asset.file_path.replace(os.sep, '/')}",
            "voice_requirement": resolved_requirement,
            "text": resolved_text,
            "prompt_text": prompt_text,
            "status": job.status,
        }
    except Exception as exc:
        job.status = "failed"
        job.progress = 100
        job.error_message = str(exc)
        job.finished_at = datetime.utcnow()
        db.commit()
        raise
