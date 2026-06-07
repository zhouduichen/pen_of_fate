"""候选确认与版本服务"""
import uuid
from sqlalchemy.orm import Session
from datetime import datetime, timezone
from ..models import Candidate, ContentVersion, ActiveRef, GameScript
from .asset_service import sync_asset_usages


def accept_candidate(db: Session, candidate_id: str) -> ContentVersion:
    """接受候选 → 创建 ContentVersion + 更新 ActiveRef"""
    candidate = db.query(Candidate).filter(Candidate.id == candidate_id).first()
    if not candidate:
        raise ValueError(f"Candidate {candidate_id} not found")

    candidate.status = "accepted"
    candidate.reviewed_at = datetime.now(timezone.utc)

    # 创建版本
    version = ContentVersion(
        id=str(uuid.uuid4()),
        project_id=candidate.project_id,
        entity_type=candidate.candidate_type,
        entity_id=candidate.entity_id,
        version_number=1,
        content_json=candidate.payload_json,
        created_from_candidate_id=candidate.id,
        created_reason="user_accept",
    )
    db.add(version)
    db.flush()

    # 更新/创建 ActiveRef
    existing = db.query(ActiveRef).filter(
        ActiveRef.project_id == candidate.project_id,
        ActiveRef.ref_type == candidate.candidate_type,
    ).first()

    if existing:
        existing.active_version_id = version.id
    else:
        ref = ActiveRef(
            id=str(uuid.uuid4()),
            project_id=candidate.project_id,
            ref_type=candidate.candidate_type,
            ref_key="default",
            active_version_id=version.id,
        )
        db.add(ref)

    db.commit()
    db.refresh(version)
    return version


def reject_candidate(db: Session, candidate_id: str):
    """拒绝候选"""
    candidate = db.query(Candidate).filter(Candidate.id == candidate_id).first()
    if candidate:
        candidate.status = "rejected"
        db.commit()


def get_active_content(db: Session, project_id: str, ref_type: str) -> dict | None:
    """通过 ActiveRef 获取当前生效的内容"""
    ref = db.query(ActiveRef).filter(
        ActiveRef.project_id == project_id,
        ActiveRef.ref_type == ref_type,
    ).first()
    if not ref:
        return None
    version = db.query(ContentVersion).filter(ContentVersion.id == ref.active_version_id).first()
    if not version:
        return None
    return version.content_json


def generate_gamescript(db: Session, project_id: str) -> GameScript:
    """生成 GameScript（从 active 内容合成）"""
    from ..adapters import get_text_adapter
    from ..mock_data.demo_data import mock_gamescript

    adapter = get_text_adapter(db, project_id)

    story = get_active_content(db, project_id, "story") or {}
    characters = get_active_content(db, project_id, "character") or []
    scenes = get_active_content(db, project_id, "scene") or []
    emotions = get_active_content(db, project_id, "emotion") or {}

    try:
        content = adapter.generate_gamescript(story, characters, scenes, emotions)
    except Exception:
        content = mock_gamescript()

    version = ContentVersion(
        id=str(uuid.uuid4()),
        project_id=project_id,
        entity_type="gamescript",
        entity_id="gamescript_default",
        version_number=1,
        content_json=content,
        created_reason="auto_generate",
    )
    db.add(version)
    db.flush()

    # 更新 ActiveRef
    existing = db.query(ActiveRef).filter(
        ActiveRef.project_id == project_id,
        ActiveRef.ref_type == "gamescript",
    ).first()
    if existing:
        existing.active_version_id = version.id
    else:
        ref = ActiveRef(
            id=str(uuid.uuid4()),
            project_id=project_id,
            ref_type="gamescript",
            ref_key="default",
            active_version_id=version.id,
        )
        db.add(ref)

    # 写 GameScript 表
    gs = GameScript(
        id=str(uuid.uuid4()),
        project_id=project_id,
        version_id=version.id,
        content_json=content,
    )
    db.add(gs)

    # 更新项目阶段
    from ..models import Project
    project = db.query(Project).filter(Project.id == project_id).first()
    if project:
        project.current_stage = "playtest"

    db.commit()
    db.refresh(gs)

    # 同步素材使用关系
    sync_asset_usages(db, project_id, content)

    return gs


def update_gamescript_node(db: Session, project_id: str, node_id: str, patch: dict) -> GameScript:
    """更新 GameScript 中的单个节点"""
    ref = db.query(ActiveRef).filter(
        ActiveRef.project_id == project_id,
        ActiveRef.ref_type == "gamescript",
    ).first()
    if not ref:
        raise ValueError("No active GameScript found")

    version = db.query(ContentVersion).filter(ContentVersion.id == ref.active_version_id).first()
    content = version.content_json
    for node in content.get("nodes", []):
        if node["id"] == node_id:
            node.update(patch)
            break

    # 创建新版本
    new_version = ContentVersion(
        id=str(uuid.uuid4()),
        project_id=project_id,
        entity_type="gamescript",
        entity_id="gamescript_default",
        version_number=version.version_number + 1,
        content_json=content,
        parent_version_id=version.id,
        created_reason="node_edit",
    )
    db.add(new_version)
    db.flush()

    # 更新 ActiveRef
    ref.active_version_id = new_version.id

    # 更新 GameScript 表
    gs = GameScript(
        id=str(uuid.uuid4()),
        project_id=project_id,
        version_id=new_version.id,
        content_json=content,
    )
    db.add(gs)
    db.commit()
    db.refresh(gs)

    sync_asset_usages(db, project_id, content)

    return gs
