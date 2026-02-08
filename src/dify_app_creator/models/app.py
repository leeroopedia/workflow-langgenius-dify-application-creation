"""Application data models mirroring Dify's API schema."""

from __future__ import annotations

import enum
from dataclasses import dataclass, field
from typing import Any


class AppMode(str, enum.Enum):
    """Application types available in Dify.

    Each mode provides a different interaction pattern:
    - CHAT: Multi-turn conversational interface
    - COMPLETION: Single-turn text generation
    - WORKFLOW: Visual automation builder for multi-step processes
    - ADVANCED_CHAT: Workflow-enhanced multi-turn chat
    - AGENT_CHAT: Autonomous reasoning with tool use
    """

    CHAT = "chat"
    COMPLETION = "completion"
    WORKFLOW = "workflow"
    ADVANCED_CHAT = "advanced-chat"
    AGENT_CHAT = "agent-chat"


class DSLImportStatus(str, enum.Enum):
    """Status of a DSL import operation."""

    COMPLETED = "completed"
    COMPLETED_WITH_WARNINGS = "completed_with_warnings"
    PENDING = "pending"
    FAILED = "failed"


@dataclass
class PromptVariable:
    """A variable that can be inserted into prompts.

    Attributes:
        key: Variable identifier used in the prompt template (e.g. ``{{name}}``).
        name: Human-readable label.
        type: One of ``"string"``, ``"number"``, or ``"select"``.
        required: Whether the variable must be provided at runtime.
        options: Allowed values when type is ``"select"``.
        max_length: Maximum character length for string variables.
    """

    key: str
    name: str
    type: str = "string"
    required: bool = True
    options: list[str] | None = None
    max_length: int | None = None

    def to_dict(self) -> dict[str, Any]:
        result: dict[str, Any] = {
            "key": self.key,
            "name": self.name,
            "type": self.type,
            "required": self.required,
        }
        if self.options is not None:
            result["options"] = self.options
        if self.max_length is not None:
            result["max_length"] = self.max_length
        return result


@dataclass
class CompletionParams:
    """LLM generation parameters.

    Attributes:
        max_tokens: Maximum tokens in the generated response.
        temperature: Sampling temperature (0-2). Higher = more random.
        top_p: Nucleus sampling threshold (0-1).
        presence_penalty: Penalise tokens already present (-2 to 2).
        frequency_penalty: Penalise frequent tokens (-2 to 2).
        stop: Stop sequences that halt generation.
    """

    max_tokens: int = 512
    temperature: float = 0.7
    top_p: float = 1.0
    presence_penalty: float = 0.0
    frequency_penalty: float = 0.0
    stop: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        result: dict[str, Any] = {
            "max_tokens": self.max_tokens,
            "temperature": self.temperature,
            "top_p": self.top_p,
            "presence_penalty": self.presence_penalty,
            "frequency_penalty": self.frequency_penalty,
        }
        if self.stop:
            result["stop"] = self.stop
        return result


@dataclass
class ModelConfig:
    """Model and prompt configuration for a Dify application.

    Attributes:
        provider: LLM provider name (e.g. ``"openai"``, ``"anthropic"``).
        model_id: Specific model identifier (e.g. ``"gpt-4"``).
        mode: Model interaction mode — ``"chat"`` or ``"completion"``.
        prompt_template: System prompt / pre-prompt text.
        prompt_variables: Dynamic variables used in the prompt.
        completion_params: Generation parameters.
        opening_statement: Greeting message shown at conversation start.
        suggested_questions: Starter questions presented to the user.
    """

    provider: str = "openai"
    model_id: str = "gpt-4"
    mode: str = "chat"
    prompt_template: str = ""
    prompt_variables: list[PromptVariable] = field(default_factory=list)
    completion_params: CompletionParams = field(default_factory=CompletionParams)
    opening_statement: str = ""
    suggested_questions: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return {
            "provider": self.provider,
            "model_id": self.model_id,
            "mode": self.mode,
            "configs": {
                "prompt_template": self.prompt_template,
                "prompt_variables": [v.to_dict() for v in self.prompt_variables],
            },
            "opening_statement": self.opening_statement,
            "suggested_questions": self.suggested_questions,
            "completion_params": self.completion_params.to_dict(),
        }


@dataclass
class FeatureConfig:
    """Optional feature toggles for a Dify application.

    Attributes:
        more_like_this: Generate alternative completions.
        suggested_questions_after_answer: Auto-suggest follow-up questions.
        speech_to_text: Enable audio input transcription.
        text_to_speech: Enable audio response generation.
        citation: Show source citations from knowledge bases.
        moderation: Enable content moderation filtering.
        annotation_reply: Enable cached high-quality response matching.
    """

    more_like_this: bool = False
    suggested_questions_after_answer: bool = False
    speech_to_text: bool = False
    text_to_speech: bool = False
    text_to_speech_voice: str = ""
    text_to_speech_language: str = ""
    citation: bool = False
    moderation: bool = False
    annotation_reply: bool = False

    def to_dict(self) -> dict[str, Any]:
        result: dict[str, Any] = {
            "more_like_this": {"enabled": self.more_like_this},
            "suggested_questions_after_answer": {"enabled": self.suggested_questions_after_answer},
            "speech_to_text": {"enabled": self.speech_to_text},
            "text_to_speech": {"enabled": self.text_to_speech},
            "retriever_resource": {"enabled": self.citation},
            "sensitive_word_avoidance": {"enabled": self.moderation},
        }
        if self.text_to_speech:
            result["text_to_speech"]["voice"] = self.text_to_speech_voice
            result["text_to_speech"]["language"] = self.text_to_speech_language
        return result


@dataclass
class DSLImportRequest:
    """Request payload for importing a DSL (YAML) application definition.

    Provide either ``yaml_content`` or ``yaml_url``, not both.

    Attributes:
        mode: Import mode — ``"yaml-content"`` or ``"yaml-url"``.
        yaml_content: Inline YAML string.
        yaml_url: URL pointing to a YAML file.
        name: Override the app name from the DSL.
        description: Override the app description from the DSL.
    """

    mode: str = "yaml-content"
    yaml_content: str | None = None
    yaml_url: str | None = None
    name: str | None = None
    description: str | None = None

    def to_dict(self) -> dict[str, Any]:
        result: dict[str, Any] = {"mode": self.mode}
        if self.yaml_content is not None:
            result["yaml_content"] = self.yaml_content
        if self.yaml_url is not None:
            result["yaml_url"] = self.yaml_url
        if self.name is not None:
            result["name"] = self.name
        if self.description is not None:
            result["description"] = self.description
        return result


@dataclass
class DSLImportResponse:
    """Response from a DSL import operation."""

    id: str = ""
    status: str = ""
    app_id: str | None = None
    app_mode: str | None = None
    imported_dsl_version: str | None = None
    current_dsl_version: str | None = None

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> DSLImportResponse:
        return cls(
            id=data.get("id", ""),
            status=data.get("status", ""),
            app_id=data.get("app_id"),
            app_mode=data.get("app_mode"),
            imported_dsl_version=data.get("imported_dsl_version"),
            current_dsl_version=data.get("current_dsl_version"),
        )


@dataclass
class AppDetail:
    """Detailed information about a Dify application."""

    id: str = ""
    name: str = ""
    description: str = ""
    mode: str = ""
    enable_site: bool = False
    enable_api: bool = False
    api_base_url: str = ""
    model_config: dict[str, Any] = field(default_factory=dict)
    site: dict[str, Any] = field(default_factory=dict)
    created_at: int = 0
    updated_at: int = 0

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> AppDetail:
        return cls(
            id=data.get("id", ""),
            name=data.get("name", ""),
            description=data.get("description", ""),
            mode=data.get("mode", ""),
            enable_site=data.get("enable_site", False),
            enable_api=data.get("enable_api", False),
            api_base_url=data.get("api_base_url", ""),
            model_config=data.get("model_config", {}),
            site=data.get("site", {}),
            created_at=data.get("created_at", 0),
            updated_at=data.get("updated_at", 0),
        )

    def __repr__(self) -> str:
        return f"AppDetail(id={self.id!r}, name={self.name!r}, mode={self.mode!r})"


@dataclass
class AppTemplate:
    """A pre-built application template."""

    name: str = ""
    description: str = ""
    mode: str = ""

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> AppTemplate:
        return cls(
            name=data.get("name", ""),
            description=data.get("description", ""),
            mode=data.get("mode", ""),
        )
