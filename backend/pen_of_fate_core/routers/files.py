"""文件服务 — 安全地提供项目素材文件"""
import os
from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse
from ..paths import PROJECTS_DIR

router = APIRouter(prefix="/api/files", tags=["files"])

ASSETS_BASE = str(PROJECTS_DIR)

# 安全字符校验：只允许字母、数字、下划线、连字符、斜杠、点
SAFE_CHARS = set("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_-./")


@router.get("/{project_id}/{file_path:path}")
async def serve_asset_file(project_id: str, file_path: str):
    # 安全校验：防止路径遍历
    if not all(c in SAFE_CHARS for c in file_path):
        raise HTTPException(400, "Invalid file path")
    if ".." in file_path:
        raise HTTPException(400, "Path traversal detected")

    full_path = os.path.normpath(os.path.join(ASSETS_BASE, project_id, "assets", file_path))

    if not full_path.startswith(os.path.normpath(ASSETS_BASE)):
        raise HTTPException(403, "Access denied")

    if not os.path.isfile(full_path):
        raise HTTPException(404, "File not found")

    return FileResponse(full_path)
