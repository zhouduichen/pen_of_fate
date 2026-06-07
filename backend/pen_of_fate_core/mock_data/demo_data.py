"""Mock 数据 — 一套完整 demo"""
import uuid
import json

PROJECT_ID = "demo-project-001"

MOCK_SOURCE_TEXT = """春日的阳光洒进教室，林夏坐在窗边，目光望向操场上奔跑的同学们。
"转学第一天，希望一切顺利。"她轻声自语。

门被推开，一个男生走了进来。"你好，我是班长顾言。有什么需要帮忙的吗？"
林夏抬起头，微微一笑："谢谢，我叫林夏。"
那一刻，顾言觉得窗外的阳光格外耀眼。

放学后的天台，微风拂过两人的发梢。
"其实……我一直在找你。"顾言突然说道。
林夏愣住了："什么意思？"
"三年前，在海边城市，你救过一个溺水的男孩吗？"
林夏的记忆被拉回那个夏天。她确实救过一个男孩，但那之后她就搬家了。
"那个男孩……是我。"顾言的眼中闪烁着光芒。
林夏张了张嘴，一时不知该说什么。

教室里的日常相处，两人渐渐熟悉。林夏发现顾言是个细心而温柔的人，顾言也被林夏的坚强和善良吸引。
然而一封来自国外的信打破了平静——林夏的母亲病重，她可能需要再次转学。

"我会等你的。"顾言在天台上说道。
"如果我不回来了呢？"
"那我就去找你。"
林夏笑了，泪水在眼眶中打转。
"三年后，如果我们都还记得彼此，就在今天这个天台，这个时间见面吧。"
"""


def mock_story_bible():
    return {
        "title": "夏日约定的旋律",
        "type": "校园恋爱",
        "tone": "温暖治愈",
        "worldview": "现代中国高中校园，沿海城市",
        "synopsis": "转学生林夏在新的学校遇到了班长顾言，发现他就是自己三年前救过的男孩。两人在日常相处中渐生情愫，但一封来自国外的信件让林夏面临再次转学的抉择。最终他们许下三年之约，各自成长后重逢。",
        "chapters": [
            {"id": "ch_1", "title": "转学之日", "summary": "林夏转学第一天，与顾言在教室相遇"},
            {"id": "ch_2", "title": "天台重逢", "summary": "在天台上，顾言认出林夏就是当年救他的人"},
            {"id": "ch_3", "title": "日常之心", "summary": "两人在日常相处中逐渐亲近"},
            {"id": "ch_4", "title": "远方的信", "summary": "林夏收到母亲病重的消息，面临抉择"},
            {"id": "ch_5", "title": "三年之约", "summary": "在天台许下约定，各自踏上新的旅程"},
        ],
        "endings": [
            {"id": "ending_happy", "title": "重逢", "summary": "三年后两人如约在天台重逢"},
        ],
    }


def mock_character_bible():
    return [
        {
            "id": "char_linxia",
            "name": "林夏",
            "importance": 0.95,
            "role": "女主角",
            "personality": "温柔坚强、外柔内刚、善解人意",
            "appearance": "黑长直发，琥珀色眼眸，身材纤细，常穿白色衬衫",
            "speaking_style": "语气温和，偶尔带着俏皮",
            "voice_suggestion": "清亮温柔少女音",
            "relations": [{"target_id": "char_guyan", "relation": "救命恩人→恋人"}],
        },
        {
            "id": "char_guyan",
            "name": "顾言",
            "importance": 0.92,
            "role": "男主角",
            "personality": "细心温柔、责任感强、表面冷静内心热情",
            "appearance": "清秀帅气，身材高挑，戴细框眼镜",
            "speaking_style": "沉稳有礼，偶尔害羞",
            "voice_suggestion": "清澈少年音",
            "relations": [{"target_id": "char_linxia", "relation": "被救者→恋人"}],
        },
        {
            "id": "char_teacher",
            "name": "陈老师",
            "importance": 0.3,
            "role": "配角",
            "personality": "温和负责的班主任",
            "appearance": "三十多岁，戴眼镜的女教师",
            "speaking_style": "亲切和蔼",
            "voice_suggestion": "温柔成熟女声",
            "relations": [],
        },
    ]


def mock_scene_bible():
    return [
        {
            "id": "scene_classroom",
            "name": "教室",
            "frequency": "high",
            "importance": 0.9,
            "visual": "阳光充足的教室，窗边有一排座位，黑板上有粉笔字",
            "atmosphere": "明亮温暖",
            "variants": ["afternoon", "sunset"],
        },
        {
            "id": "scene_rooftop",
            "name": "天台",
            "frequency": "high",
            "importance": 0.95,
            "visual": "开阔的天台，能看到远处的大海和城市，有围栏和长椅",
            "atmosphere": "微风拂面，宁静浪漫",
            "variants": ["afternoon", "sunset", "night"],
        },
        {
            "id": "scene_hallway",
            "name": "走廊",
            "frequency": "medium",
            "importance": 0.5,
            "visual": "教学楼的走廊，阳光从窗户洒进来",
            "atmosphere": "安静平和",
            "variants": ["afternoon"],
        },
    ]


def mock_emotion_bible():
    return {
        "nodes": [
            {"node_id": "node_001", "emotion": "daily", "intensity": 0.3, "expression": "normal"},
            {"node_id": "node_002", "emotion": "happy", "intensity": 0.6, "expression": "smile"},
            {"node_id": "node_003", "emotion": "surprise", "intensity": 0.7, "expression": "surprised"},
            {"node_id": "node_004", "emotion": "romantic", "intensity": 0.8, "expression": "shy"},
            {"node_id": "node_005", "emotion": "daily", "intensity": 0.4, "expression": "normal"},
            {"node_id": "node_006", "emotion": "sad", "intensity": 0.7, "expression": "sad"},
            {"node_id": "node_007", "emotion": "romantic", "intensity": 0.9, "expression": "crying"},
            {"node_id": "node_008", "emotion": "happy", "intensity": 0.8, "expression": "smile"},
        ],
        "basic_tags": ["daily", "happy", "romantic", "sad", "tense", "mystery", "ending"],
    }


def mock_gamescript():
    return {
        "nodes": [
            {
                "id": "node_001",
                "chapter_id": "ch_1",
                "scene_id": "scene_classroom",
                "background_ref": "bg_classroom_afternoon",
                "bgm_ref": "bgm_daily_01",
                "lines": [
                    {"id": "line_001", "character_id": "", "text": "春日的阳光洒进教室，新学期的第一天。", "emotion": "daily"},
                    {"id": "line_002", "character_id": "char_linxia", "text": "（轻声）转学第一天，希望一切顺利。", "emotion": "daily", "expression": "normal"},
                    {"id": "line_003", "character_id": "", "text": "门被推开，一个男生走了进来。", "emotion": "daily"},
                ],
                "choices": [],
            },
            {
                "id": "node_002",
                "chapter_id": "ch_1",
                "scene_id": "scene_classroom",
                "background_ref": "bg_classroom_afternoon",
                "bgm_ref": "bgm_daily_01",
                "lines": [
                    {"id": "line_004", "character_id": "char_guyan", "text": "你好，我是班长顾言。有什么需要帮忙的吗？", "emotion": "daily", "expression": "normal"},
                    {"id": "line_005", "character_id": "char_linxia", "text": "谢谢，我叫林夏。", "emotion": "happy", "expression": "smile"},
                    {"id": "line_006", "character_id": "", "text": "那一刻，顾言觉得窗外的阳光格外耀眼。", "emotion": "romantic"},
                ],
                "choices": [
                    {"id": "choice_001", "text": "主动交谈", "target_node_id": "node_003"},
                    {"id": "choice_002", "text": "默默回到座位", "target_node_id": "node_004"},
                ],
            },
            {
                "id": "node_003",
                "chapter_id": "ch_1",
                "scene_id": "scene_rooftop",
                "background_ref": "bg_rooftop_afternoon",
                "bgm_ref": "bgm_romantic_01",
                "lines": [
                    {"id": "line_007", "character_id": "", "text": "放学后的天台，微风拂过两人的发梢。", "emotion": "romantic"},
                    {"id": "line_008", "character_id": "char_guyan", "text": "其实……我一直在找你。", "emotion": "romantic", "expression": "normal"},
                    {"id": "line_009", "character_id": "char_linxia", "text": "什么意思？", "emotion": "surprise", "expression": "surprised"},
                    {"id": "line_010", "character_id": "char_guyan", "text": "三年前，在海边城市，你救过一个溺水的男孩吗？", "emotion": "romantic", "expression": "normal"},
                    {"id": "line_011", "character_id": "", "text": "林夏的记忆被拉回那个夏天。", "emotion": "surprise"},
                    {"id": "line_012", "character_id": "char_linxia", "text": "那个男孩……是你？", "emotion": "surprise", "expression": "surprised"},
                    {"id": "line_013", "character_id": "char_guyan", "text": "嗯，是我。", "emotion": "happy", "expression": "smile"},
                ],
                "choices": [
                    {"id": "choice_002", "text": "走近他", "target_node_id": "node_005"},
                    {"id": "choice_003", "text": "低头沉默", "target_node_id": "node_004"},
                ],
            },
            {
                "id": "node_004",
                "chapter_id": "ch_1",
                "scene_id": "scene_classroom",
                "background_ref": "bg_classroom_afternoon",
                "bgm_ref": "bgm_daily_01",
                "lines": [
                    {"id": "line_014", "character_id": "", "text": "两人各自回到座位，但心中都泛起了涟漪。", "emotion": "romantic"},
                ],
                "choices": [],
            },
            {
                "id": "node_005",
                "chapter_id": "ch_2",
                "scene_id": "scene_rooftop",
                "background_ref": "bg_rooftop_sunset",
                "bgm_ref": "bgm_romantic_01",
                "lines": [
                    {"id": "line_015", "character_id": "char_linxia", "text": "真没想到……会在这里遇见你。", "emotion": "happy", "expression": "smile"},
                    {"id": "line_016", "character_id": "char_guyan", "text": "这次，我不会再让你离开了。", "emotion": "romantic", "expression": "normal"},
                    {"id": "line_017", "character_id": "", "text": "夕阳将两人的影子拉得很长很长。", "emotion": "romantic"},
                ],
                "choices": [
                    {"id": "choice_004", "text": "握住他的手", "target_node_id": "node_006"},
                ],
            },
            {
                "id": "node_006",
                "chapter_id": "ch_3",
                "scene_id": "scene_classroom",
                "background_ref": "bg_classroom_afternoon",
                "bgm_ref": "bgm_daily_01",
                "lines": [
                    {"id": "line_018", "character_id": "", "text": "接下来的日子，两人越来越亲近。", "emotion": "daily"},
                    {"id": "line_019", "character_id": "char_linxia", "text": "顾言，这道题我不会，能教教我吗？", "emotion": "happy", "expression": "smile"},
                    {"id": "line_020", "character_id": "char_guyan", "text": "当然可以。你看，这里应该这样解……", "emotion": "daily", "expression": "normal"},
                ],
                "choices": [],
            },
            {
                "id": "node_007",
                "chapter_id": "ch_4",
                "scene_id": "scene_hallway",
                "background_ref": "bg_hallway_afternoon",
                "bgm_ref": "bgm_sad_01",
                "lines": [
                    {"id": "line_021", "character_id": "", "text": "一封来自国外的信打破了平静。", "emotion": "sad"},
                    {"id": "line_022", "character_id": "char_linxia", "text": "妈妈病重了……我可能需要回去。", "emotion": "sad", "expression": "sad"},
                ],
                "choices": [
                    {"id": "choice_005", "text": "去天台找他", "target_node_id": "node_008"},
                ],
            },
            {
                "id": "node_008",
                "chapter_id": "ch_5",
                "scene_id": "scene_rooftop",
                "background_ref": "bg_rooftop_sunset",
                "bgm_ref": "bgm_romantic_01",
                "lines": [
                    {"id": "line_023", "character_id": "char_linxia", "text": "我要走了……", "emotion": "sad", "expression": "sad"},
                    {"id": "line_024", "character_id": "char_guyan", "text": "我会等你的。", "emotion": "romantic", "expression": "normal"},
                    {"id": "line_025", "character_id": "char_linxia", "text": "如果我不回来了呢？", "emotion": "sad", "expression": "sad"},
                    {"id": "line_026", "character_id": "char_guyan", "text": "那我就去找你。", "emotion": "romantic", "expression": "smile"},
                    {"id": "line_027", "character_id": "", "text": "林夏笑了，泪水在眼眶中打转。", "emotion": "romantic"},
                    {"id": "line_028", "character_id": "char_linxia", "text": "三年后，如果我们都还记得彼此——就在今天这个天台，这个时间见面吧。", "emotion": "romantic", "expression": "crying"},
                    {"id": "line_029", "character_id": "char_guyan", "text": "一言为定。", "emotion": "happy", "expression": "smile"},
                ],
                "choices": [],
            },
        ],
        "metadata": {
            "title": "夏日约定的旋律",
            "version": "1.0",
            "total_nodes": 8,
            "total_lines": 29,
        },
    }


MOCK_ASSETS = {
    "bg_classroom_afternoon": {"asset_type": "background", "owner_type": "scene", "owner_id": "scene_classroom"},
    "bg_rooftop_afternoon": {"asset_type": "background", "owner_type": "scene", "owner_id": "scene_rooftop"},
    "bg_rooftop_sunset": {"asset_type": "background", "owner_type": "scene", "owner_id": "scene_rooftop"},
    "bg_hallway_afternoon": {"asset_type": "background", "owner_type": "scene", "owner_id": "scene_hallway"},
    "sprite_linxia_normal": {"asset_type": "character_sprite", "owner_type": "character", "owner_id": "char_linxia"},
    "sprite_linxia_smile": {"asset_type": "character_sprite", "owner_type": "character", "owner_id": "char_linxia"},
    "sprite_linxia_sad": {"asset_type": "character_sprite", "owner_type": "character", "owner_id": "char_linxia"},
    "sprite_linxia_surprised": {"asset_type": "character_sprite", "owner_type": "character", "owner_id": "char_linxia"},
    "sprite_linxia_crying": {"asset_type": "character_sprite", "owner_type": "character", "owner_id": "char_linxia"},
    "sprite_guyan_normal": {"asset_type": "character_sprite", "owner_type": "character", "owner_id": "char_guyan"},
    "sprite_guyan_smile": {"asset_type": "character_sprite", "owner_type": "character", "owner_id": "char_guyan"},
    "sprite_teacher_normal": {"asset_type": "character_sprite", "owner_type": "character", "owner_id": "char_teacher"},
    "bgm_daily_01": {"asset_type": "bgm", "owner_type": "emotion", "owner_id": "daily"},
    "bgm_romantic_01": {"asset_type": "bgm", "owner_type": "emotion", "owner_id": "romantic"},
    "bgm_sad_01": {"asset_type": "bgm", "owner_type": "emotion", "owner_id": "sad"},
}
