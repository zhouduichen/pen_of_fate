"""候选与确认 API"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ..database import get_db
from ..services import accept_candidate, reject_candidate, get_active_content, generate_gamescript
from ..models import Candidate, ActiveRef, ContentVersion

router = APIRouter(prefix="/api/projects/{project_id}/candidates", tags=["candidates"])


@router.get("")
def api_list_candidates(project_id: str, candidate_type: str = "", db: Session = Depends(get_db)):
    query = db.query(Candidate).filter(Candidate.project_id == project_id)
    if candidate_type:
        query = query.filter(Candidate.candidate_type == candidate_type)
    candidates = query.order_by(Candidate.created_at.desc()).all()
    return [
        {
            "id": c.id, "candidate_type": c.candidate_type, "entity_id": c.entity_id,
            "payload_json": c.payload_json, "confidence": c.confidence,
            "summary": c.summary, "status": c.status, "created_at": c.created_at.isoformat(),
        }
        for c in candidates
    ]


@router.post("/{candidate_id}/accept")
def api_accept_candidate(candidate_id: str, db: Session = Depends(get_db)):
    try:
        version = accept_candidate(db, candidate_id)
        return {
            "version_id": version.id,
            "entity_type": version.entity_type,
            "version_number": version.version_number,
            "status": "accepted",
        }
    except ValueError as e:
        raise HTTPException(404, str(e))


@router.post("/{candidate_id}/reject")
def api_reject_candidate(candidate_id: str, db: Session = Depends(get_db)):
    reject_candidate(db, candidate_id)
    return {"status": "rejected"}


@router.get("/active-refs")
def api_get_active_refs(project_id: str, db: Session = Depends(get_db)):
    refs = db.query(ActiveRef).filter(ActiveRef.project_id == project_id).all()
    result = {}
    for r in refs:
        ver = db.query(ContentVersion).filter(ContentVersion.id == r.active_version_id).first()
        if ver:
            result[r.ref_type] = {
                "version_id": ver.id,
                "version_number": ver.version_number,
                "content": ver.content_json,
                "created_at": ver.created_at.isoformat(),
            }
    return result


@router.post("/generate-gamescript")
def api_generate_gamescript(project_id: str, db: Session = Depends(get_db)):
    gs = generate_gamescript(db, project_id)
    return {
        "game_script_id": gs.id,
        "nodes_count": len(gs.content_json.get("nodes", [])),
    }
