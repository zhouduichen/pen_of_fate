"""快照与导出 API"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ..schemas import SnapshotCreateBody
from ..database import get_db
from ..services import create_snapshot, restore_snapshot
from ..models import ProjectSnapshot

router = APIRouter(prefix="/api/projects/{project_id}", tags=["snapshots"])


@router.post("/snapshots")
def api_create_snapshot(project_id: str, body: SnapshotCreateBody, db: Session = Depends(get_db)):
    snap = create_snapshot(db, project_id, body.name)
    return {"snapshot_id": snap.id, "name": snap.name, "created_at": snap.created_at.isoformat()}


@router.get("/snapshots")
def api_list_snapshots(project_id: str, db: Session = Depends(get_db)):
    snaps = db.query(ProjectSnapshot).filter(ProjectSnapshot.project_id == project_id).order_by(ProjectSnapshot.created_at.desc()).all()
    return [
        {"id": s.id, "name": s.name, "stage": s.stage, "created_reason": s.created_reason, "created_at": s.created_at.isoformat()}
        for s in snaps
    ]


@router.post("/snapshots/{snapshot_id}/restore")
def api_restore_snapshot(snapshot_id: str, db: Session = Depends(get_db)):
    try:
        snap = restore_snapshot(db, snapshot_id)
        return {"snapshot_id": snap.id, "status": "restored"}
    except ValueError as e:
        raise HTTPException(404, str(e))
