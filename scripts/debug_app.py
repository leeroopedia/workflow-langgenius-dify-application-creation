#!/usr/bin/env python3
"""
Debug and preview a Dify application.

Implements Step 5 of the Application Creation workflow.
Sends test messages to the application's debug endpoint and
displays the streamed response.

Usage:
    python scripts/debug_app.py --app-id abc123 --query "Hello, how are you?"
    python scripts/debug_app.py --app-id abc123 --query "Summarize this" --inputs '{"text": "Long document..."}'
    python scripts/debug_app.py --app-id abc123 --mode completion --inputs '{"topic": "AI"}'
"""

import argparse
import json
import logging
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from dify_app_creator.client import DifyAppCreator
from dify_app_creator.config.settings import Settings

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
logger = logging.getLogger(__name__)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("--app-id", required=True, help="Application ID to debug")
    parser.add_argument("--query", default="Hello!", help="Test query (for chat apps)")
    parser.add_argument(
        "--mode",
        choices=["chat", "completion"],
        default="chat",
        help="Debug mode (default: chat)",
    )
    parser.add_argument("--inputs", default="{}", help="JSON string of input variables")
    parser.add_argument("--conversation-id", default=None, help="Continue a conversation")
    parser.add_argument("--stream", action="store_true", help="Show streaming output")
    parser.add_argument("--config", type=str, help="Path to YAML config file")
    parser.add_argument("--base-url", default=None, help="Dify console API URL")
    parser.add_argument("--api-key", default=None, help="Console API key")

    return parser.parse_args()


def main() -> None:
    args = parse_args()

    # Load settings
    if args.config:
        settings = Settings.from_yaml(args.config)
    else:
        settings = Settings.from_env()

    if args.base_url:
        settings.base_url = args.base_url
    if args.api_key:
        settings.api_key = args.api_key

    settings.validate()

    creator = DifyAppCreator(settings.base_url, settings.api_key, settings.timeout)
    inputs = json.loads(args.inputs)

    if args.mode == "chat":
        if args.stream:
            logger.info("Streaming chat response...")
            stream = creator.debug.send_chat_message(
                args.app_id,
                args.query,
                inputs=inputs,
                conversation_id=args.conversation_id,
            )
            for chunk in stream:
                try:
                    parsed = json.loads(chunk)
                    if "answer" in parsed:
                        print(parsed["answer"], end="", flush=True)
                except json.JSONDecodeError:
                    continue
            print()
        else:
            logger.info("Sending chat message: %s", args.query[:80])
            response = creator.debug_chat(
                args.app_id,
                args.query,
                inputs=inputs,
                conversation_id=args.conversation_id,
            )
            print(f"\nResponse:\n{response}")
    else:
        logger.info("Sending completion request...")
        response = creator.debug_completion(args.app_id, inputs=inputs)
        print(f"\nResponse:\n{response}")


if __name__ == "__main__":
    main()
