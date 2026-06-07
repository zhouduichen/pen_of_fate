"""GameScript & 试玩 API"""
from fastapi import APIRouter, Depends, HTTPException, Body
from sqlalchemy.orm import Session
from ..database import get_db
from ..services import get_active_content, update_gamescript_node
from ..models import GameScript, ActiveRef, ContentVersion

router = APIRouter(prefix="/api/projects/{project_id}/gamescript", tags=["gamescript"])


@router.get("")
def api_get_gamescript(project_id: str, db: Session = Depends(get_db)):
    content = get_active_content(db, project_id, "gamescript")
    if not content:
        return {"nodes": [], "metadata": {}}
    return content


@router.patch("/nodes/{node_id}")
def api_patch_node(project_id: str, node_id: str, body: dict = Body(...), db: Session = Depends(get_db)):
    try:
        gs = update_gamescript_node(db, project_id, node_id, body)
        return {"game_script_id": gs.id, "status": "updated"}
    except ValueError as e:
        raise HTTPException(400, str(e))


@router.get("/validate")
def api_validate(project_id: str, db: Session = Depends(get_db)):
    """校验 GameScript 完整性"""
    content = get_active_content(db, project_id, "gamescript")
    if not content:
        return {"valid": False, "errors": ["No active GameScript"]}

    errors = []
    nodes = content.get("nodes", [])
    node_ids = {n["id"] for n in nodes}
    char_refs = set()
    scene_refs = set()

    for n in nodes:
        for line in n.get("lines", []):
            if line.get("character_id"):
                char_refs.add(line["character_id"])
        for choice in n.get("choices", []):
            if choice.get("target_node_id") and choice["target_node_id"] not in node_ids:
                errors.append(f"Choice '{choice.get('id')}' targets missing node '{choice['target_node_id']}'")
        if n.get("scene_id"):
            scene_refs.add(n["scene_id"])

    return {
        "valid": len(errors) == 0,
        "errors": errors,
        "stats": {
            "total_nodes": len(nodes),
            "total_lines": sum(len(n.get("lines", [])) for n in nodes),
            "total_choices": sum(len(n.get("choices", [])) for n in nodes),
            "characters_referenced": list(char_refs),
            "scenes_referenced": list(scene_refs),
        },
    }
