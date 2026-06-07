"""项目与源文档服务"""
import uuid
from sqlalchemy.orm import Session
from ..models import Project, SourceDocument, GenerationJob, Candidate


def create_project(db: Session, name: str, description: str = "") -> Project:
    project = Project(
        id=str(uuid.uuid4()),
        name=name,
        description=description,
        status="draft",
        current_stage="import",
    )
    db.add(project)
    db.commit()
    db.refresh(project)
    return project


def import_source(db: Session, project_id: str, text: str, title: str = "") -> SourceDocument:
    import hashlib
    doc = SourceDocument(
        id=str(uuid.uuid4()),
        project_id=project_id,
        title=title or "未命名作品",
        file_type="paste",
        raw_text=text,
        raw_text_hash=hashlib.sha256(text.encode("utf-8")).hexdigest()[:16],
    )
    db.add(doc)

    # 更新项目状态
    project = db.query(Project).filter(Project.id == project_id).first()
    if project:
        project.status = "analyzing"
        project.current_stage = "confirm"

    db.commit()
    db.refresh(doc)
    return doc


def create_analysis_job(db: Session, project_id: str) -> GenerationJob:
    job = GenerationJob(
        id=str(uuid.uuid4()),
        project_id=project_id,
        job_type="text_analysis",
        status="running",
        progress=0,
        input_json={"source": "mock"},
    )
    db.add(job)
    db.commit()
    db.refresh(job)
    return job


def create_mock_candidates(db: Session, project_id: str, job_id: str) -> list[Candidate]:
    """使用 AI 适配器生成候选数据（根据配置使用真实 AI 或 mock）"""
    from ..adapters import get_text_adapter

    adapter = get_text_adapter(db, project_id)

    # 获取源文本
    doc = db.query(SourceDocument).filter(
        SourceDocument.project_id == project_id,
    ).order_by(SourceDocument.created_at.desc()).first()
    text = doc.raw_text if doc else ""

    candidates_data = []
    try:
        story_result = adapter.generate_story_candidates(text)
        if story_result:
            r = story_result[0]
            candidates_data.append(("story", "story_bible_default", r["content"], r.get("confidence", 0.8)))
    except Exception as e:
        candidates_data.append(("story", "story_bible_default", {"title": "未命名", "error": str(e)}, 0.0))

    try:
        char_result = adapter.generate_character_candidates(text)
        if char_result:
            r = char_result[0]
            candidates_data.append(("character", "characters_default", r["content"], r.get("confidence", 0.8)))
    except Exception as e:
        candidates_data.append(("character", "characters_default", [], 0.0))

    try:
        scene_result = adapter.generate_scene_candidates(text)
        if scene_result:
            r = scene_result[0]
            candidates_data.append(("scene", "scenes_default", r["content"], r.get("confidence", 0.8)))
    except Exception as e:
        candidates_data.append(("scene", "scenes_default", [], 0.0))

    try:
        emo_result = adapter.generate_emotion_candidates(text)
        if emo_result:
            r = emo_result[0]
            candidates_data.append(("emotion", "emotions_default", r["content"], r.get("confidence", 0.8)))
    except Exception as e:
        candidates_data.append(("emotion", "emotions_default", {}, 0.0))

    created = []
    for ctype, eid, payload, conf in candidates_data:
        summary = ""
        if isinstance(payload, dict) and "title" in payload:
            summary = payload["title"]
        elif isinstance(payload, list) and payload:
            summary = payload[0].get("name", "") if isinstance(payload[0], dict) else ""

        cand = Candidate(
            id=str(uuid.uuid4()),
            project_id=project_id,
            candidate_type=ctype,
            entity_id=eid,
            payload_json=payload,
            confidence=conf,
            summary=summary,
            status="pending",
            source_job_id=job_id,
        )
        db.add(cand)
        created.append(cand)

    # 更新 job 状态
    job = db.query(GenerationJob).filter(GenerationJob.id == job_id).first()
    if job:
        job.status = "success"
        job.progress = 100

    db.commit()
    for c in created:
        db.refresh(c)
    return created
