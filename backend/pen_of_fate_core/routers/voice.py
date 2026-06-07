"""Voice generation API."""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from ..database import get_db
from ..schemas import VoiceGenerationRequest
from ..services.voice_service import (
    check_voxcpm_model,
    generate_character_voice_asset,
    get_active_character_profiles,
)

router = APIRouter(prefix="/api/projects/{project_id}/voice", tags=["voice"])


@router.get("/status")
def api_voice_status(project_id: str):
    return check_voxcpm_model()


@router.get("/profiles")
def api_voice_profiles(project_id: str, db: Session = Depends(get_db)):
    return get_active_character_profiles(db, project_id)


@router.post("/generate")
def api_generate_voice(
    project_id: str,
    body: VoiceGenerationRequest,
    db: Session = Depends(get_db),
):
    try:
        return generate_character_voice_asset(
            db,
            project_id=project_id,
            character_id=body.character_id,
            text=body.text,
            voice_requirement=body.voice_requirement,
            cfg_value=body.cfg_value,
            inference_timesteps=body.inference_timesteps,
        )
    except ValueError as exc:
        raise HTTPException(400, str(exc))
    except RuntimeError as exc:
        raise HTTPException(503, str(exc))
    except Exception as exc:
        raise HTTPException(500, str(exc))
