"""High-level orchestrator for the Dify Application Creation workflow.

This module ties together the 7 workflow steps into a single facade:

1. App Type Selection
2. App Initialization (create or import)
3. Model and Prompt Configuration
4. Feature Configuration
5. Debug and Preview
6. Deployment and API Access
7. Monitoring and Optimization
"""

from __future__ import annotations

import logging
from typing import Any, Callable, Iterator

from dify_app_creator.api.apps import AppsAPI
from dify_app_creator.api.base import DifyAPIClient
from dify_app_creator.api.debug import DebugAPI
from dify_app_creator.api.deployment import DeploymentAPI
from dify_app_creator.api.model_config import ModelConfigAPI
from dify_app_creator.api.monitoring import MonitoringAPI
from dify_app_creator.models.app import (
    AppDetail,
    AppMode,
    DSLImportRequest,
    DSLImportResponse,
    FeatureConfig,
    ModelConfig,
)

logger = logging.getLogger(__name__)


class DifyAppCreator:
    """End-to-end orchestrator for Dify application creation and management.

    Provides a unified interface to all 7 steps of the application lifecycle
    workflow. Each step's functionality is also accessible through the
    dedicated sub-API attributes (``apps``, ``model_config``, ``debug``,
    ``deployment``, ``monitoring``).

    Args:
        base_url: Root URL of the Dify console API
            (e.g. ``"http://localhost/console/api"``).
        api_key: Console API key or access token.
        timeout: Default HTTP request timeout in seconds.

    Example::

        creator = DifyAppCreator(
            base_url="http://localhost/console/api",
            api_key="your-console-api-key",
        )

        # Step 1-2: Create a chatbot
        app = creator.create_app("My Chatbot", AppMode.CHAT)

        # Step 3-4: Configure model and features
        config = ModelConfig(provider="openai", model_id="gpt-4")
        creator.configure_model(app.id, config)

        # Step 5: Test it
        response = creator.debug_chat(app.id, "Hello!")
        print(response)

        # Step 6: Deploy
        creator.deploy(app.id)
    """

    def __init__(self, base_url: str, api_key: str, timeout: int = 30) -> None:
        self._client = DifyAPIClient(base_url, api_key, timeout)
        self.apps = AppsAPI(self._client)
        self.model_config = ModelConfigAPI(self._client)
        self.debug = DebugAPI(self._client)
        self.deployment = DeploymentAPI(self._client)
        self.monitoring = MonitoringAPI(self._client)

    # ── Step 1 & 2: App Type Selection and Initialization ──

    def create_app(
        self,
        name: str,
        mode: AppMode | str,
        *,
        description: str = "",
        icon: str = "",
        icon_type: str = "emoji",
        icon_background: str = "#FFEAD5",
    ) -> AppDetail:
        """Create a new application from scratch (Steps 1-2).

        Args:
            name: Application display name.
            mode: Application type — use ``AppMode`` enum or string value.
            description: Optional description.
            icon: Emoji or image file ID.
            icon_type: Icon type — ``"emoji"``, ``"image"``, or ``"link"``.
            icon_background: Hex colour for emoji backgrounds.

        Returns:
            The newly created application.
        """
        mode_value = mode.value if isinstance(mode, AppMode) else mode
        logger.info("Step 1-2: Creating %s app '%s'", mode_value, name)
        return self.apps.create_app(
            name,
            mode_value,
            description=description,
            icon=icon,
            icon_type=icon_type,
            icon_background=icon_background,
        )

    def import_from_dsl(
        self,
        yaml_content: str | None = None,
        yaml_url: str | None = None,
        *,
        name: str | None = None,
        description: str | None = None,
    ) -> DSLImportResponse:
        """Create an application by importing a YAML DSL definition (Step 2).

        Provide either ``yaml_content`` (inline YAML) or ``yaml_url``.

        Args:
            yaml_content: Inline YAML string.
            yaml_url: URL pointing to a YAML file.
            name: Override the app name from the DSL.
            description: Override the description from the DSL.

        Returns:
            Import response with status and app details.
        """
        if yaml_content:
            mode = "yaml-content"
        elif yaml_url:
            mode = "yaml-url"
        else:
            raise ValueError("Provide either yaml_content or yaml_url")

        request = DSLImportRequest(
            mode=mode,
            yaml_content=yaml_content,
            yaml_url=yaml_url,
            name=name,
            description=description,
        )
        logger.info("Step 2: Importing app from DSL (mode=%s)", mode)
        return self.apps.import_dsl(request)

    # ── Step 3 & 4: Model/Prompt Configuration and Features ──

    def configure_model(
        self,
        app_id: str,
        model_config: ModelConfig,
        features: FeatureConfig | None = None,
    ) -> dict[str, Any]:
        """Set the model, prompt, and feature configuration (Steps 3-4).

        Args:
            app_id: Application identifier.
            model_config: Model, prompt, and parameter settings.
            features: Optional feature toggle configuration.

        Returns:
            Raw API response.
        """
        logger.info("Step 3-4: Configuring model for app %s", app_id)
        return self.model_config.update_model_config(app_id, model_config, features)

    # ── Step 5: Debug and Preview ──

    def debug_chat(
        self,
        app_id: str,
        query: str,
        *,
        inputs: dict[str, Any] | None = None,
        conversation_id: str | None = None,
    ) -> str:
        """Send a test chat message and collect the full response (Step 5).

        Args:
            app_id: Application identifier.
            query: Test query text.
            inputs: Variable values for prompt variables.
            conversation_id: Continue an existing conversation.

        Returns:
            Complete response text.
        """
        logger.info("Step 5: Debug chat for app %s", app_id)
        stream = self.debug.send_chat_message(
            app_id,
            query,
            inputs=inputs,
            conversation_id=conversation_id,
        )
        return self.debug.collect_stream_response(stream)

    def debug_completion(
        self,
        app_id: str,
        inputs: dict[str, Any] | None = None,
    ) -> str:
        """Send a test completion request and collect the full response (Step 5).

        Args:
            app_id: Application identifier.
            inputs: Variable values for prompt variables.

        Returns:
            Complete response text.
        """
        logger.info("Step 5: Debug completion for app %s", app_id)
        stream = self.debug.send_completion_message(app_id, inputs=inputs)
        return self.debug.collect_stream_response(stream)

    # ── Step 6: Deployment and API Access ──

    def deploy(
        self,
        app_id: str,
        *,
        enable_api: bool = True,
        enable_site: bool = True,
    ) -> dict[str, Any]:
        """Deploy the application for end users (Step 6).

        Args:
            app_id: Application identifier.
            enable_api: Enable REST API access.
            enable_site: Enable the hosted web application.

        Returns:
            Deployment status information.
        """
        logger.info("Step 6: Deploying app %s (api=%s, site=%s)", app_id, enable_api, enable_site)
        result: dict[str, Any] = {}
        if enable_api:
            result["api"] = self.deployment.enable_api(app_id)
        if enable_site:
            result["site"] = self.deployment.enable_site(app_id)
        return result

    # ── Step 7: Monitoring ──

    def get_statistics(
        self,
        app_id: str,
        start: str | None = None,
        end: str | None = None,
    ) -> dict[str, Any]:
        """Fetch aggregated application statistics (Step 7).

        Args:
            app_id: Application identifier.
            start: Start date in ``YYYY-MM-DD`` format.
            end: End date in ``YYYY-MM-DD`` format.

        Returns:
            Dictionary with ``messages``, ``conversations``, ``end_users``,
            and ``token_costs`` statistics.
        """
        logger.info("Step 7: Fetching statistics for app %s", app_id)
        return {
            "messages": self.monitoring.get_daily_messages(app_id, start, end),
            "conversations": self.monitoring.get_daily_conversations(app_id, start, end),
            "end_users": self.monitoring.get_daily_end_users(app_id, start, end),
            "token_costs": self.monitoring.get_token_costs(app_id, start, end),
        }
