"""Tests for configuration settings."""

import os
import tempfile
from pathlib import Path

import pytest

from dify_app_creator.config.settings import Settings


class TestSettingsFromEnv:
    def test_defaults(self) -> None:
        settings = Settings()
        assert settings.base_url == "http://localhost/console/api"
        assert settings.api_key == ""
        assert settings.timeout == 30

    def test_from_env(self, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.setenv("DIFY_BASE_URL", "https://my-dify.com/api")
        monkeypatch.setenv("DIFY_API_KEY", "test-key-123")
        monkeypatch.setenv("DIFY_TIMEOUT", "60")

        settings = Settings.from_env()
        assert settings.base_url == "https://my-dify.com/api"
        assert settings.api_key == "test-key-123"
        assert settings.timeout == 60


class TestSettingsFromYaml:
    def test_load_valid_yaml(self) -> None:
        content = """
dify:
  base_url: "https://dify.example.com/console/api"
  api_key: "yaml-key"
  timeout: 45
"""
        with tempfile.NamedTemporaryFile(mode="w", suffix=".yaml", delete=False) as f:
            f.write(content)
            f.flush()
            settings = Settings.from_yaml(f.name)

        assert settings.base_url == "https://dify.example.com/console/api"
        assert settings.api_key == "yaml-key"
        assert settings.timeout == 45
        os.unlink(f.name)

    def test_missing_file_raises(self) -> None:
        with pytest.raises(FileNotFoundError):
            Settings.from_yaml("/nonexistent/path.yaml")


class TestSettingsValidation:
    def test_missing_api_key_raises(self) -> None:
        settings = Settings(api_key="")
        with pytest.raises(ValueError, match="DIFY_API_KEY"):
            settings.validate()

    def test_valid_settings_pass(self) -> None:
        settings = Settings(api_key="valid-key")
        settings.validate()
