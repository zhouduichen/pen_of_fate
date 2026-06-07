"""Pen of Fate — 核心数据模型 (MVP 10表)"""

import datetime
from sqlalchemy import Column, String, Text, Integer, Float, DateTime, ForeignKey, JSON
from sqlalchemy.orm import relationship
from .database import Base


def _utcnow():
    return datetime.datetime.utcnow()


class Project(Base):
    __tablename__ = "projects"

    id = Column(String(36), primary_key=True)
    name = Column(String(200), nullable=False)
    description = Column(Text, default="")
    status = Column(String(50), default="draft")  # draft / analyzing / waiting_review / generating / previewing / exported
    current_stage = Column(String(50), default="import")
    settings_json = Column(JSON, default=dict)
    created_at = Column(DateTime, default=_utcnow)
    updated_at = Column(DateTime, default=_utcnow, onupdate=_utcnow)


class SourceDocument(Base):
    __tablename__ = "source_documents"

    id = Column(String(36), primary_key=True)
    project_id = Column(String(36), ForeignKey("projects.id"), nullable=False)
    title = Column(String(200), default="")
    file_type = Column(String(20), default="txt")  # txt / md / paste
    raw_text_hash = Column(String(64), default="")
    raw_text = Column(Text, default="")
    segment_json = Column(JSON, default=list)
    created_at = Column(DateTime, default=_utcnow)

    project = relationship("Project", backref="source_documents")


class Candidate(Base):
    """AI 候选内容 — AI 结果先进入此表，用户确认后才成为正式版本"""
    __tablename__ = "candidates"

    id = Column(String(36), primary_key=True)
    project_id = Column(String(36), ForeignKey("projects.id"), nullable=False)
    candidate_type = Column(String(50), nullable=False)  # story / character / scene / emotion / gamescript
    entity_id = Column(String(36), default="")
    payload_json = Column(JSON, default=dict)
    confidence = Column(Float, default=0.0)
    summary = Column(String(500), default="")
    status = Column(String(20), default="pending")  # pending / accepted / rejected / edited
    source_job_id = Column(String(36), default="")
    created_at = Column(DateTime, default=_utcnow)
    reviewed_at = Column(DateTime, nullable=True)

    project = relationship("Project", backref="candidates")


class ContentVersion(Base):
    """用户确认后的正式内容版本"""
    __tablename__ = "content_versions"

    id = Column(String(36), primary_key=True)
    project_id = Column(String(36), ForeignKey("projects.id"), nullable=False)
    entity_type = Column(String(50), nullable=False)  # story_bible / character_bible / scene_bible / emotion_bible / gamescript
    entity_id = Column(String(36), default="")
    version_number = Column(Integer, default=1)
    content_json = Column(JSON, default=dict)
    parent_version_id = Column(String(36), nullable=True)
    created_from_candidate_id = Column(String(36), nullable=True)
    created_reason = Column(String(100), default="user_confirm")
    created_at = Column(DateTime, default=_utcnow)

    project = relationship("Project", backref="content_versions")


class ActiveRef(Base):
    """当前生效版本指针"""
    __tablename__ = "active_refs"

    id = Column(String(36), primary_key=True)
    project_id = Column(String(36), ForeignKey("projects.id"), nullable=False)
    ref_type = Column(String(50), nullable=False)  # story_bible / character_bible / etc.
    ref_key = Column(String(100), default="default")
    active_version_id = Column(String(36), nullable=False)
    updated_at = Column(DateTime, default=_utcnow)

    project = relationship("Project", backref="active_refs")


class Asset(Base):
    """统一素材库"""
    __tablename__ = "assets"

    id = Column(String(36), primary_key=True)
    project_id = Column(String(36), ForeignKey("projects.id"), nullable=False)
    asset_type = Column(String(50), nullable=False)  # character_sprite / background / bgm / voice / reference
    owner_type = Column(String(50), default="")  # character / scene
    owner_id = Column(String(36), default="")
    file_path = Column(String(500), default="")
    thumbnail_path = Column(String(500), default="")
    hash = Column(String(64), default="")
    source = Column(String(50), default="mock")  # mock / upload / ai_generated / built_in
    status = Column(String(20), default="active")  # active / archived
    metadata_json = Column(JSON, default=dict)
    created_at = Column(DateTime, default=_utcnow)

    project = relationship("Project", backref="assets")


class AssetUsage(Base):
    """素材使用关系"""
    __tablename__ = "asset_usages"

    id = Column(String(36), primary_key=True)
    asset_id = Column(String(36), ForeignKey("assets.id"), nullable=False)
    used_by_entity_type = Column(String(50), nullable=False)  # gamescript_node / character
    used_by_entity_id = Column(String(36), nullable=False)
    usage_type = Column(String(50), default="reference")
    created_at = Column(DateTime, default=_utcnow)

    asset = relationship("Asset", backref="usages")


class GameScript(Base):
    """游戏剧本版本"""
    __tablename__ = "game_scripts"

    id = Column(String(36), primary_key=True)
    project_id = Column(String(36), ForeignKey("projects.id"), nullable=False)
    version_id = Column(String(36), nullable=False)
    content_json = Column(JSON, default=dict)
    created_at = Column(DateTime, default=_utcnow)

    project = relationship("Project", backref="game_scripts")


class GenerationJob(Base):
    """异步生成任务"""
    __tablename__ = "generation_jobs"

    id = Column(String(36), primary_key=True)
    project_id = Column(String(36), ForeignKey("projects.id"), nullable=False)
    job_type = Column(String(50), nullable=False)
    status = Column(String(20), default="pending")  # pending / running / success / failed / cancelled
    progress = Column(Integer, default=0)
    input_json = Column(JSON, default=dict)
    output_json = Column(JSON, default=dict)
    error_message = Column(Text, default="")
    created_at = Column(DateTime, default=_utcnow)
    started_at = Column(DateTime, nullable=True)
    finished_at = Column(DateTime, nullable=True)

    project = relationship("Project", backref="generation_jobs")


class ProjectSnapshot(Base):
    """项目级快照（用于整体回退）"""
    __tablename__ = "project_snapshots"

    id = Column(String(36), primary_key=True)
    project_id = Column(String(36), ForeignKey("projects.id"), nullable=False)
    name = Column(String(200), default="")
    stage = Column(String(50), default="")
    snapshot_json = Column(JSON, default=dict)
    created_reason = Column(String(100), default="manual")
    created_at = Column(DateTime, default=_utcnow)

    project = relationship("Project", backref="snapshots")


class AIConfig(Base):
    """AI 模型配置"""
    __tablename__ = "ai_configs"

    id = Column(String(36), primary_key=True)
    project_id = Column(String(36), ForeignKey("projects.id"), nullable=False)
    provider = Column(String(50), nullable=False, default="openai")  # openai / anthropic / custom
    api_key = Column(String(500), default="")
    api_base = Column(String(500), default="")
    model_name = Column(String(100), default="")
    is_active = Column(String(20), default="active")
    created_at = Column(DateTime, default=_utcnow)
    updated_at = Column(DateTime, default=_utcnow, onupdate=_utcnow)

    project = relationship("Project", backref="ai_configs")
