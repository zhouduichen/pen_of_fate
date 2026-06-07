"""Backend API tests — covers all major endpoints."""

import uuid

import pytest
from conftest import TestingSessionLocal
from pen_of_fate_core.models import ActiveRef, AssetUsage, ContentVersion, GenerationJob, Project


def _create_active_gamescript(project_id: str, content: dict):
    db = TestingSessionLocal()
    version = ContentVersion(
        id=str(uuid.uuid4()),
        project_id=project_id,
        entity_type="gamescript",
        entity_id="gamescript_default",
        version_number=1,
        content_json=content,
        created_reason="test",
    )
    db.add(version)
    db.flush()
    db.add(ActiveRef(
        id=str(uuid.uuid4()),
        project_id=project_id,
        ref_type="gamescript",
        ref_key="default",
        active_version_id=version.id,
    ))
    db.commit()
    db.close()


# ---- Health ----

def test_health(client):
    resp = client.get("/api/health")
    assert resp.status_code == 200
    data = resp.json()
    assert data["status"] == "ok"
    assert data["app"] == "Pen of Fate"


# ---- Projects ----

def test_list_projects_empty(client):
    resp = client.get("/api/projects")
    assert resp.status_code == 200
    assert resp.json() == []


def test_create_project(client):
    resp = client.post("/api/projects", json={"name": "新项目", "description": "描述"})
    assert resp.status_code == 200
    data = resp.json()
    assert data["name"] == "新项目"
    assert data["current_stage"] == "import"


def test_list_projects(client):
    client.post("/api/projects", json={"name": "A"})
    client.post("/api/projects", json={"name": "B"})
    resp = client.get("/api/projects")
    assert len(resp.json()) == 2


def test_get_project(client, test_project):
    resp = client.get(f"/api/projects/{test_project.id}")
    assert resp.status_code == 200
    assert resp.json()["name"] == "测试项目"


def test_get_project_not_found(client):
    resp = client.get("/api/projects/nonexistent")
    assert resp.status_code == 404


# ---- Source Import ----

def test_import_source(client, test_project):
    resp = client.post(
        f"/api/projects/{test_project.id}/source",
        json={"text": "春天的校园里，一段故事即将开始。", "title": "测试导入"},
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["candidates_count"] >= 4
    assert "source_document" in data


def test_import_source_updates_stage(client, test_project):
    client.post(
        f"/api/projects/{test_project.id}/source",
        json={"text": "测试文本内容", "title": ""},
    )
    resp = client.get(f"/api/projects/{test_project.id}")
    assert resp.json()["current_stage"] == "confirm"


def test_get_source_documents(client, test_project):
    client.post(
        f"/api/projects/{test_project.id}/source",
        json={"text": "文档内容", "title": "文档"},
    )
    resp = client.get(f"/api/projects/{test_project.id}/source")
    assert len(resp.json()) == 1
    assert resp.json()[0]["title"] == "文档"


# ---- Candidates ----

def test_list_candidates(client, test_project):
    resp = client.get(f"/api/projects/{test_project.id}/candidates")
    assert resp.status_code == 200
    assert len(resp.json()) == 0

    client.post(
        f"/api/projects/{test_project.id}/source",
        json={"text": "故事内容很长，包含角色和场景的描写。", "title": ""},
    )
    resp = client.get(f"/api/projects/{test_project.id}/candidates")
    assert len(resp.json()) >= 4


def test_list_candidates_by_type(client, test_project):
    client.post(
        f"/api/projects/{test_project.id}/source",
        json={"text": "角色张三和李四在校园相遇。", "title": ""},
    )
    resp = client.get(f"/api/projects/{test_project.id}/candidates", params={"candidate_type": "story"})
    assert all(c["candidate_type"] == "story" for c in resp.json())


def test_accept_candidate(client, test_project):
    client.post(
        f"/api/projects/{test_project.id}/source",
        json={"text": "测试候选确认流程。", "title": ""},
    )
    cands = client.get(f"/api/projects/{test_project.id}/candidates").json()
    target = [c for c in cands if c["candidate_type"] == "story"][0]

    resp = client.post(f"/api/projects/{test_project.id}/candidates/{target['id']}/accept")
    assert resp.status_code == 200


def test_reject_candidate(client, test_project):
    client.post(
        f"/api/projects/{test_project.id}/source",
        json={"text": "测试候选拒绝流程。", "title": ""},
    )
    cands = client.get(f"/api/projects/{test_project.id}/candidates").json()
    target = [c for c in cands if c["candidate_type"] == "story"][0]

    resp = client.post(f"/api/projects/{test_project.id}/candidates/{target['id']}/reject")
    assert resp.status_code == 200


def test_active_refs(client, test_project):
    client.post(
        f"/api/projects/{test_project.id}/source",
        json={"text": "故事内容测试 active refs。", "title": ""},
    )
    cands = client.get(f"/api/projects/{test_project.id}/candidates").json()
    for c in cands:
        if c["candidate_type"] in ("story", "character", "scene", "emotion"):
            client.post(f"/api/projects/{test_project.id}/candidates/{c['id']}/accept")

    resp = client.get(f"/api/projects/{test_project.id}/candidates/active-refs")
    data = resp.json()
    assert "story" in data


# ---- GameScript ----

def test_generate_gamescript(client, test_project):
    client.post(
        f"/api/projects/{test_project.id}/source",
        json={"text": "林夏转学来到新班级，遇到了老朋友顾言。", "title": ""},
    )
    cands = client.get(f"/api/projects/{test_project.id}/candidates").json()
    for c in cands:
        if c["candidate_type"] in ("story", "character", "scene", "emotion"):
            client.post(f"/api/projects/{test_project.id}/candidates/{c['id']}/accept")

    resp = client.post(f"/api/projects/{test_project.id}/candidates/generate-gamescript")
    assert resp.status_code == 200


def test_get_gamescript(client, test_project):
    resp = client.get(f"/api/projects/{test_project.id}/gamescript")
    assert resp.status_code == 200


def test_validate_gamescript(client, test_project):
    resp = client.get(f"/api/projects/{test_project.id}/gamescript/validate")
    assert resp.status_code == 200
    assert "valid" in resp.json()


# ---- Assets ----

def test_list_assets(client, test_project):
    resp = client.get(f"/api/projects/{test_project.id}/assets")
    assert resp.status_code == 200
    assert isinstance(resp.json(), list)


def test_upload_asset(client, test_project):
    resp = client.post(
        f"/api/projects/{test_project.id}/assets/upload",
        data={"asset_type": "background"},
        files={"file": ("test.png", b"fake-png-content", "image/png")},
    )
    assert resp.status_code == 200
    assert resp.json()["asset_type"] == "background"


def test_delete_asset(client, test_project):
    asset = client.post(
        f"/api/projects/{test_project.id}/assets/upload",
        data={"asset_type": "background"},
        files={"file": ("del.png", b"fake", "image/png")},
    ).json()

    resp = client.delete(f"/api/projects/{test_project.id}/assets/{asset['id']}")
    assert resp.status_code == 200
    assets = client.get(f"/api/projects/{test_project.id}/assets").json()
    assert len(assets) == 0


def test_delete_asset_blocks_when_used(client, test_project):
    asset = client.post(
        f"/api/projects/{test_project.id}/assets/upload",
        data={"asset_type": "background"},
        files={"file": ("used.png", b"fake", "image/png")},
    ).json()

    db = TestingSessionLocal()
    db.add(AssetUsage(
        id=str(uuid.uuid4()),
        asset_id=asset["id"],
        used_by_entity_type="gamescript_node",
        used_by_entity_id="node_001",
        usage_type="background",
    ))
    db.commit()
    db.close()

    resp = client.delete(f"/api/projects/{test_project.id}/assets/{asset['id']}")
    assert resp.status_code == 409
    assert "used" in resp.json()["detail"]


# ---- Snapshots ----

def test_create_snapshot(client, test_project):
    resp = client.post(f"/api/projects/{test_project.id}/snapshots", json={"name": "测试快照"})
    assert resp.status_code == 200


def test_list_snapshots(client, test_project):
    client.post(f"/api/projects/{test_project.id}/snapshots", json={"name": "快照1"})
    client.post(f"/api/projects/{test_project.id}/snapshots", json={"name": "快照2"})
    resp = client.get(f"/api/projects/{test_project.id}/snapshots")
    assert len(resp.json()) == 2


# ---- AI Config ----

def test_list_aiconfigs_empty(client, test_project):
    resp = client.get(f"/api/projects/{test_project.id}/aiconfig")
    assert resp.status_code == 200
    assert resp.json() == []


def test_create_aiconfig(client, test_project):
    resp = client.post(
        f"/api/projects/{test_project.id}/aiconfig",
        json={"provider": "openai", "api_key": "sk-test123", "model_name": "gpt-4o"},
    )
    assert resp.status_code == 200
    assert resp.json()["provider"] == "openai"
    assert resp.json()["model_name"] == "gpt-4o"
    assert "api_key" not in resp.json()


def test_delete_aiconfig(client, test_project):
    config = client.post(
        f"/api/projects/{test_project.id}/aiconfig",
        json={"provider": "openai", "api_key": "sk-test"},
    ).json()
    resp = client.delete(f"/api/projects/{test_project.id}/aiconfig/{config['id']}")
    assert resp.status_code == 200
    configs = client.get(f"/api/projects/{test_project.id}/aiconfig").json()
    assert len(configs) == 0


# ---- Export ----

def test_export_web(client, test_project):
    resp = client.post(f"/api/projects/{test_project.id}/export/web")
    assert resp.status_code == 400
    assert "No active GameScript" in resp.json()["detail"]


def test_export_web_rejects_invalid_choice_target(client, test_project):
    _create_active_gamescript(test_project.id, {
        "nodes": [
            {
                "id": "node_001",
                "lines": [{"id": "line_001", "text": "Hello"}],
                "choices": [{"id": "choice_001", "text": "Broken", "target_node_id": "missing"}],
            }
        ],
        "metadata": {},
    })

    resp = client.post(f"/api/projects/{test_project.id}/export/web")
    assert resp.status_code == 400
    assert "missing node" in resp.json()["detail"]


def test_export_web_rejects_missing_referenced_asset(client, test_project):
    _create_active_gamescript(test_project.id, {
        "nodes": [
            {
                "id": "node_001",
                "background_ref": "missing_bg",
                "lines": [{"id": "line_001", "text": "Hello"}],
                "choices": [],
            }
        ],
        "metadata": {},
    })

    resp = client.post(f"/api/projects/{test_project.id}/export/web")
    assert resp.status_code == 400
    assert "Missing asset" in resp.json()["detail"]


def test_export_web_with_active_gamescript(client, test_project):
    _create_active_gamescript(test_project.id, {
        "nodes": [{"id": "node_001", "lines": [{"id": "line_001", "text": "Hello"}], "choices": []}],
        "metadata": {},
    })

    resp = client.post(f"/api/projects/{test_project.id}/export/web")
    assert resp.status_code == 200
    assert "export" in resp.json()


def test_get_cancel_and_retry_job(client, test_project):
    db = TestingSessionLocal()
    job = GenerationJob(
        id=str(uuid.uuid4()),
        project_id=test_project.id,
        job_type="text_analysis",
        status="running",
        progress=20,
    )
    db.add(job)
    job_id = job.id
    db.commit()
    db.close()

    resp = client.get(f"/api/projects/{test_project.id}/jobs/{job_id}")
    assert resp.status_code == 200
    assert resp.json()["status"] == "running"

    resp = client.post(f"/api/projects/{test_project.id}/jobs/{job_id}/cancel")
    assert resp.status_code == 200
    assert resp.json()["status"] == "cancelled"

    resp = client.post(f"/api/projects/{test_project.id}/jobs/{job_id}/retry")
    assert resp.status_code == 200
    assert resp.json()["status"] == "pending"


def test_export_renpy(client, test_project):
    resp = client.post(f"/api/projects/{test_project.id}/export/renpy")
    assert resp.status_code == 400
    assert "No active" in resp.json()["detail"]


# ---- Error handling ----

def test_404(client):
    resp = client.get("/api/nonexistent")
    assert resp.status_code == 404
