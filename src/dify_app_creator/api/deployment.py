"""Deployment and API access endpoints.

Covers Step 6 (Deployment and API Access) of the workflow.
"""

from __future__ import annotations

import logging
from typing import Any

from dify_app_creator.api.base import DifyAPIClient

logger = logging.getLogger(__name__)


class DeploymentAPI:
    """Manage application deployment: web app, API access, and embed widgets.

    Args:
        client: Authenticated HTTP client.
    """

    def __init__(self, client: DifyAPIClient) -> None:
        self._client = client

    def enable_api(self, app_id: str) -> dict[str, Any]:
        """Enable API access for an application.

        Args:
            app_id: Application identifier.

        Returns:
            Updated application response.
        """
        logger.info("Enabling API for app %s", app_id)
        return self._client.post(
            f"apps/{app_id}/api-enable",
            body={"enable_api": True},
        )

    def disable_api(self, app_id: str) -> dict[str, Any]:
        """Disable API access for an application.

        Args:
            app_id: Application identifier.

        Returns:
            Updated application response.
        """
        logger.info("Disabling API for app %s", app_id)
        return self._client.post(
            f"apps/{app_id}/api-enable",
            body={"enable_api": False},
        )

    def enable_site(self, app_id: str) -> dict[str, Any]:
        """Enable the hosted web app for an application.

        Args:
            app_id: Application identifier.

        Returns:
            Updated application response.
        """
        logger.info("Enabling web app for app %s", app_id)
        return self._client.post(
            f"apps/{app_id}/site-enable",
            body={"enable_site": True},
        )

    def disable_site(self, app_id: str) -> dict[str, Any]:
        """Disable the hosted web app for an application.

        Args:
            app_id: Application identifier.

        Returns:
            Updated application response.
        """
        return self._client.post(
            f"apps/{app_id}/site-enable",
            body={"enable_site": False},
        )

    def update_site_config(self, app_id: str, config: dict[str, Any]) -> dict[str, Any]:
        """Update the web app site configuration (branding, access control, etc.).

        Args:
            app_id: Application identifier.
            config: Site configuration fields to update. Common fields:
                - ``title``: Public display title.
                - ``description``: Site description.
                - ``default_language``: Language code (e.g. ``"en-US"``).
                - ``copyright``: Copyright notice.
                - ``privacy_policy``: Privacy policy URL.
                - ``show_workflow_steps``: Show execution steps.

        Returns:
            Updated application response.
        """
        return self._client.post(f"apps/{app_id}/site", body=config)

    def generate_api_key(self, app_id: str) -> dict[str, Any]:
        """Generate a new API key for programmatic access.

        Args:
            app_id: Application identifier.

        Returns:
            Response containing the new API key details.
        """
        logger.info("Generating API key for app %s", app_id)
        return self._client.post(f"apps/{app_id}/api-keys")

    def list_api_keys(self, app_id: str) -> list[dict[str, Any]]:
        """List all API keys for an application.

        Args:
            app_id: Application identifier.

        Returns:
            List of API key objects.
        """
        data = self._client.get(f"apps/{app_id}/api-keys")
        return data.get("data", [])

    def delete_api_key(self, app_id: str, key_id: str) -> None:
        """Revoke an API key.

        Args:
            app_id: Application identifier.
            key_id: API key identifier.
        """
        logger.info("Deleting API key %s for app %s", key_id, app_id)
        self._client.delete(f"apps/{app_id}/api-keys/{key_id}")

    def update_rate_limit(
        self,
        app_id: str,
        api_rpm: int = 60,
        api_rph: int = 3600,
    ) -> dict[str, Any]:
        """Set API rate limits for an application.

        Args:
            app_id: Application identifier.
            api_rpm: Maximum requests per minute.
            api_rph: Maximum requests per hour.

        Returns:
            Updated application response.
        """
        return self._client.post(
            f"apps/{app_id}/rate-limit",
            body={"api_rpm": api_rpm, "api_rph": api_rph},
        )

    @staticmethod
    def generate_embed_script(
        token: str,
        base_url: str = "https://udify.app",
        *,
        draggable: bool = False,
        bot_name: str | None = None,
    ) -> str:
        """Generate an HTML embed snippet for the Dify chatbot widget.

        This produces the ``<script>`` tag that site operators paste into
        their HTML to add a floating chat bubble backed by a Dify application.

        Args:
            token: Application share token.
            base_url: Dify instance URL.
            draggable: Allow users to drag the chat bubble.
            bot_name: Display name for the chatbot.

        Returns:
            HTML string containing the embed script tags.
        """
        config_parts = [f'token: "{token}"']
        if base_url != "https://udify.app":
            config_parts.append(f'baseUrl: "{base_url}"')
        if draggable:
            config_parts.append("draggable: true")
        if bot_name:
            config_parts.append(f'chatbotConfig: {{ bot_name: "{bot_name}" }}')

        config_str = ", ".join(config_parts)

        return (
            f"<script>\n"
            f"  window.difyChatbotConfig = {{ {config_str} }};\n"
            f"</script>\n"
            f'<script src="{base_url}/embed.min.js" id="dify-chatbot" defer></script>'
        )
