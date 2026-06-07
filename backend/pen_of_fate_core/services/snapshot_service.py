"""快照与导出服务"""
import uuid, json, os, shutil
from sqlalchemy.orm import Session
from ..models import ProjectSnapshot, Project, ActiveRef, ContentVersion, Asset, GameScript
from .asset_service import ASSETS_BASE
from ..paths import EXPORTS_DIR


def create_snapshot(db: Session, project_id: str, name: str = "", reason: str = "manual") -> ProjectSnapshot:
    """创建项目级快照"""
    refs = db.query(ActiveRef).filter(ActiveRef.project_id == project_id).all()
    active_data = {}
    for r in refs:
        ver = db.query(ContentVersion).filter(ContentVersion.id == r.active_version_id).first()
        if ver:
            active_data[r.ref_type] = {"version_id": ver.id, "content": ver.content_json}

    assets = db.query(Asset).filter(Asset.project_id == project_id, Asset.status == "active").all()
    asset_data = [{"id": a.id, "type": a.asset_type, "owner": a.owner_id} for a in assets]

    snapshot = ProjectSnapshot(
        id=str(uuid.uuid4()),
        project_id=project_id,
        name=name or f"快照 {uuid.uuid4().hex[:6]}",
        stage="",
        snapshot_json={
            "active_refs": active_data,
            "assets": asset_data,
            "created_reason": reason,
        },
        created_reason=reason,
    )
    db.add(snapshot)
    db.commit()
    db.refresh(snapshot)
    return snapshot


def restore_snapshot(db: Session, snapshot_id: str) -> ProjectSnapshot:
    """恢复到指定快照"""
    snapshot = db.query(ProjectSnapshot).filter(ProjectSnapshot.id == snapshot_id).first()
    if not snapshot:
        raise ValueError(f"Snapshot {snapshot_id} not found")

    data = snapshot.snapshot_json
    for ref_type, ref_data in data.get("active_refs", {}).items():
        existing = db.query(ActiveRef).filter(
            ActiveRef.project_id == snapshot.project_id,
            ActiveRef.ref_type == ref_type,
        ).first()
        if existing:
            existing.active_version_id = ref_data["version_id"]
        else:
            new_ref = ActiveRef(
                id=str(uuid.uuid4()),
                project_id=snapshot.project_id,
                ref_type=ref_type,
                ref_key="default",
                active_version_id=ref_data["version_id"],
            )
            db.add(new_ref)

    db.commit()
    db.refresh(snapshot)
    return snapshot


def _sprite_asset_id(character_id: str, expression: str) -> str:
    char_name = character_id.replace("char_", "")
    return f"sprite_{char_name}_{expression}" if expression else f"sprite_{char_name}"


def _asset_exists_for_export(asset: Asset) -> bool:
    if asset.source in ("mock", "built_in"):
        return True
    if not asset.file_path:
        return False
    return os.path.isfile(os.path.join(ASSETS_BASE, asset.project_id, "assets", asset.file_path))


def validate_gamescript_for_export(db: Session, project_id: str, content: dict) -> list[str]:
    errors: list[str] = []
    nodes = content.get("nodes", [])
    if not nodes:
        return ["No GameScript nodes found"]

    node_ids = {node.get("id") for node in nodes if node.get("id")}
    referenced_assets: set[str] = set()

    for node in nodes:
        node_id = node.get("id", "")
        if not node_id:
            errors.append("GameScript contains a node without id")
            continue

        if node.get("background_ref"):
            referenced_assets.add(node["background_ref"])
        if node.get("bgm_ref"):
            referenced_assets.add(node["bgm_ref"])

        for line in node.get("lines", []):
            character_id = line.get("character_id", "")
            expression = line.get("expression", "")
            if character_id and expression:
                referenced_assets.add(_sprite_asset_id(character_id, expression))

        for choice in node.get("choices", []):
            target_id = choice.get("target_node_id")
            if target_id and target_id not in node_ids:
                errors.append(f"Choice '{choice.get('id', '')}' targets missing node '{target_id}'")

    for asset_id in sorted(referenced_assets):
        asset = db.query(Asset).filter(
            Asset.project_id == project_id,
            Asset.id == asset_id,
            Asset.status == "active",
        ).first()
        if not asset:
            errors.append(f"Missing asset '{asset_id}'")
        elif not _asset_exists_for_export(asset):
            errors.append(f"Missing asset file for '{asset_id}'")

    return errors


def export_web(db: Session, project_id: str) -> dict:
    """导出 Web 包 — 复制真实素材文件到导出目录"""
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise ValueError("Project not found")

    ref = db.query(ActiveRef).filter(
        ActiveRef.project_id == project_id,
        ActiveRef.ref_type == "gamescript",
    ).first()
    if not ref:
        raise ValueError("No active GameScript found")

    ver = db.query(ContentVersion).filter(ContentVersion.id == ref.active_version_id).first()
    if not ver:
        raise ValueError("GameScript version not found")

    gs_content = ver.content_json or {}
    validation_errors = validate_gamescript_for_export(db, project_id, gs_content)
    if validation_errors:
        raise ValueError("; ".join(validation_errors))

    export_path = str(EXPORTS_DIR / project_id / "web")
    assets_dir = os.path.join(export_path, "assets")
    os.makedirs(assets_dir, exist_ok=True)

    # 收集素材并复制到导出目录
    assets = db.query(Asset).filter(Asset.project_id == project_id, Asset.status == "active").all()
    asset_map = {}
    for a in assets:
        if a.file_path:
            src = os.path.join(ASSETS_BASE, project_id, "assets", a.file_path)
            if os.path.isfile(src):
                fname = os.path.basename(a.file_path)
                shutil.copy2(src, os.path.join(assets_dir, fname))
                asset_map[a.id] = fname
        if a.thumbnail_path:
            src = os.path.join(ASSETS_BASE, project_id, "assets", a.thumbnail_path)
            if os.path.isfile(src):
                shutil.copy2(src, os.path.join(assets_dir, os.path.basename(a.thumbnail_path)))

    gs_json = json.dumps(gs_content)
    am_json = json.dumps(asset_map)
    pname = project.name

    html = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head><meta charset="UTF-8"><title>{pname} - Web 版</title>
<style>
* {{ margin:0; padding:0; box-sizing:border-box; }}
body {{ background:#000; color:#fff; font-family:"Microsoft YaHei","Noto Sans SC",sans-serif; }}
#game-container {{ width:800px; height:600px; margin:20px auto; position:relative; overflow:hidden; background:#1a1a2e; border-radius:8px; }}
#bg-layer {{ position:absolute; inset:0; background-size:cover; background-position:center; }}
#sprite-layer {{ position:absolute; bottom:120px; left:50%; transform:translateX(-50%); height:60%; }}
#dialogue-box {{ position:absolute; bottom:0; left:0; right:0; padding:20px 30px; background:linear-gradient(transparent,rgba(0,0,0,0.85) 30%); min-height:160px; }}
#char-name {{ color:#ffd700; font-size:18px; margin-bottom:6px; }}
#dialogue-text {{ font-size:16px; line-height:1.8; min-height:60px; }}
#choices {{ position:absolute; bottom:180px; left:50%; transform:translateX(-50%); display:flex; gap:16px; }}
.choice-btn {{ padding:10px 28px; background:rgba(255,255,255,0.12); border:1px solid rgba(255,255,255,0.25); border-radius:6px; color:#fff; font-size:15px; cursor:pointer; }}
.choice-btn:hover {{ background:rgba(255,215,0,0.2); border-color:#ffd700; }}
#controls {{ text-align:center; margin-top:12px; }}
</style></head>
<body>
<div id="game-container">
<div id="bg-layer"></div>
<img id="sprite-layer" src="" alt="" style="display:none">
<div id="choices"></div>
<div id="dialogue-box">
<div id="char-name"></div>
<div id="dialogue-text"></div>
</div>
</div>
<div id="controls">
<button onclick="prevLine()">上一句</button>
<span id="line-info">0/0</span>
<button onclick="nextLine()">下一句</button>
</div>
<script>
var script = {gs_json};
var assetMap = {am_json};
var currentNodeIdx = 0, currentLineIdx = 0;
function getNodes() {{ return script.nodes || []; }}
function getAssetUrl(ref) {{ return assetMap[ref] ? 'assets/'+assetMap[ref] : ''; }}
function render() {{
  var nodes = getNodes();
  var node = nodes[currentNodeIdx];
  if (!node) return;
  var bg = document.getElementById('bg-layer');
  var bgUrl = getAssetUrl(node.background_ref);
  bg.style.backgroundImage = bgUrl ? 'url('+bgUrl+')' : 'none';
  var lines = node.lines || [];
  var line = lines[currentLineIdx];
  if (line) {{
    document.getElementById('char-name').textContent = line.character_id || '';
    document.getElementById('dialogue-text').textContent = line.text || '';
    var sprite = document.getElementById('sprite-layer');
    var spriteRef = line.character_id && line.expression ? 'sprite_'+line.character_id.replace(/^char_/, '')+'_'+line.expression : null;
    var spriteUrl = spriteRef ? getAssetUrl(spriteRef) : '';
    if (spriteUrl) {{ sprite.src = spriteUrl; sprite.style.display = ''; }}
    else {{ sprite.style.display = 'none'; }}
  }}
  if (node.choices && node.choices.length > 0 && currentLineIdx >= lines.length-1) {{
    var cdiv = document.getElementById('choices');
    cdiv.innerHTML = node.choices.map(function(c) {{ return '<button class=choice-btn onclick="goToNode(\\''+c.target_node_id+'\\')">'+c.text+'</button>'; }}).join('');
  }} else {{
    document.getElementById('choices').innerHTML = '';
  }}
  document.getElementById('line-info').textContent = '节点 '+(currentNodeIdx+1)+'/'+nodes.length+' 行 '+(currentLineIdx+1)+'/'+lines.length;
}}
function nextLine() {{
  var node = getNodes()[currentNodeIdx];
  if (!node) return;
  if (currentLineIdx+1 < (node.lines||[]).length) {{ currentNodeIdx = currentNodeIdx; currentLineIdx++; render(); return; }}
  if (!node.choices || node.choices.length===0) {{
    if (currentNodeIdx+1 < getNodes().length) {{ currentNodeIdx++; currentLineIdx=0; render(); }}
  }}
}}
function prevLine() {{ if (currentLineIdx>0) {{ currentLineIdx--; render(); }} }}
function goToNode(nid) {{
  var nodes = getNodes();
  for (var i=0; i<nodes.length; i++) {{ if (nodes[i].id===nid) {{ currentNodeIdx=i; currentLineIdx=0; render(); return; }} }}
}}
render();
</script>
</body></html>"""

    with open(os.path.join(export_path, "index.html"), "w", encoding="utf-8") as f:
        f.write(html)

    return {
        "path": export_path,
        "project_name": project.name,
        "total_nodes": len(gs_content.get("nodes", [])),
    }
