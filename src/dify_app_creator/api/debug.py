"""Debug and preview API endpoints.

Covers Step 5 (Debug and Preview) of the workflow.
"""

from __future__ import annotations

import json
import logging
from typing import Any, Callable, Iterator

from dify_app_creator.api.base import DifyAPIClient

logger = logging.getLogger(__name__)


class DebugAPI:
    """Send test messages and inspect responses in the debug panel.

    Args:
        client: Authenticated HTTP client.
    """

    def __init__(self, client: DifyAPIClient) -> None:
        self._client = client

    def send_chat_message(
        self,
        app_id: str,
        query: str,
        *,
        inputs: dict[str, Any] | None = None,
        model_config: dict[str, Any] | None = None,
        conversation_id: str | None = None,
        on_data: Callable[[str], None] | None = None,
    ) -> Iterator[str]:
        """Send a chat message to the debug endpoint (SSE streaming).

        Args:
            app_id: Application identifier.
            query: User query text.
            inputs: Variable values to fill prompt variables.
            model_config: Optional model config override for debug.
            conversation_id: Continue an existing conversation.
            on_data: Callback invoked for each streamed data chunk.

        Yields:
            Individual SSE data payloads (JSON strings).
        """
        body: dict[str, Any] = {
            "inputs": inputs or {},
            "query": query,
        }
        if model_config:
            body["model_config"] = model_config
        if conversation_id:
            body["conversation_id"] = conversation_id

        logger.info("Sending chat message to app %s: %s", app_id, query[:50])
        yield from self._client.post_sse(
            f"apps/{app_id}/chat-messages",
            body=body,
            on_data=on_data,
        )

    def send_completion_message(
        self,
        app_id: str,
        *,
        inputs: dict[str, Any] | None = None,
        model_config: dict[str, Any] | None = None,
        on_data: Callable[[str], None] | None = None,
    ) -> Iterator[str]:
        """Send a completion request to the debug endpoint (SSE streaming).

        Args:
            app_id: Application identifier.
            inputs: Variable values to fill prompt variables.
            model_config: Optional model config override for debug.
            on_data: Callback invoked for each streamed data chunk.

        Yields:
            Individual SSE data payloads (JSON strings).
        """
        body: dict[str, Any] = {
            "inputs": inputs or {},
        }
        if model_config:
            body["model_config"] = model_config

        logger.info("Sending completion message to app %s", app_id)
        yield from self._client.post_sse(
            f"apps/{app_id}/completion-messages",
            body=body,
            on_data=on_data,
        )

    def stop_chat_message(self, app_id: str, task_id: str) -> dict[str, Any]:
        """Stop an in-progress streaming response.

        Args:
            app_id: Application identifier.
            task_id: Task ID of the running generation.

        Returns:
            API response confirming the stop.
        """
        return self._client.post(f"apps/{app_id}/chat-messages/{task_id}/stop")

    def get_suggested_questions(self, app_id: str, message_id: str) -> list[str]:
        """Fetch AI-suggested follow-up questions for a message.

        Args:
            app_id: Application identifier.
            message_id: The message to generate suggestions for.

        Returns:
            List of suggested question strings.
        """
        data = self._client.get(f"apps/{app_id}/chat-messages/{message_id}/suggested-questions")
        return data.get("data", [])

    def get_conversation_messages(
        self,
        app_id: str,
        conversation_id: str,
    ) -> list[dict[str, Any]]:
        """Retrieve the message history for a debug conversation.

        Args:
            app_id: Application identifier.
            conversation_id: Conversation identifier.

        Returns:
            List of message objects.
        """
        data = self._client.get(
            f"apps/{app_id}/chat-messages",
            params={"conversation_id": conversation_id},
        )
        return data.get("data", [])

    def collect_stream_response(self, stream: Iterator[str]) -> str:
        """Utility to collect a full text response from an SSE stream.

        Args:
            stream: Iterator of SSE data payloads from ``send_chat_message``
                or ``send_completion_message``.

        Returns:
            Concatenated answer text.
        """
        answer_parts: list[str] = []
        for chunk in stream:
            try:
                parsed = json.loads(chunk)
                if "answer" in parsed:
                    answer_parts.append(parsed["answer"])
            except json.JSONDecodeError:
                continue
        return "".join(answer_parts)
