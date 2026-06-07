"""AI 模型配置 API"""
import uuid
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import AIConfig
from ..schemas import AIConfigCreate, AIConfigUpdate, AIConfigOut

router = APIRouter(prefix="/api/projects/{project_id}/aiconfig", tags=["ai_config"])


@router.get("", response_model=list[AIConfigOut])
def api_list_ai_configs(project_id: str, db: Session = Depends(get_db)):
    configs = db.query(AIConfig).filter(
        AIConfig.project_id == project_id,
    ).all()
    return configs


@router.post("", response_model=AIConfigOut)
def api_create_ai_config(project_id: str, body: AIConfigCreate, db: Session = Depends(get_db)):
    # 如果有其他活跃配置，先取消激活
    existing = db.query(AIConfig).filter(
        AIConfig.project_id == project_id,
        AIConfig.is_active == "active",
    ).all()
    for e in existing:
        e.is_active = "inactive"

    config = AIConfig(
        id=str(uuid.uuid4()),
        project_id=project_id,
        provider=body.provider,
        api_key=body.api_key,
        api_base=body.api_base,
        model_name=body.model_name,
        is_active="active",
    )
    db.add(config)
    db.commit()
    db.refresh(config)
    return config


@router.patch("/{config_id}", response_model=AIConfigOut)
def api_update_ai_config(project_id: str, config_id: str, body: AIConfigUpdate, db: Session = Depends(get_db)):
    config = db.query(AIConfig).filter(AIConfig.id == config_id, AIConfig.project_id == project_id).first()
    if not config:
        raise HTTPException(404, "AI config not found")

    update_data = body.model_dump(exclude_unset=True)
    for key, val in update_data.items():
        setattr(config, key, val)
    db.commit()
    db.refresh(config)
    return config


@router.delete("/{config_id}")
def api_delete_ai_config(project_id: str, config_id: str, db: Session = Depends(get_db)):
    config = db.query(AIConfig).filter(AIConfig.id == config_id, AIConfig.project_id == project_id).first()
    if not config:
        raise HTTPException(404, "AI config not found")
    db.delete(config)
    db.commit()
    return {"status": "deleted"}
