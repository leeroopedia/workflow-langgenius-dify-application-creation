"""Model and prompt configuration API endpoints.

Covers Step 3 (Model and Prompt Configuration) and Step 4 (Feature Configuration)
of the workflow.
"""

from __future__ import annotations

import logging
from typing import Any

from dify_app_creator.api.base import DifyAPIClient
from dify_app_creator.models.app import FeatureConfig, ModelConfig

logger = logging.getLogger(__name__)


class ModelConfigAPI:
    """Configure models, prompts, and features for a Dify application.

    Args:
        client: Authenticated HTTP client.
    """

    def __init__(self, client: DifyAPIClient) -> None:
        self._client = client

    def update_model_config(
        self,
        app_id: str,
        model_config: ModelConfig,
        features: FeatureConfig | None = None,
    ) -> dict[str, Any]:
        """Push a full model and prompt configuration to an application.

        Combines Step 3 (model/prompt setup) and Step 4 (feature toggles).

        Args:
            app_id: Application identifier.
            model_config: Model, prompt, and parameter settings.
            features: Optional feature toggle overrides.

        Returns:
            Raw API response.
        """
        body = model_config.to_dict()
        if features:
            body.update(features.to_dict())
        logger.info(
            "Updating model config for app %s (provider=%s, model=%s)",
            app_id, model_config.provider, model_config.model_id,
        )
        return self._client.post(
            f"apps/{app_id}/model-config",
            body=body,
        )

    def get_model_parameters(self, provider: str, model_id: str) -> list[dict[str, Any]]:
        """Fetch parameter rules for a specific model.

        Args:
            provider: Model provider name (e.g. ``"openai"``).
            model_id: Model identifier (e.g. ``"gpt-4"``).

        Returns:
            List of parameter rule definitions.
        """
        data = self._client.get(
            f"workspaces/current/model-providers/{provider}/models/parameter-rules",
            params={"model": model_id},
        )
        return data.get("data", [])

    def get_prompt_template(
        self,
        app_mode: str,
        model_mode: str,
        model_name: str,
        has_context: bool = False,
    ) -> dict[str, Any]:
        """Fetch a default prompt template for the given configuration.

        Args:
            app_mode: Application mode (e.g. ``"chat"``).
            model_mode: Model mode (``"chat"`` or ``"completion"``).
            model_name: Model identifier.
            has_context: Whether a knowledge base is attached.

        Returns:
            Template containing ``chat_prompt_config`` and ``completion_prompt_config``.
        """
        return self._client.get(
            "/app/prompt-templates",
            params={
                "app_mode": app_mode,
                "model_mode": model_mode,
                "model_name": model_name,
                "has_context": str(has_context).lower(),
            },
        )
