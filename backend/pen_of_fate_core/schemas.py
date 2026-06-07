from pydantic import BaseModel
from typing import Optional, Any
from datetime import datetime


class ProjectCreate(BaseModel):
    name: str
    description: str = ""


class ProjectOut(BaseModel):
    id: str
    name: str
    description: str
    status: str
    current_stage: str
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class SourceImportBody(BaseModel):
    text: str
    title: str = ""


class CandidateOut(BaseModel):
    id: str
    candidate_type: str
    entity_id: str
    payload_json: Any
    confidence: float
    summary: str
    status: str
    created_at: datetime

    class Config:
        from_attributes = True


class CandidateReview(BaseModel):
    candidate_id: str
    action: str  # accept / reject / edit
    edited_payload: Optional[Any] = None


class VersionOut(BaseModel):
    id: str
    entity_type: str
    entity_id: str
    version_number: int
    content_json: Any
    created_reason: str
    created_at: datetime

    class Config:
        from_attributes = True


class AssetOut(BaseModel):
    id: str
    asset_type: str
    owner_type: str
    owner_id: str
    file_path: str
    thumbnail_path: str
    status: str
    created_at: datetime

    class Config:
        from_attributes = True


class GameScriptOut(BaseModel):
    id: str
    content_json: Any
    created_at: datetime

    class Config:
        from_attributes = True


class GameScriptNodeUpdate(BaseModel):
    project_id: str
    node_id: str
    patch: dict


class SnapshotCreateBody(BaseModel):
    name: str = ""


class NodePatchBody(BaseModel):
    lines: Optional[list] = None
    choices: Optional[list] = None


class AssetCreateResponse(BaseModel):
    id: str
    asset_type: str
    file_path: str
    thumbnail_path: str
    file_url: str
    thumbnail_url: str
    source: str
    status: str
    created_at: datetime


class ExportRequest(BaseModel):
    project_id: str
    format: str = "web"  # web / renpy


class AIConfigCreate(BaseModel):
    model_config = {"protected_namespaces": ()}
    provider: str = "openai"
    api_key: str = ""
    api_base: str = ""
    model_name: str = ""


class AIConfigUpdate(BaseModel):
    model_config = {"protected_namespaces": ()}
    provider: Optional[str] = None
    api_key: Optional[str] = None
    api_base: Optional[str] = None
    model_name: Optional[str] = None


class AIConfigOut(BaseModel):
    model_config = {"protected_namespaces": (), "from_attributes": True}
    id: str
    provider: str
    api_base: str
    model_name: str
    is_active: str
    created_at: datetime
