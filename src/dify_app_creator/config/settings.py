"""Application settings loaded from environment variables or config files."""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml


@dataclass
class Settings:
    """Configuration for connecting to a Dify instance.

    Values are loaded from environment variables by default, with optional
    override via YAML config files.

    Attributes:
        base_url: Dify console API URL.
        api_key: Console API key or access token.
        timeout: HTTP request timeout in seconds.
    """

    base_url: str = "http://localhost/console/api"
    api_key: str = ""
    timeout: int = 30

    @classmethod
    def from_env(cls) -> Settings:
        """Load settings from environment variables.

        Environment variables:
            - ``DIFY_BASE_URL``: Console API base URL.
            - ``DIFY_API_KEY``: Console API key.
            - ``DIFY_TIMEOUT``: Request timeout in seconds.

        Returns:
            Populated Settings instance.
        """
        return cls(
            base_url=os.environ.get("DIFY_BASE_URL", cls.base_url),
            api_key=os.environ.get("DIFY_API_KEY", cls.api_key),
            timeout=int(os.environ.get("DIFY_TIMEOUT", str(cls.timeout))),
        )

    @classmethod
    def from_yaml(cls, path: str | Path) -> Settings:
        """Load settings from a YAML configuration file.

        Expected format::

            dify:
              base_url: "http://localhost/console/api"
              api_key: "your-key-here"
              timeout: 30

        Args:
            path: Path to the YAML file.

        Returns:
            Populated Settings instance.
        """
        filepath = Path(path)
        if not filepath.exists():
            raise FileNotFoundError(f"Config file not found: {filepath}")

        with open(filepath) as f:
            data = yaml.safe_load(f)

        dify_config = data.get("dify", {})
        return cls(
            base_url=dify_config.get("base_url", cls.base_url),
            api_key=dify_config.get("api_key", cls.api_key),
            timeout=dify_config.get("timeout", cls.timeout),
        )

    def validate(self) -> None:
        """Check that required fields are set.

        Raises:
            ValueError: If the API key is missing.
        """
        if not self.api_key:
            raise ValueError(
                "DIFY_API_KEY is required. Set it via environment variable "
                "or config file."
            )
