"""Monitoring and optimization API endpoints.

Covers Step 7 (Monitoring and Optimization) of the workflow.
"""

from __future__ import annotations

import logging
from typing import Any

from dify_app_creator.api.base import DifyAPIClient

logger = logging.getLogger(__name__)


class MonitoringAPI:
    """Access application analytics, logs, and tracing configuration.

    Args:
        client: Authenticated HTTP client.
    """

    def __init__(self, client: DifyAPIClient) -> None:
        self._client = client

    def get_daily_messages(
        self,
        app_id: str,
        start: str | None = None,
        end: str | None = None,
    ) -> dict[str, Any]:
        """Fetch daily message count statistics.

        Args:
            app_id: Application identifier.
            start: Start date in ``YYYY-MM-DD`` format.
            end: End date in ``YYYY-MM-DD`` format.

        Returns:
            Daily message statistics.
        """
        params: dict[str, Any] = {}
        if start:
            params["start"] = start
        if end:
            params["end"] = end
        return self._client.get(f"apps/{app_id}/statistics/daily-messages", params=params)

    def get_daily_conversations(
        self,
        app_id: str,
        start: str | None = None,
        end: str | None = None,
    ) -> dict[str, Any]:
        """Fetch daily conversation count statistics.

        Args:
            app_id: Application identifier.
            start: Start date in ``YYYY-MM-DD`` format.
            end: End date in ``YYYY-MM-DD`` format.

        Returns:
            Daily conversation statistics.
        """
        params: dict[str, Any] = {}
        if start:
            params["start"] = start
        if end:
            params["end"] = end
        return self._client.get(f"apps/{app_id}/statistics/daily-conversations", params=params)

    def get_daily_end_users(
        self,
        app_id: str,
        start: str | None = None,
        end: str | None = None,
    ) -> dict[str, Any]:
        """Fetch daily active end-user statistics.

        Args:
            app_id: Application identifier.
            start: Start date in ``YYYY-MM-DD`` format.
            end: End date in ``YYYY-MM-DD`` format.

        Returns:
            Daily end-user statistics.
        """
        params: dict[str, Any] = {}
        if start:
            params["start"] = start
        if end:
            params["end"] = end
        return self._client.get(f"apps/{app_id}/statistics/daily-end-users", params=params)

    def get_token_costs(
        self,
        app_id: str,
        start: str | None = None,
        end: str | None = None,
    ) -> dict[str, Any]:
        """Fetch daily token consumption and cost statistics.

        Args:
            app_id: Application identifier.
            start: Start date in ``YYYY-MM-DD`` format.
            end: End date in ``YYYY-MM-DD`` format.

        Returns:
            Daily token cost statistics.
        """
        params: dict[str, Any] = {}
        if start:
            params["start"] = start
        if end:
            params["end"] = end
        return self._client.get(f"apps/{app_id}/statistics/token-costs", params=params)

    def get_chat_messages(
        self,
        app_id: str,
        conversation_id: str | None = None,
        page: int = 1,
        limit: int = 20,
    ) -> dict[str, Any]:
        """Fetch conversation log messages.

        Args:
            app_id: Application identifier.
            conversation_id: Filter by specific conversation.
            page: Page number (1-indexed).
            limit: Results per page.

        Returns:
            Paginated message log response.
        """
        params: dict[str, Any] = {"page": page, "limit": limit}
        if conversation_id:
            params["conversation_id"] = conversation_id
        return self._client.get(f"apps/{app_id}/messages", params=params)

    def get_tracing_status(self, app_id: str) -> dict[str, Any]:
        """Check the current tracing configuration status.

        Args:
            app_id: Application identifier.

        Returns:
            Tracing status including enabled state and provider info.
        """
        return self._client.get(f"/apps/{app_id}/trace")

    def enable_tracing(self, app_id: str, enabled: bool = True) -> dict[str, Any]:
        """Enable or disable execution tracing.

        Args:
            app_id: Application identifier.
            enabled: Whether tracing should be active.

        Returns:
            API response.
        """
        return self._client.post(f"/apps/{app_id}/trace", body={"enabled": enabled})

    def add_tracing_config(
        self,
        app_id: str,
        provider: str,
        config: dict[str, Any],
    ) -> dict[str, Any]:
        """Add a tracing provider configuration (Langfuse, LangSmith, etc.).

        Args:
            app_id: Application identifier.
            provider: Tracing provider name (e.g. ``"langfuse"``, ``"langsmith"``).
            config: Provider-specific configuration (API keys, endpoints, etc.).

        Returns:
            API response.
        """
        body = {"tracing_provider": provider, **config}
        return self._client.post(f"/apps/{app_id}/trace-config", body=body)

    def update_tracing_config(
        self,
        app_id: str,
        provider: str,
        config: dict[str, Any],
    ) -> dict[str, Any]:
        """Update an existing tracing provider configuration.

        Args:
            app_id: Application identifier.
            provider: Tracing provider name.
            config: Updated configuration fields.

        Returns:
            API response.
        """
        body = {"tracing_provider": provider, **config}
        return self._client.patch(f"/apps/{app_id}/trace-config", body=body)

    def remove_tracing_config(self, app_id: str, provider: str) -> dict[str, Any]:
        """Remove a tracing provider configuration.

        Args:
            app_id: Application identifier.
            provider: Tracing provider name.

        Returns:
            API response.
        """
        return self._client.delete(
            f"/apps/{app_id}/trace-config",
            params={"tracing_provider": provider},
        )
