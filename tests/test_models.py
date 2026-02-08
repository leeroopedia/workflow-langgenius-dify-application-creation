"""Tests for data models."""

import pytest

from dify_app_creator.models.app import (
    AppDetail,
    AppMode,
    CompletionParams,
    DSLImportRequest,
    DSLImportResponse,
    FeatureConfig,
    ModelConfig,
    PromptVariable,
)


class TestAppMode:
    def test_enum_values(self) -> None:
        assert AppMode.CHAT.value == "chat"
        assert AppMode.COMPLETION.value == "completion"
        assert AppMode.WORKFLOW.value == "workflow"
        assert AppMode.ADVANCED_CHAT.value == "advanced-chat"
        assert AppMode.AGENT_CHAT.value == "agent-chat"


class TestPromptVariable:
    def test_to_dict_minimal(self) -> None:
        var = PromptVariable(key="name", name="Name")
        result = var.to_dict()
        assert result == {
            "key": "name",
            "name": "Name",
            "type": "string",
            "required": True,
        }

    def test_to_dict_with_options(self) -> None:
        var = PromptVariable(
            key="lang",
            name="Language",
            type="select",
            options=["en", "fr", "de"],
        )
        result = var.to_dict()
        assert result["options"] == ["en", "fr", "de"]
        assert result["type"] == "select"


class TestCompletionParams:
    def test_defaults(self) -> None:
        params = CompletionParams()
        d = params.to_dict()
        assert d["temperature"] == 0.7
        assert d["max_tokens"] == 512
        assert d["top_p"] == 1.0
        assert "stop" not in d

    def test_with_stop_sequences(self) -> None:
        params = CompletionParams(stop=["Q:", "A:"])
        d = params.to_dict()
        assert d["stop"] == ["Q:", "A:"]


class TestModelConfig:
    def test_to_dict_structure(self) -> None:
        config = ModelConfig(
            provider="openai",
            model_id="gpt-4",
            prompt_template="You are a helpful assistant.",
        )
        d = config.to_dict()
        assert d["provider"] == "openai"
        assert d["model_id"] == "gpt-4"
        assert d["configs"]["prompt_template"] == "You are a helpful assistant."
        assert isinstance(d["completion_params"], dict)

    def test_with_variables(self) -> None:
        config = ModelConfig(
            prompt_variables=[
                PromptVariable(key="topic", name="Topic"),
            ],
        )
        d = config.to_dict()
        assert len(d["configs"]["prompt_variables"]) == 1
        assert d["configs"]["prompt_variables"][0]["key"] == "topic"


class TestFeatureConfig:
    def test_defaults_all_disabled(self) -> None:
        features = FeatureConfig()
        d = features.to_dict()
        assert d["more_like_this"]["enabled"] is False
        assert d["speech_to_text"]["enabled"] is False

    def test_enable_citation(self) -> None:
        features = FeatureConfig(citation=True)
        d = features.to_dict()
        assert d["retriever_resource"]["enabled"] is True


class TestDSLImportRequest:
    def test_yaml_content_mode(self) -> None:
        req = DSLImportRequest(mode="yaml-content", yaml_content="app:\n  name: test")
        d = req.to_dict()
        assert d["mode"] == "yaml-content"
        assert d["yaml_content"] == "app:\n  name: test"
        assert "yaml_url" not in d

    def test_yaml_url_mode(self) -> None:
        req = DSLImportRequest(mode="yaml-url", yaml_url="https://example.com/app.yaml")
        d = req.to_dict()
        assert d["mode"] == "yaml-url"
        assert "yaml_content" not in d


class TestDSLImportResponse:
    def test_from_dict(self) -> None:
        data = {
            "id": "import-123",
            "status": "completed",
            "app_id": "app-456",
            "app_mode": "chat",
        }
        resp = DSLImportResponse.from_dict(data)
        assert resp.id == "import-123"
        assert resp.app_id == "app-456"


class TestAppDetail:
    def test_from_dict(self) -> None:
        data = {
            "id": "app-1",
            "name": "Test App",
            "mode": "chat",
            "enable_api": True,
        }
        app = AppDetail.from_dict(data)
        assert app.id == "app-1"
        assert app.name == "Test App"
        assert app.enable_api is True

    def test_repr(self) -> None:
        app = AppDetail(id="abc", name="My App", mode="chat")
        assert "abc" in repr(app)
        assert "My App" in repr(app)
