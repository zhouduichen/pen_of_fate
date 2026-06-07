from pen_of_fate_core.adapters import get_text_adapter
from pen_of_fate_core.adapters.openai_adapter import OpenAIAdapter
from pen_of_fate_core.models import AIConfig
from conftest import TestingSessionLocal


def test_env_deepseek_config_selects_text_adapter(monkeypatch, test_project):
    monkeypatch.setenv("DEEPSEEK_API_KEY", "sk-test-deepseek")
    monkeypatch.setenv("DEEPSEEK_API_BASE", "https://api.deepseek.com")
    monkeypatch.setenv("DEEPSEEK_MODEL", "deepseek-chat")

    db = TestingSessionLocal()
    adapter = get_text_adapter(db, test_project.id)
    db.close()

    assert isinstance(adapter, OpenAIAdapter)
    assert adapter.api_key == "sk-test-deepseek"
    assert adapter.api_base == "https://api.deepseek.com"
    assert adapter.model == "deepseek-chat"


def test_project_ai_config_overrides_env_defaults(monkeypatch, test_project):
    monkeypatch.setenv("DEEPSEEK_API_KEY", "sk-test-deepseek")
    monkeypatch.setenv("DEEPSEEK_API_BASE", "https://api.deepseek.com")
    monkeypatch.setenv("DEEPSEEK_MODEL", "deepseek-chat")

    db = TestingSessionLocal()
    db.add(AIConfig(
        id="ai-config-test",
        project_id=test_project.id,
        provider="custom",
        api_key="sk-project",
        api_base="https://example.test/v1",
        model_name="project-model",
        is_active="active",
    ))
    db.commit()

    adapter = get_text_adapter(db, test_project.id)
    db.close()

    assert isinstance(adapter, OpenAIAdapter)
    assert adapter.api_key == "sk-project"
    assert adapter.api_base == "https://example.test/v1"
    assert adapter.model == "project-model"
