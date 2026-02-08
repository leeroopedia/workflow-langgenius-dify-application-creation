"""Application management API endpoints.

Covers Steps 1-2 of the workflow: App Type Selection and App Initialization.
"""

from __future__ import annotations

import logging
from typing import Any

from dify_app_creator.api.base import DifyAPIClient
from dify_app_creator.models.app import AppDetail, AppTemplate, DSLImportRequest, DSLImportResponse

logger = logging.getLogger(__name__)


class AppsAPI:
    """Application CRUD operations against the Dify API.

    Args:
        client: Authenticated HTTP client.
    """

    def __init__(self, client: DifyAPIClient) -> None:
        self._client = client

    def list_apps(self, page: int = 1, limit: int = 20) -> list[AppDetail]:
        """Fetch a paginated list of applications.

        Args:
            page: Page number (1-indexed).
            limit: Results per page (max 100).

        Returns:
            List of application detail objects.
        """
        data = self._client.get("apps", params={"page": page, "limit": limit})
        return [AppDetail.from_dict(app) for app in data.get("data", [])]

    def get_app(self, app_id: str) -> AppDetail:
        """Fetch details for a single application.

        Args:
            app_id: Application identifier.

        Returns:
            Application detail object.
        """
        data = self._client.get(f"apps/{app_id}")
        return AppDetail.from_dict(data)

    def create_app(
        self,
        name: str,
        mode: str,
        *,
        description: str = "",
        icon: str = "",
        icon_type: str = "emoji",
        icon_background: str = "#FFEAD5",
    ) -> AppDetail:
        """Create a new application from scratch.

        This implements Step 2 (App Initialization) for blank app creation.

        Args:
            name: Application display name.
            mode: Application mode (use ``AppMode`` enum values).
            description: Optional description.
            icon: Icon emoji or file ID.
            icon_type: One of ``"emoji"``, ``"image"``, ``"link"``.
            icon_background: Hex background colour for emoji icons.

        Returns:
            The newly created application.
        """
        logger.info("Creating app '%s' with mode '%s'", name, mode)
        body: dict[str, Any] = {
            "name": name,
            "mode": mode,
            "description": description,
            "icon": icon,
            "icon_type": icon_type,
            "icon_background": icon_background,
        }
        data = self._client.post("apps", body=body)
        return AppDetail.from_dict(data)

    def import_dsl(self, request: DSLImportRequest) -> DSLImportResponse:
        """Import an application from a YAML DSL definition.

        This implements Step 2 (App Initialization) for DSL-based creation.

        Args:
            request: Import request specifying YAML content or URL.

        Returns:
            Import response with status and app ID.
        """
        logger.info("Importing DSL (mode=%s)", request.mode)
        data = self._client.post("apps/imports", body=request.to_dict())
        return DSLImportResponse.from_dict(data)

    def import_dsl_confirm(self, import_id: str) -> DSLImportResponse:
        """Confirm a pending DSL import (version mismatch resolution).

        Args:
            import_id: The import ID from the initial import response.

        Returns:
            Updated import response.
        """
        data = self._client.post(f"apps/imports/{import_id}/confirm", body={})
        return DSLImportResponse.from_dict(data)

    def export_dsl(self, app_id: str, include_secret: bool = False) -> str:
        """Export an application as a YAML DSL string.

        Args:
            app_id: Application identifier.
            include_secret: Whether to include API keys in the export.

        Returns:
            YAML string of the application configuration.
        """
        data = self._client.get(
            f"apps/{app_id}/export",
            params={"include_secret": str(include_secret).lower()},
        )
        return data.get("data", "")

    def copy_app(self, app_id: str, name: str, mode: str) -> AppDetail:
        """Duplicate an existing application.

        Args:
            app_id: Source application ID.
            name: Name for the copy.
            mode: Application mode for the copy.

        Returns:
            The copied application.
        """
        body: dict[str, Any] = {"name": name, "mode": mode, "icon_type": "emoji", "icon": ""}
        data = self._client.post(f"apps/{app_id}/copy", body=body)
        return AppDetail.from_dict(data)

    def delete_app(self, app_id: str) -> None:
        """Permanently delete an application.

        Args:
            app_id: Application identifier.
        """
        logger.info("Deleting app %s", app_id)
        self._client.delete(f"apps/{app_id}")

    def list_templates(self) -> list[AppTemplate]:
        """Fetch available application templates.

        Returns:
            List of template objects.
        """
        data = self._client.get("app-templates")
        return [AppTemplate.from_dict(t) for t in data.get("data", [])]

    def update_app_info(
        self,
        app_id: str,
        *,
        name: str | None = None,
        description: str | None = None,
        icon: str | None = None,
        icon_type: str | None = None,
        icon_background: str | None = None,
    ) -> AppDetail:
        """Update basic application metadata.

        Args:
            app_id: Application identifier.
            name: New name (omit to keep current).
            description: New description (omit to keep current).
            icon: New icon (omit to keep current).
            icon_type: New icon type (omit to keep current).
            icon_background: New icon background colour (omit to keep current).

        Returns:
            Updated application detail.
        """
        body: dict[str, Any] = {}
        if name is not None:
            body["name"] = name
        if description is not None:
            body["description"] = description
        if icon is not None:
            body["icon"] = icon
        if icon_type is not None:
            body["icon_type"] = icon_type
        if icon_background is not None:
            body["icon_background"] = icon_background
        data = self._client.put(f"apps/{app_id}", body=body)
        return AppDetail.from_dict(data)
