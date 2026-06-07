"""导出 API — Web 包 & Ren'Py"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ..database import get_db
from ..services import export_web
from ..services.renpy_service import export_renpy

router = APIRouter(prefix="/api/projects/{project_id}/export", tags=["export"])


@router.post("/web")
def api_export_web(project_id: str, db: Session = Depends(get_db)):
    try:
        result = export_web(db, project_id)
        return {"status": "success", "export": result}
    except ValueError as e:
        raise HTTPException(400, str(e))
    except Exception as e:
        raise HTTPException(500, str(e))


@router.post("/renpy")
def api_export_renpy(project_id: str, db: Session = Depends(get_db)):
    try:
        result = export_renpy(db, project_id)
        return {"status": "success", "export": result}
    except ValueError as e:
        raise HTTPException(400, str(e))
    except Exception as e:
        raise HTTPException(500, str(e))
