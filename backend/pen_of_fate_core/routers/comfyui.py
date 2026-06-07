"""ComfyUI automation API."""
from __future__ import annotations

import os
import re
import uuid
from datetime import datetime
from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from ..adapters.comfyui_adapter import (
    DEFAULT_NEGATIVE_PROMPT,
    ComfyUIClient,
    ComfyUIConfig,
    ComfyUIError,
    build_api_prompt_from_workflow,
    compose_character_prompt,
    extract_output_images,
    find_lora_file,
    get_comfyui_config,
    load_workflow,
    patch_api_prompt,
)
from ..database import get_db
from ..models import Asset, GenerationJob
from ..schemas import ComfyUIImageGenerateRequest, ComfyUILoraTrainRequest
from ..comfyui_manager import get_manager as get_comfyui_manager
from ..services.asset_service import get_project_asset_dir, register_generated_asset
from ..services.candidate_service import get_active_content


router = APIRouter(prefix="/api/projects/{project_id}/comfyui", tags=["comfyui"])


@router.get("/status")
def api_comfyui_status(project_id: str):
    config = get_comfyui_config()
    client = ComfyUIClient(config.base_url, timeout_seconds=config.timeout_seconds)
    mgr = get_comfyui_manager()
    return {
        "project_id": project_id,
        "base_url": config.base_url,
        "root_dir": str(config.root_dir),
        "root_exists": config.root_dir.is_dir(),
        "workflow_path": str(config.workflow_path),
        "workflow_exists": config.workflow_path.is_file(),
        "lora_dir": str(config.root_dir / "models" / "loras"),
        "lora_dir_exists": (config.root_dir / "models" / "loras").is_dir(),
        "server": client.health(),
        "auto_start": {
            "attempted": mgr.was_started_by_us,
            "running": mgr.is_running,
        },
    }


@router.post("/retry")
def api_comfyui_retry(project_id: str):
    """手动重试启动 ComfyUI 并返回最新状态。"""
    mgr = get_comfyui_manager()
    result = mgr.ensure_running()
    config = get_comfyui_config()
    client = ComfyUIClient(config.base_url, timeout_seconds=config.timeout_seconds)
    return {
        "project_id": project_id,
        "result": result,
        "server": client.health(),
    }


@router.post("/generate-image")
def api_generate_image(
    project_id: str,
    body: ComfyUIImageGenerateRequest,
    db: Session = Depends(get_db),
):
    config = get_comfyui_config()
    workflow_path = _resolve_workflow_path(config, body.workflow_path)
    job = _create_job(
        db,
        project_id,
        "comfyui_image_generation",
        {
            "reference_asset_id": body.reference_asset_id,
            "character_id": body.character_id,
            "outfit_request": body.outfit_request,
            "extra_prompt": body.extra_prompt,
            "asset_type": body.asset_type,
            "workflow_path": str(workflow_path),
            "lora_name": body.lora_name,
        },
    )

    try:
        client = ComfyUIClient(config.base_url, timeout_seconds=config.timeout_seconds)
        reference_asset = _get_reference_asset(db, project_id, body.reference_asset_id) if body.reference_asset_id else None
        comfyui_image_name = ""
        if reference_asset:
            upload = client.upload_image(_asset_abs_path(reference_asset))
            comfyui_image_name = upload.get("name", "")

        story = get_active_content(db, project_id, "story") or {}
        characters = get_active_content(db, project_id, "character") or []
        positive_prompt = compose_character_prompt(
            story=story,
            characters=characters,
            character_id=body.character_id,
            outfit_request=body.outfit_request,
            extra_prompt=body.extra_prompt,
        )
        negative_prompt = body.negative_prompt or DEFAULT_NEGATIVE_PROMPT

        api_prompt = build_api_prompt_from_workflow(load_workflow(workflow_path))
        output_prefix = f"pen_of_fate/{_safe_prefix(project_id)}_{_safe_prefix(body.character_id or body.asset_type)}_{job.id[:8]}"
        patch_api_prompt(
            api_prompt,
            positive_prompt=positive_prompt,
            negative_prompt=negative_prompt,
            load_image_name=comfyui_image_name,
            output_prefix=output_prefix,
            lora_name=body.lora_name,
            node_overrides=body.node_overrides,
        )

        prompt_id = client.queue_prompt(api_prompt)
        history = client.wait_for_history(prompt_id, timeout_seconds=body.wait_timeout_seconds)
        output_images = extract_output_images(history)
        if not output_images:
            raise ComfyUIError("ComfyUI finished but did not produce an image")

        first_image = output_images[0]
        temp_output = _temp_output_path(project_id, job.id, first_image["filename"])
        client.download_output_image(first_image, temp_output)

        owner_id = body.owner_id or body.character_id
        generated_asset = register_generated_asset(
            db,
            project_id,
            body.asset_type,
            str(temp_output),
            owner_type=body.owner_type,
            owner_id=owner_id,
            source="ai_generated",
            metadata={
                "positive_prompt": positive_prompt,
                "negative_prompt": negative_prompt,
                "reference_asset_id": body.reference_asset_id,
                "character_id": body.character_id,
                "lora_name": body.lora_name,
                "comfyui_prompt_id": prompt_id,
                "comfyui_output": first_image,
                "workflow_path": str(workflow_path),
            },
        )

        _finish_job(db, job, {
            "asset_id": generated_asset.id,
            "prompt_id": prompt_id,
            "output_images": output_images,
            "positive_prompt": positive_prompt,
        })
        return {"job": _job_dict(job), "asset": _asset_dict(generated_asset)}
    except HTTPException:
        raise
    except Exception as exc:
        _fail_job(db, job, str(exc))
        raise HTTPException(502, f"ComfyUI generation failed: {exc}")


@router.post("/train-lora")
def api_train_lora(
    project_id: str,
    body: ComfyUILoraTrainRequest,
    db: Session = Depends(get_db),
):
    reference_asset = _get_reference_asset(db, project_id, body.reference_asset_id)
    config = get_comfyui_config()
    configured_training_workflow = body.workflow_path or os.environ.get("COMFYUI_LORA_WORKFLOW_PATH", "")
    job = _create_job(
        db,
        project_id,
        "comfyui_lora_training",
        {
            "reference_asset_id": body.reference_asset_id,
            "character_id": body.character_id,
            "trigger_word": body.trigger_word,
            "lora_name": body.lora_name,
            "workflow_path": configured_training_workflow,
        },
    )

    try:
        if configured_training_workflow:
            profile = _run_training_workflow(db, project_id, body, config, configured_training_workflow)
        else:
            profile = {
                "mode": "reference_adapter",
                "reference_asset_id": body.reference_asset_id,
                "character_id": body.character_id,
                "trigger_word": body.trigger_word,
                "lora_name": body.lora_name or f"{body.character_id or reference_asset.id}_reference",
                "workflow_path": str(config.workflow_path),
                "message": "No LoRA training workflow is configured; this reference image will be used through LoadImage/IPAdapter.",
            }

        metadata = dict(reference_asset.metadata_json or {})
        metadata["comfyui_profile"] = profile
        reference_asset.metadata_json = metadata
        db.commit()
        db.refresh(reference_asset)

        _finish_job(db, job, {"profile": profile})
        return {"job": _job_dict(job), "profile": profile, "reference_asset": _asset_dict(reference_asset)}
    except Exception as exc:
        _fail_job(db, job, str(exc))
        raise HTTPException(502, f"ComfyUI LoRA training failed: {exc}")


def _run_training_workflow(
    db: Session,
    project_id: str,
    body: ComfyUILoraTrainRequest,
    config: ComfyUIConfig,
    workflow_path: str,
) -> dict:
    workflow = Path(workflow_path).resolve()
    client = ComfyUIClient(config.base_url, timeout_seconds=config.timeout_seconds)
    reference_asset = _get_reference_asset(db, project_id, body.reference_asset_id)
    upload = client.upload_image(_asset_abs_path(reference_asset))
    load_image_name = upload.get("name", "")
    caption = body.trigger_word or body.character_id or "visual novel character"

    api_prompt = build_api_prompt_from_workflow(load_workflow(workflow))
    patch_api_prompt(
        api_prompt,
        positive_prompt=caption,
        load_image_name=load_image_name,
        output_prefix=_safe_prefix(body.lora_name or body.character_id or reference_asset.id),
        lora_name=body.lora_name,
        node_overrides=body.node_overrides,
    )
    _patch_training_inputs(api_prompt, body.lora_name, body.trigger_word, caption, load_image_name)

    started_at = datetime.utcnow()
    prompt_id = client.queue_prompt(api_prompt)
    client.wait_for_history(prompt_id, timeout_seconds=body.wait_timeout_seconds)
    lora_file = find_lora_file(config.root_dir, body.lora_name)
    return {
        "mode": "trained_lora" if lora_file else "training_workflow_completed",
        "reference_asset_id": body.reference_asset_id,
        "character_id": body.character_id,
        "trigger_word": body.trigger_word,
        "lora_name": body.lora_name,
        "lora_file": str(lora_file) if lora_file else "",
        "workflow_path": str(workflow),
        "comfyui_prompt_id": prompt_id,
        "started_at": started_at.isoformat(),
    }


def _patch_training_inputs(
    api_prompt: dict,
    lora_name: str,
    trigger_word: str,
    caption: str,
    load_image_name: str,
) -> None:
    for node in api_prompt.values():
        inputs = node.setdefault("inputs", {})
        node_class = str(node.get("class_type", "")).lower()
        for key in ("image", "input_image", "reference_image", "dataset_image"):
            if key in inputs:
                inputs[key] = load_image_name
        for key in ("trigger_word", "trigger", "class_token", "instance_token"):
            if key in inputs and trigger_word:
                inputs[key] = trigger_word
        for key in ("caption", "instance_prompt", "prompt", "text"):
            if key in inputs:
                inputs[key] = caption
        if "lora" in node_class:
            for key in ("lora_name", "output_name", "save_name", "name"):
                if key in inputs and lora_name:
                    inputs[key] = lora_name


def _create_job(db: Session, project_id: str, job_type: str, input_json: dict) -> GenerationJob:
    job = GenerationJob(
        id=str(uuid.uuid4()),
        project_id=project_id,
        job_type=job_type,
        status="running",
        progress=5,
        input_json=input_json,
        started_at=datetime.utcnow(),
    )
    db.add(job)
    db.commit()
    db.refresh(job)
    return job


def _finish_job(db: Session, job: GenerationJob, output_json: dict) -> None:
    job.status = "success"
    job.progress = 100
    job.output_json = output_json
    job.finished_at = datetime.utcnow()
    db.commit()
    db.refresh(job)


def _fail_job(db: Session, job: GenerationJob, error_message: str) -> None:
    job.status = "failed"
    job.progress = 100
    job.error_message = error_message
    job.finished_at = datetime.utcnow()
    db.commit()


def _get_reference_asset(db: Session, project_id: str, asset_id: str) -> Asset:
    asset = db.query(Asset).filter(
        Asset.project_id == project_id,
        Asset.id == asset_id,
        Asset.status == "active",
    ).first()
    if not asset:
        raise HTTPException(404, "Reference asset not found")
    if asset.asset_type not in ("character_sprite", "background", "reference"):
        raise HTTPException(400, "Reference asset must be an image asset")
    return asset


def _asset_abs_path(asset: Asset) -> str:
    asset_dir = Path(get_project_asset_dir(asset.project_id)).resolve()
    full_path = (asset_dir / asset.file_path).resolve()
    if not str(full_path).startswith(str(asset_dir)):
        raise HTTPException(403, "Asset path is outside project assets")
    if not full_path.is_file():
        raise HTTPException(404, "Reference asset file not found")
    return str(full_path)


def _resolve_workflow_path(config: ComfyUIConfig, request_path: str) -> Path:
    path = Path(request_path).resolve() if request_path else config.workflow_path
    if not path.is_file():
        raise HTTPException(400, f"ComfyUI workflow not found: {path}")
    return path


def _temp_output_path(project_id: str, job_id: str, filename: str) -> Path:
    ext = Path(filename).suffix or ".png"
    temp_dir = Path(get_project_asset_dir(project_id)) / "_comfyui_tmp"
    temp_dir.mkdir(parents=True, exist_ok=True)
    return temp_dir / f"{job_id}{ext}"


def _safe_prefix(value: str) -> str:
    cleaned = re.sub(r"[^a-zA-Z0-9_-]+", "_", value or "asset").strip("_")
    return cleaned[:80] or "asset"


def _asset_dict(asset: Asset) -> dict:
    fp = asset.file_path.replace("\\", "/") if asset.file_path else ""
    tp = asset.thumbnail_path.replace("\\", "/") if asset.thumbnail_path else ""
    return {
        "id": asset.id,
        "asset_type": asset.asset_type,
        "owner_type": asset.owner_type,
        "owner_id": asset.owner_id,
        "file_path": asset.file_path,
        "thumbnail_path": asset.thumbnail_path,
        "file_url": f"/api/files/{asset.project_id}/{fp}" if fp else "",
        "thumbnail_url": f"/api/files/{asset.project_id}/{tp}" if tp else "",
        "source": asset.source,
        "status": asset.status,
        "metadata_json": asset.metadata_json or {},
        "created_at": asset.created_at.isoformat(),
    }


def _job_dict(job: GenerationJob) -> dict:
    return {
        "id": job.id,
        "job_type": job.job_type,
        "status": job.status,
        "progress": job.progress,
        "input_json": job.input_json,
        "output_json": job.output_json,
        "error_message": job.error_message,
        "created_at": job.created_at.isoformat(),
        "started_at": job.started_at.isoformat() if job.started_at else None,
        "finished_at": job.finished_at.isoformat() if job.finished_at else None,
    }
