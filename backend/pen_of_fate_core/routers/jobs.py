"""Generation job API."""
from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import GenerationJob

router = APIRouter(prefix="/api/projects/{project_id}/jobs", tags=["jobs"])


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


def _get_job_or_404(db: Session, project_id: str, job_id: str) -> GenerationJob:
    job = db.query(GenerationJob).filter(
        GenerationJob.project_id == project_id,
        GenerationJob.id == job_id,
    ).first()
    if not job:
        raise HTTPException(404, "Job not found")
    return job


@router.get("")
def api_list_jobs(project_id: str, db: Session = Depends(get_db)):
    jobs = db.query(GenerationJob).filter(
        GenerationJob.project_id == project_id,
    ).order_by(GenerationJob.created_at.desc()).all()
    return [_job_dict(job) for job in jobs]


@router.get("/{job_id}")
def api_get_job(project_id: str, job_id: str, db: Session = Depends(get_db)):
    return _job_dict(_get_job_or_404(db, project_id, job_id))


@router.post("/{job_id}/cancel")
def api_cancel_job(project_id: str, job_id: str, db: Session = Depends(get_db)):
    job = _get_job_or_404(db, project_id, job_id)
    if job.status in ("success", "failed"):
        raise HTTPException(409, f"Cannot cancel job in status '{job.status}'")
    job.status = "cancelled"
    job.finished_at = datetime.utcnow()
    db.commit()
    db.refresh(job)
    return _job_dict(job)


@router.post("/{job_id}/retry")
def api_retry_job(project_id: str, job_id: str, db: Session = Depends(get_db)):
    job = _get_job_or_404(db, project_id, job_id)
    if job.status not in ("failed", "cancelled"):
        raise HTTPException(409, f"Cannot retry job in status '{job.status}'")
    job.status = "pending"
    job.progress = 0
    job.error_message = ""
    job.started_at = None
    job.finished_at = None
    db.commit()
    db.refresh(job)
    return _job_dict(job)
