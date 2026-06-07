"""素材 API — 上传、列表、删除、使用关系"""
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import Asset, AssetUsage
from ..services.asset_service import create_asset, delete_asset
from ..schemas import AssetCreateResponse

router = APIRouter(prefix="/api/projects/{project_id}/assets", tags=["assets"])


def _build_asset_dict(a: Asset) -> dict:
    fp = a.file_path.replace("\\", "/") if a.file_path else ""
    tp = a.thumbnail_path.replace("\\", "/") if a.thumbnail_path else ""
    return {
        "id": a.id,
        "asset_type": a.asset_type,
        "owner_type": a.owner_type,
        "owner_id": a.owner_id,
        "file_path": a.file_path,
        "thumbnail_path": a.thumbnail_path,
        "file_url": f"/api/files/{a.project_id}/{fp}" if fp else "",
        "thumbnail_url": f"/api/files/{a.project_id}/{tp}" if tp else "",
        "source": a.source,
        "status": a.status,
        "metadata_json": a.metadata_json or {},
        "created_at": a.created_at.isoformat(),
    }


@router.get("")
def api_list_assets(
    project_id: str,
    asset_type: str = "",
    owner_type: str = "",
    db: Session = Depends(get_db),
):
    query = db.query(Asset).filter(Asset.project_id == project_id, Asset.status == "active")
    if asset_type:
        query = query.filter(Asset.asset_type == asset_type)
    if owner_type:
        query = query.filter(Asset.owner_type == owner_type)
    return [_build_asset_dict(a) for a in query.all()]


@router.get("/{asset_id}")
def api_get_asset(project_id: str, asset_id: str, db: Session = Depends(get_db)):
    a = db.query(Asset).filter(Asset.id == asset_id, Asset.project_id == project_id).first()
    if not a:
        raise HTTPException(404, "Asset not found")
    return _build_asset_dict(a)


@router.post("/upload", response_model=AssetCreateResponse)
async def api_upload_asset(
    project_id: str,
    file: UploadFile = File(...),
    asset_type: str = Form(...),
    owner_type: str = Form(""),
    owner_id: str = Form(""),
    db: Session = Depends(get_db),
):
    try:
        asset = create_asset(db, project_id, asset_type, file, owner_type, owner_id)
        fp = asset.file_path.replace("\\", "/") if asset.file_path else ""
        tp = asset.thumbnail_path.replace("\\", "/") if asset.thumbnail_path else ""
        return AssetCreateResponse(
            id=asset.id,
            asset_type=asset.asset_type,
            file_path=asset.file_path,
            thumbnail_path=asset.thumbnail_path or "",
            file_url=f"/api/files/{project_id}/{fp}",
            thumbnail_url=f"/api/files/{project_id}/{tp}" if tp else "",
            source=asset.source,
            status=asset.status,
            created_at=asset.created_at,
        )
    except ValueError as e:
        raise HTTPException(400, str(e))


@router.delete("/{asset_id}")
def api_delete_asset(project_id: str, asset_id: str, db: Session = Depends(get_db)):
    try:
        delete_asset(db, asset_id)
        return {"status": "deleted"}
    except RuntimeError as e:
        raise HTTPException(409, str(e))
    except ValueError as e:
        raise HTTPException(404, str(e))


@router.get("/{asset_id}/usages")
def api_get_asset_usages(project_id: str, asset_id: str, db: Session = Depends(get_db)):
    usages = db.query(AssetUsage).filter(AssetUsage.asset_id == asset_id).all()
    return [
        {
            "id": u.id,
            "asset_id": u.asset_id,
            "used_by_entity_type": u.used_by_entity_type,
            "used_by_entity_id": u.used_by_entity_id,
            "usage_type": u.usage_type,
            "created_at": u.created_at.isoformat(),
        }
        for u in usages
    ]
