"""Low-level HTTP client for the Dify console API."""

from __future__ import annotations

import json
import logging
from typing import Any, Callable, Iterator
from urllib.parse import urljoin

import requests

logger = logging.getLogger(__name__)


class DifyAPIError(Exception):
    """Raised when the Dify API returns an error response.

    Attributes:
        status_code: HTTP status code.
        message: Human-readable error description.
        code: Dify-specific error code when available.
    """

    def __init__(self, status_code: int, message: str, code: str | None = None) -> None:
        self.status_code = status_code
        self.message = message
        self.code = code
        super().__init__(f"[{status_code}] {code or 'error'}: {message}")


class DifyAPIClient:
    """Thin HTTP wrapper around the Dify console REST API.

    Args:
        base_url: Root URL of the Dify instance (e.g. ``http://localhost/console/api``).
        api_key: Console API key or access token for authentication.
        timeout: Default request timeout in seconds.
    """

    def __init__(self, base_url: str, api_key: str, timeout: int = 30) -> None:
        self.base_url = base_url.rstrip("/") + "/"
        self.api_key = api_key
        self.timeout = timeout
        self._session = requests.Session()
        self._session.headers.update({
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        })

    def _url(self, path: str) -> str:
        return urljoin(self.base_url, path.lstrip("/"))

    def _handle_response(self, response: requests.Response) -> dict[str, Any]:
        if response.status_code >= 400:
            try:
                body = response.json()
                message = body.get("message", response.text)
                code = body.get("code")
            except (json.JSONDecodeError, ValueError):
                message = response.text
                code = None
            raise DifyAPIError(response.status_code, message, code)
        if not response.content:
            return {}
        return response.json()

    def get(self, path: str, params: dict[str, Any] | None = None) -> dict[str, Any]:
        """Send a GET request.

        Args:
            path: API endpoint path.
            params: Query string parameters.

        Returns:
            Parsed JSON response body.
        """
        logger.debug("GET %s params=%s", path, params)
        resp = self._session.get(self._url(path), params=params, timeout=self.timeout)
        return self._handle_response(resp)

    def post(self, path: str, body: dict[str, Any] | None = None) -> dict[str, Any]:
        """Send a POST request.

        Args:
            path: API endpoint path.
            body: JSON request body.

        Returns:
            Parsed JSON response body.
        """
        logger.debug("POST %s", path)
        resp = self._session.post(self._url(path), json=body or {}, timeout=self.timeout)
        return self._handle_response(resp)

    def put(self, path: str, body: dict[str, Any] | None = None) -> dict[str, Any]:
        """Send a PUT request.

        Args:
            path: API endpoint path.
            body: JSON request body.

        Returns:
            Parsed JSON response body.
        """
        logger.debug("PUT %s", path)
        resp = self._session.put(self._url(path), json=body or {}, timeout=self.timeout)
        return self._handle_response(resp)

    def patch(self, path: str, body: dict[str, Any] | None = None) -> dict[str, Any]:
        """Send a PATCH request.

        Args:
            path: API endpoint path.
            body: JSON request body.

        Returns:
            Parsed JSON response body.
        """
        logger.debug("PATCH %s", path)
        resp = self._session.patch(self._url(path), json=body or {}, timeout=self.timeout)
        return self._handle_response(resp)

    def delete(self, path: str, params: dict[str, Any] | None = None) -> dict[str, Any]:
        """Send a DELETE request.

        Args:
            path: API endpoint path.
            params: Query string parameters.

        Returns:
            Parsed JSON response body.
        """
        logger.debug("DELETE %s", path)
        resp = self._session.delete(self._url(path), params=params, timeout=self.timeout)
        return self._handle_response(resp)

    def post_sse(
        self,
        path: str,
        body: dict[str, Any] | None = None,
        on_data: Callable[[str], None] | None = None,
        on_error: Callable[[str], None] | None = None,
    ) -> Iterator[str]:
        """Send a POST request and stream SSE (Server-Sent Events) responses.

        The Dify debug/chat APIs use SSE for streaming token-by-token responses.

        Args:
            path: API endpoint path.
            body: JSON request body.
            on_data: Optional callback invoked for each data chunk.
            on_error: Optional callback invoked on stream errors.

        Yields:
            Individual SSE data payloads as strings.
        """
        logger.debug("POST SSE %s", path)
        payload = body or {}
        payload["response_mode"] = "streaming"
        resp = self._session.post(
            self._url(path),
            json=payload,
            stream=True,
            timeout=self.timeout,
        )
        if resp.status_code >= 400:
            self._handle_response(resp)

        for line in resp.iter_lines(decode_unicode=True):
            if not line:
                continue
            if line.startswith("data: "):
                data = line[6:]
                if on_data:
                    on_data(data)
                yield data
            elif line.startswith("error: "):
                if on_error:
                    on_error(line[7:])
