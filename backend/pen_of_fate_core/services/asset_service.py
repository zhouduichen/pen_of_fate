"""素材服务：上传、删除、缩略图、使用关系追踪"""
import uuid, os, hashlib, shutil
from sqlalchemy.orm import Session
from ..models import Asset, AssetUsage
from ..paths import PROJECTS_DIR

ASSETS_BASE = str(PROJECTS_DIR)

ALLOWED_EXTENSIONS = {
    "background": {".png", ".jpg", ".jpeg", ".webp"},
    "character_sprite": {".png", ".jpg", ".jpeg", ".webp"},
    "bgm": {".mp3", ".ogg", ".wav", ".m4a", ".flac"},
    "voice": {".mp3", ".ogg", ".wav", ".m4a", ".flac"},
    "reference": {".png", ".jpg", ".jpeg", ".webp", ".pdf", ".txt", ".md"},
}

BUILT_IN_BGMS = [
    {"id": "bgm_builtin_daily_01", "emotion": "daily", "name": "日常钢琴", "description": "轻松愉快的日常场景"},
    {"id": "bgm_builtin_romantic_01", "emotion": "romantic", "name": "浪漫弦乐", "description": "温馨浪漫的时刻"},
    {"id": "bgm_builtin_sad_01", "emotion": "sad", "name": "悲伤钢琴", "description": "离别与伤感"},
    {"id": "bgm_builtin_tense_01", "emotion": "tense", "name": "紧张氛围", "description": "悬疑与紧张"},
    {"id": "bgm_builtin_happy_01", "emotion": "happy", "name": "欢快节奏", "description": "快乐的场景"},
]


def get_project_asset_dir(project_id: str) -> str:
    """获取项目素材目录路径，确保存在。"""
    d = os.path.join(ASSETS_BASE, project_id, "assets")
    os.makedirs(d, exist_ok=True)
    return d


def get_type_subdir(asset_type: str) -> str:
    mapping = {
        "background": "backgrounds",
        "character_sprite": "sprites",
        "bgm": "bgm",
        "voice": "voice",
        "reference": "reference",
    }
    return mapping.get(asset_type, "other")


def save_uploaded_file(project_id: str, asset_type: str, file) -> str:
    """验证并保存上传文件到磁盘，返回相对于项目 assets 的路径。"""
    ext = os.path.splitext(file.filename or "file")[1].lower()
    allowed = ALLOWED_EXTENSIONS.get(asset_type, set())
    if ext not in allowed:
        raise ValueError(f"不支持的文件类型 '{ext}'，素材类型 '{asset_type}' 允许: {', '.join(allowed)}")

    asset_dir = get_project_asset_dir(project_id)
    subdir = os.path.join(asset_dir, get_type_subdir(asset_type))
    os.makedirs(subdir, exist_ok=True)

    file_id = uuid.uuid4().hex
    filename = f"{file_id}{ext}"
    dest = os.path.join(subdir, filename)

    content = file.file.read()
    with open(dest, "wb") as f:
        f.write(content)

    return os.path.join(get_type_subdir(asset_type), filename)


def generate_thumbnail(file_path_abs: str, thumb_path_abs: str, max_width: int = 200):
    """用 Pillow 生成缩略图。非图片或无 Pillow 时静默跳过。"""
    try:
        from PIL import Image
        img = Image.open(file_path_abs)
        w, h = img.size
        if w > max_width:
            ratio = max_width / w
            new_size = (max_width, int(h * ratio))
            img = img.resize(new_size, Image.LANCZOS)
        img.save(thumb_path_abs, "PNG")
    except Exception:
        pass  # 没有 Pillow 或非图片格式，不阻塞流程


def create_asset(
    db: Session, project_id: str, asset_type: str, file,
    owner_type: str = "", owner_id: str = "", source: str = "upload",
) -> Asset:
    """保存上传文件，生成缩略图，创建 Asset 记录。"""
    rel_path = save_uploaded_file(project_id, asset_type, file)
    asset_dir = get_project_asset_dir(project_id)

    # 缩略图
    full_path = os.path.join(asset_dir, rel_path)
    thumb_rel = ""
    if asset_type in ("background", "character_sprite"):
        thumb_name = os.path.splitext(os.path.basename(rel_path))[0] + "_thumb.png"
        thumb_subdir = os.path.join(asset_dir, get_type_subdir(asset_type))
        thumb_abs = os.path.join(thumb_subdir, thumb_name)
        generate_thumbnail(full_path, thumb_abs)
        thumb_rel = os.path.join(get_type_subdir(asset_type), thumb_name)

    # 文件 hash
    file_hash = ""
    try:
        with open(full_path, "rb") as f:
            file_hash = hashlib.sha256(f.read()).hexdigest()[:16]
    except Exception:
        pass

    asset_id = str(uuid.uuid4())
    asset = Asset(
        id=asset_id,
        project_id=project_id,
        asset_type=asset_type,
        owner_type=owner_type,
        owner_id=owner_id,
        file_path=rel_path,
        thumbnail_path=thumb_rel,
        hash=file_hash,
        source=source,
        status="active",
    )
    db.add(asset)
    db.commit()
    db.refresh(asset)
    return asset


def register_generated_asset(
    db: Session,
    project_id: str,
    asset_type: str,
    source_path_abs: str,
    owner_type: str = "",
    owner_id: str = "",
    source: str = "ai_generated",
    metadata: dict | None = None,
) -> Asset:
    """Copy a generated file into the project asset library and create Asset."""
    source_path = os.path.abspath(source_path_abs)
    if not os.path.isfile(source_path):
        raise ValueError(f"Generated file not found: {source_path}")

    ext = os.path.splitext(source_path)[1].lower() or ".png"
    allowed = ALLOWED_EXTENSIONS.get(asset_type, set())
    if ext not in allowed:
        raise ValueError(f"不支持的文件类型 '{ext}'，素材类型 '{asset_type}' 允许: {', '.join(allowed)}")

    asset_dir = get_project_asset_dir(project_id)
    subdir_name = get_type_subdir(asset_type)
    subdir = os.path.join(asset_dir, subdir_name)
    os.makedirs(subdir, exist_ok=True)

    asset_id = str(uuid.uuid4())
    filename = f"{asset_id}{ext}"
    dest = os.path.join(subdir, filename)
    shutil.copyfile(source_path, dest)
    rel_path = os.path.join(subdir_name, filename)

    thumb_rel = ""
    if asset_type in ("background", "character_sprite"):
        thumb_name = f"{asset_id}_thumb.png"
        thumb_abs = os.path.join(subdir, thumb_name)
        generate_thumbnail(dest, thumb_abs)
        thumb_rel = os.path.join(subdir_name, thumb_name)

    file_hash = ""
    try:
        with open(dest, "rb") as f:
            file_hash = hashlib.sha256(f.read()).hexdigest()[:16]
    except Exception:
        pass

    asset = Asset(
        id=asset_id,
        project_id=project_id,
        asset_type=asset_type,
        owner_type=owner_type,
        owner_id=owner_id,
        file_path=rel_path,
        thumbnail_path=thumb_rel,
        hash=file_hash,
        source=source,
        status="active",
        metadata_json=metadata or {},
    )
    db.add(asset)
    db.commit()
    db.refresh(asset)
    return asset


def delete_asset(db: Session, asset_id: str):
    """软删除素材 + 删除磁盘文件。"""
    asset = db.query(Asset).filter(Asset.id == asset_id).first()
    if not asset:
        raise ValueError(f"Asset {asset_id} not found")

    usage_count = db.query(AssetUsage).filter(AssetUsage.asset_id == asset_id).count()
    if usage_count:
        raise RuntimeError(f"Asset {asset_id} is used by {usage_count} item(s)")

    # 删除磁盘文件
    asset_dir = get_project_asset_dir(asset.project_id)
    for p in [asset.file_path, asset.thumbnail_path]:
        if p:
            full = os.path.join(asset_dir, p)
            if os.path.isfile(full):
                try:
                    os.remove(full)
                except Exception:
                    pass

    asset.status = "archived"
    db.commit()


def _resolve_asset_id(asset_type: str, ref: str) -> str:
    """从 GameScript 引用构造 asset_id。"""
    if asset_type == "background":
        return ref  # GameScript 中 background_ref 就是 asset_id
    if asset_type == "character_sprite":
        # 格式: sprite_{character_id}_{expression}
        return f"sprite_{ref}"
    if asset_type == "bgm":
        return ref
    return ref


def sync_asset_usages(db: Session, project_id: str, content: dict):
    """扫描 GameScript 内容，建立/更新 AssetUsage 记录。"""
    # 删除旧的 usage 记录
    old = db.query(AssetUsage).filter(
        AssetUsage.used_by_entity_type == "gamescript_node",
        AssetUsage.used_by_entity_id.in_([n.get("id", "") for n in content.get("nodes", [])]),
    ).all()
    for o in old:
        db.delete(o)

    nodes = content.get("nodes", [])
    for node in nodes:
        node_id = node.get("id", "")
        # background
        bg_ref = node.get("background_ref", "")
        if bg_ref:
            asset = db.query(Asset).filter(
                Asset.project_id == project_id,
                Asset.id == bg_ref,
            ).first()
            if asset:
                db.add(AssetUsage(
                    id=str(uuid.uuid4()),
                    asset_id=asset.id,
                    used_by_entity_type="gamescript_node",
                    used_by_entity_id=node_id,
                    usage_type="background",
                ))
        # bgm
        bgm_ref = node.get("bgm_ref", "")
        if bgm_ref:
            asset = db.query(Asset).filter(
                Asset.project_id == project_id,
                Asset.id == bgm_ref,
            ).first()
            if asset:
                db.add(AssetUsage(
                    id=str(uuid.uuid4()),
                    asset_id=asset.id,
                    used_by_entity_type="gamescript_node",
                    used_by_entity_id=node_id,
                    usage_type="bgm",
                ))
        # lines -> character sprites
        for line in node.get("lines", []):
            char_id = line.get("character_id", "")
            expr = line.get("expression", "")
            if char_id:
                sprite_id = f"sprite_{char_id.replace('char_', '')}_{expr}" if expr else f"sprite_{char_id.replace('char_', '')}"
                asset = db.query(Asset).filter(
                    Asset.project_id == project_id,
                    Asset.id == sprite_id,
                ).first()
                if asset:
                    db.add(AssetUsage(
                        id=str(uuid.uuid4()),
                        asset_id=asset.id,
                        used_by_entity_type="gamescript_node",
                        used_by_entity_id=node_id,
                        usage_type="character_sprite",
                    ))

    db.commit()


def seed_built_in_bgms(db: Session, project_id: str):
    """为项目创建内置 BGM 条目（无实际音频文件）。"""
    from sqlalchemy.exc import IntegrityError
    for bgm in BUILT_IN_BGMS:
        existing = db.query(Asset).filter(
            Asset.project_id == project_id,
            Asset.id == bgm["id"],
        ).first()
        if not existing:
            try:
                db.add(Asset(
                    id=bgm["id"],
                    project_id=project_id,
                    asset_type="bgm",
                    owner_type="emotion",
                    owner_id=bgm["emotion"],
                    source="built_in",
                    status="active",
                    metadata_json={"name": bgm["name"], "description": bgm["description"]},
                ))
                db.commit()
            except IntegrityError:
                db.rollback()  # 另一进程已插入，忽略
