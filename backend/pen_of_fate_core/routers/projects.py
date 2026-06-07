"""项目 API"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ..schemas import SourceImportBody, ProjectCreate
from ..database import get_db
from ..services import create_project, import_source, create_analysis_job, create_mock_candidates
from ..models import Project, SourceDocument

router = APIRouter(prefix="/api/projects", tags=["projects"])


@router.post("")
def api_create_project(body: ProjectCreate, db: Session = Depends(get_db)):
    """创建项目"""
    p = create_project(db, body.name, body.description)
    return {"id": p.id, "name": p.name, "status": p.status, "current_stage": p.current_stage}


@router.get("")
def api_list_projects(db: Session = Depends(get_db)):
    projects = db.query(Project).order_by(Project.updated_at.desc()).all()
    return [
        {"id": p.id, "name": p.name, "status": p.status, "current_stage": p.current_stage, "created_at": p.created_at.isoformat()}
        for p in projects
    ]


@router.get("/{project_id}")
def api_get_project(project_id: str, db: Session = Depends(get_db)):
    p = db.query(Project).filter(Project.id == project_id).first()
    if not p:
        raise HTTPException(404, "Project not found")
    return {
        "id": p.id, "name": p.name, "description": p.description,
        "status": p.status, "current_stage": p.current_stage,
        "created_at": p.created_at.isoformat(), "updated_at": p.updated_at.isoformat(),
    }


@router.post("/{project_id}/source")
def api_import_source(project_id: str, body: SourceImportBody, db: Session = Depends(get_db)):
    """导入文本"""
    doc = import_source(db, project_id, body.text, body.title)

    job = create_analysis_job(db, project_id)
    candidates = create_mock_candidates(db, project_id, job.id)

    return {
        "source_document": {"id": doc.id, "title": doc.title},
        "analysis_job": {"id": job.id, "status": job.status},
        "candidates_count": len(candidates),
    }


@router.get("/{project_id}/source")
def api_get_source(project_id: str, db: Session = Depends(get_db)):
    docs = db.query(SourceDocument).filter(SourceDocument.project_id == project_id).all()
    return [{"id": d.id, "title": d.title, "file_type": d.file_type, "raw_text": d.raw_text[:200], "created_at": d.created_at.isoformat()} for d in docs]
