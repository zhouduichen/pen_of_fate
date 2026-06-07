"""ComfyUI adapter tests."""

from pen_of_fate_core.adapters.comfyui_adapter import (
    build_api_prompt_from_workflow,
    compose_character_prompt,
    patch_api_prompt,
)


def _mini_workflow():
    return {
        "nodes": [
            {
                "id": 1,
                "type": "CLIPTextEncode",
                "inputs": [{"name": "text", "widget": {"name": "text"}, "link": None}],
                "outputs": [{"name": "CONDITIONING", "links": [10]}],
                "widgets_values": ["old positive"],
            },
            {
                "id": 2,
                "type": "CLIPTextEncode",
                "inputs": [{"name": "text", "widget": {"name": "text"}, "link": None}],
                "outputs": [{"name": "CONDITIONING", "links": [11]}],
                "widgets_values": ["old negative"],
            },
            {
                "id": 3,
                "type": "KSampler",
                "inputs": [
                    {"name": "model", "link": 12},
                    {"name": "positive", "link": 10},
                    {"name": "negative", "link": 11},
                    {"name": "latent_image", "link": 13},
                    {"name": "seed", "widget": {"name": "seed"}, "link": None},
                    {"name": "steps", "widget": {"name": "steps"}, "link": None},
                    {"name": "cfg", "widget": {"name": "cfg"}, "link": None},
                    {"name": "sampler_name", "widget": {"name": "sampler_name"}, "link": None},
                    {"name": "scheduler", "widget": {"name": "scheduler"}, "link": None},
                    {"name": "denoise", "widget": {"name": "denoise"}, "link": None},
                ],
                "widgets_values": [123, "randomize", 20, 7.5, "euler", "normal", 0.8],
            },
            {
                "id": 4,
                "type": "LoadImage",
                "inputs": [
                    {"name": "image", "widget": {"name": "image"}, "link": None},
                    {"name": "upload", "widget": {"name": "upload"}, "link": None},
                ],
                "widgets_values": ["old.png", "image"],
            },
            {
                "id": 5,
                "type": "SaveImage",
                "inputs": [
                    {"name": "images", "link": 14},
                    {"name": "filename_prefix", "widget": {"name": "filename_prefix"}, "link": None},
                ],
                "widgets_values": ["ComfyUI"],
            },
        ],
        "links": [
            [10, 1, 0, 3, 1, "CONDITIONING"],
            [11, 2, 0, 3, 2, "CONDITIONING"],
            [12, 99, 0, 3, 0, "MODEL"],
            [13, 98, 0, 3, 3, "LATENT"],
            [14, 97, 0, 5, 0, "IMAGE"],
        ],
    }


def test_build_api_prompt_from_ui_workflow_preserves_links_and_widget_inputs():
    prompt = build_api_prompt_from_workflow(_mini_workflow())

    assert prompt["3"]["class_type"] == "KSampler"
    assert prompt["3"]["inputs"]["positive"] == ["1", 0]
    assert prompt["3"]["inputs"]["negative"] == ["2", 0]
    assert prompt["3"]["inputs"]["seed"] == 123
    assert prompt["3"]["inputs"]["steps"] == 20
    assert prompt["3"]["inputs"]["cfg"] == 7.5
    assert prompt["3"]["inputs"]["denoise"] == 0.8
    assert prompt["4"]["inputs"] == {"image": "old.png"}


def test_patch_api_prompt_updates_text_image_and_output_nodes():
    prompt = build_api_prompt_from_workflow(_mini_workflow())

    patch_api_prompt(
        prompt,
        positive_prompt="new clothing prompt",
        negative_prompt="new negative",
        load_image_name="reference.png",
        output_prefix="pen_of_fate/char_akari",
    )

    assert prompt["1"]["inputs"]["text"] == "new clothing prompt"
    assert prompt["2"]["inputs"]["text"] == "new negative"
    assert prompt["4"]["inputs"]["image"] == "reference.png"
    assert prompt["5"]["inputs"]["filename_prefix"] == "pen_of_fate/char_akari"


def test_compose_character_prompt_uses_active_text_analysis_and_outfit_request():
    prompt = compose_character_prompt(
        story={"title": "夏日约定", "tone": "温柔校园恋爱"},
        characters=[
            {
                "id": "char_akari",
                "name": "明里",
                "personality": "认真、害羞",
                "appearance": "黑色长发，蓝色眼睛",
            }
        ],
        character_id="char_akari",
        outfit_request="白色连衣裙，浅蓝丝带",
        extra_prompt="站姿自然",
    )

    assert "明里" in prompt
    assert "黑色长发" in prompt
    assert "白色连衣裙" in prompt
    assert "visual novel character sprite" in prompt
