"""生成 Demo 占位素材图片"""
import os, sys
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from pen_of_fate_core.mock_data.demo_data import MOCK_ASSETS, PROJECT_ID
from pen_of_fate_core.services.asset_service import ASSETS_BASE, BUILT_IN_BGMS

OUTPUT_DIR = os.path.join(ASSETS_BASE, PROJECT_ID, "assets", "mock")
os.makedirs(OUTPUT_DIR, exist_ok=True)

# 尝试加载中文字体
FONT_PATHS = [
    "/c/Windows/Fonts/msyh.ttc",       # 微软雅黑
    "/c/Windows/Fonts/simhei.ttf",     # 黑体
    "/c/Windows/Fonts/yahei.ttc",
    "/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc",
    "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
]
FONT = None
for fp in FONT_PATHS:
    if os.path.isfile(fp):
        try:
            FONT = ImageFont.truetype(fp, 24)
            break
        except Exception:
            continue

def draw_centered_text(draw: ImageDraw, text: str, y: int, font, img_w: int):
    """在图片上居中绘制文字"""
    if font:
        bbox = draw.textbbox((0, 0), text, font=font)
        tw = bbox[2] - bbox[0]
        x = (img_w - tw) // 2
        draw.text((x, y), text, font=font, fill="white")

# 背景图 — 渐变色
BACKGROUNDS = {
    "bg_classroom_afternoon": ("#4A90D9", "#2C5F8A", "教室·午后"),
    "bg_rooftop_afternoon":  ("#87CEEB", "#4A90D9", "天台·午后"),
    "bg_rooftop_sunset":     ("#FF8C42", "#D94A4A", "天台·夕阳"),
    "bg_hallway_afternoon":  ("#B8C5D6", "#7A8BA0", "走廊·午后"),
}

for asset_id, (c1, c2, label) in BACKGROUNDS.items():
    img = Image.new("RGB", (800, 600), c1)
    draw = ImageDraw.Draw(img)
    # 简单渐变
    for i in range(600):
        r = int((int(c1[1:3], 16) * (600 - i) + int(c2[1:3], 16) * i) / 600)
        g = int((int(c1[3:5], 16) * (600 - i) + int(c2[3:5], 16) * i) / 600)
        b = int((int(c1[5:7], 16) * (600 - i) + int(c2[5:7], 16) * i) / 600)
        draw.line([(0, i), (800, i)], fill=(r, g, b))

    # 窗户装饰
    draw.rectangle([200, 100, 350, 350], outline="white", width=2)
    draw.rectangle([450, 100, 600, 350], outline="white", width=2)
    draw.line([275, 100, 275, 350], fill="white", width=1)
    draw.line([200, 225, 350, 225], fill="white", width=1)

    draw_centered_text(draw, label, 400, FONT, 800)
    img.save(os.path.join(OUTPUT_DIR, f"{asset_id}.png"), "PNG")
    print(f"  Generated background: {asset_id}")

# 角色立绘 — 带颜色
SPRITE_COLORS = {
    "linxia":   ("#FF6B8A", "#4A90D9", "林夏"),
    "guyan":    ("#4A90D9", "#FF8C42", "顾言"),
    "teacher": ("#8B7E6B", "#B8C5D6", "陈老师"),
}

EXPRESSIONS = ["normal", "smile", "sad", "surprised", "crying"]
for char_key, (color1, color2, label) in SPRITE_COLORS.items():
    for expr in EXPRESSIONS:
        asset_id = f"sprite_{char_key}_{expr}"
        img = Image.new("RGBA", (400, 600), (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)

        # 身体轮廓
        cx, cy = 200, 180
        r = 60
        draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=color1)

        # 身体
        body_top = cy + r
        draw.rectangle([cx - 50, body_top, cx + 50, 400], fill=color2)

        # 根据表情画眼睛和嘴
        eye_y = cy + 10
        if expr == "smile":
            draw.arc([cx - 25, eye_y - 8, cx - 8, eye_y + 4], 0, 180, fill="white", width=3)
            draw.arc([cx + 8, eye_y - 8, cx + 25, eye_y + 4], 0, 180, fill="white", width=3)
            draw.arc([cx - 15, cy + 35, cx + 15, cy + 50], 0, 180, fill="white", width=2)
        elif expr == "sad":
            draw.arc([cx - 25, eye_y - 4, cx - 8, eye_y + 8], 180, 360, fill="white", width=3)
            draw.arc([cx + 8, eye_y - 4, cx + 25, eye_y + 8], 180, 360, fill="white", width=3)
            draw.arc([cx - 15, cy + 40, cx + 15, cy + 50], 180, 360, fill="white", width=2)
        elif expr == "surprised":
            draw.ellipse([cx - 20, eye_y - 6, cx - 10, eye_y + 6], fill="white")
            draw.ellipse([cx + 10, eye_y - 6, cx + 20, eye_y + 6], fill="white")
            draw.ellipse([cx - 5, cy + 38, cx + 5, cy + 48], fill="white")
        elif expr == "crying":
            draw.arc([cx - 25, eye_y - 4, cx - 8, eye_y + 8], 180, 360, fill="white", width=3)
            draw.arc([cx + 8, eye_y - 4, cx + 25, eye_y + 8], 180, 360, fill="white", width=3)
            # tears
            draw.line([cx - 18, eye_y + 8, cx - 22, eye_y + 30], fill="#87CEEB", width=2)
            draw.line([cx + 18, eye_y + 8, cx + 22, eye_y + 30], fill="#87CEEB", width=2)
            draw.arc([cx - 12, cy + 35, cx + 12, cy + 48], 0, 360, fill="white", width=2)
        else:  # normal
            draw.ellipse([cx - 20, eye_y - 4, cx - 10, eye_y + 4], fill="white")
            draw.ellipse([cx + 10, eye_y - 4, cx + 20, eye_y + 4], fill="white")
            draw.line([cx - 10, cy + 42, cx + 10, cy + 42], fill="white", width=2)

        # 头发（简单半圆）
        draw.arc([cx - 65, cy - 65, cx + 65, cy + 5], 180, 360, fill="#2C1810", width=8)

        draw_centered_text(draw, f"{label} ({expr})", 460, FONT, 400)
        img.save(os.path.join(OUTPUT_DIR, f"{asset_id}.png"), "PNG")
        print(f"  Generated sprite: {asset_id}")

# 生成 BGM 占位文件（简短 silent ogg 不现实，生成说明文本）
bgm_dir = os.path.join(ASSETS_BASE, PROJECT_ID, "assets", "bgm")
os.makedirs(bgm_dir, exist_ok=True)
for bgm in BUILT_IN_BGMS:
    readme = os.path.join(bgm_dir, f"{bgm['id']}.txt")
    with open(readme, "w", encoding="utf-8") as f:
        f.write(f"Placeholder for BGM: {bgm['name']}\n{bgm['description']}\n")
    print(f"  Generated BGM placeholder: {bgm['id']}")

print(f"\nDone! {len(BACKGROUNDS)} backgrounds, {len(SPRITE_COLORS) * len(EXPRESSIONS)} sprites, {len(BUILT_IN_BGMS)} BGM placeholders.")
print(f"Output: {OUTPUT_DIR}")
