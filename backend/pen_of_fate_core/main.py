"""Pen of Fate — FastAPI 主入口"""

import os
import time
import logging
import uvicorn
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from .database import engine, Base
from .routers import projects, candidates, assets, gamescript, snapshots, jobs, files, aiconfig, export, voice, comfyui
from .services import create_project, seed_built_in_bgms
from .mock_data.demo_data import PROJECT_ID, MOCK_ASSETS
from .models import Asset, Project
from .logging_config import setup_logging
from .comfyui_manager import get_manager as get_comfyui_manager

logger = logging.getLogger("pen_of_fate")


@asynccontextmanager
async def lifespan(app: FastAPI):
    setup_logging()
    logger.info("app_start", extra={"version": "0.1.0"})
    Base.metadata.create_all(bind=engine)

    # Skip demo data in test mode
    if os.environ.get("PEN_OF_FATE_TEST"):
        logger.info("test_mode_skipping_demo")
        yield
        return

    from .database import SessionLocal
    db = SessionLocal()
    try:
        existing = db.query(Project).filter(Project.id == PROJECT_ID).first()
        if not existing:
            logger.info("creating_demo_project", extra={"project_id": PROJECT_ID})
            p = create_project(db, "夏日约定的旋律", "一段关于重逢的校园恋爱故事")
            p.id = PROJECT_ID
            p.current_stage = "import"
            db.flush()

            for asset_id, info in MOCK_ASSETS.items():
                asset = Asset(
                    id=asset_id,
                    project_id=PROJECT_ID,
                    asset_type=info["asset_type"],
                    owner_type=info["owner_type"],
                    owner_id=info["owner_id"],
                    file_path=f"mock/{asset_id}.png",
                    source="mock",
                    status="active",
                )
                db.add(asset)
            db.commit()
            logger.info("demo_project_created")

        # 为所有项目生成内置 BGM 条目
        all_projects = db.query(Project).all()
        for proj in all_projects:
            seed_built_in_bgms(db, proj.id)
        logger.info("startup_complete")
    finally:
        db.close()

    # 自动启动 ComfyUI
    comfyui_mgr = get_comfyui_manager()
    comfyui_status = comfyui_mgr.ensure_running()
    logger.info("comfyui_auto_start", extra={"status": comfyui_status})

    yield

    logger.info("shutdown")
    comfyui_mgr.shutdown()


app = FastAPI(title="Pen of Fate API", version="0.1.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "tauri://localhost",
        "http://tauri.localhost",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 注册路由
app.include_router(projects.router)
app.include_router(candidates.router)
app.include_router(assets.router)
app.include_router(gamescript.router)
app.include_router(snapshots.router)
app.include_router(jobs.router)
app.include_router(files.router)
app.include_router(aiconfig.router)
app.include_router(export.router)
app.include_router(voice.router)
app.include_router(comfyui.router)

# Token 验证（桌面模式）
BACKEND_TOKEN = os.environ.get("BACKEND_TOKEN", "")

@app.middleware("http")
async def log_middleware(request: Request, call_next):
    start = time.time()
    response = await call_next(request)
    duration = time.time() - start
    logger.info(
        "request",
        extra={
            "method": request.method,
            "path": request.url.path,
            "status": response.status_code,
            "duration_ms": round(duration * 1000, 2),
        },
    )
    return response


@app.middleware("http")
async def token_auth_middleware(request: Request, call_next):
    if BACKEND_TOKEN:
        # 健康检查端点不需要 token
        if request.url.path != "/api/health":
            auth = request.headers.get("Authorization", "")
            if auth != f"Bearer {BACKEND_TOKEN}":
                return JSONResponse(status_code=401, content={"detail": "Unauthorized"})
    response = await call_next(request)
    return response


@app.get("/api/health")
def health():
    return {"status": "ok", "app": "Pen of Fate", "version": "0.1.0"}


if __name__ == "__main__":
    uvicorn.run("pen_of_fate_core.main:app", host="127.0.0.1", port=8000, reload=True)
