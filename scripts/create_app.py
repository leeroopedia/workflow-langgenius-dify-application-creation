#!/usr/bin/env python3
"""
Create a new Dify application.

Walks through Steps 1-4 of the Application Creation workflow:
app type selection, initialization, model/prompt configuration,
and feature setup.

Usage:
    python scripts/create_app.py --name "My Chatbot"
    python scripts/create_app.py --name "My Agent" --mode agent-chat
    python scripts/create_app.py --name "Summarizer" --mode completion --prompt "Summarize the following: {{text}}"
    python scripts/create_app.py --config config/default.yaml --name "From Config"
"""

import argparse
import logging
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from dify_app_creator.client import DifyAppCreator
from dify_app_creator.config.settings import Settings
from dify_app_creator.models.app import (
    AppMode,
    CompletionParams,
    FeatureConfig,
    ModelConfig,
    PromptVariable,
)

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
    parser.add_argument("--name", required=True, help="Application name")
    parser.add_argument(
        "--mode",
        default="chat",
        choices=[m.value for m in AppMode],
        help="Application type (default: chat)",
    )
    parser.add_argument("--description", default="", help="Application description")
    parser.add_argument("--prompt", default="", help="System prompt / pre-prompt text")
    parser.add_argument("--provider", default="openai", help="LLM provider (default: openai)")
    parser.add_argument("--model", default="gpt-4", help="Model ID (default: gpt-4)")
    parser.add_argument("--temperature", type=float, default=0.7, help="Sampling temperature (default: 0.7)")
    parser.add_argument("--max-tokens", type=int, default=512, help="Max response tokens (default: 512)")
    parser.add_argument("--enable-citation", action="store_true", help="Enable citation display")
    parser.add_argument("--enable-suggested-questions", action="store_true", help="Enable follow-up question suggestions")
    parser.add_argument("--config", type=str, help="Path to YAML config file")
    parser.add_argument("--base-url", default=None, help="Dify console API URL (overrides config)")
    parser.add_argument("--api-key", default=None, help="Console API key (overrides config)")

    return parser.parse_args()


def main() -> None:
    args = parse_args()

    # Load settings
    if args.config:
        settings = Settings.from_yaml(args.config)
    else:
        settings = Settings.from_env()

    # CLI overrides
    if args.base_url:
        settings.base_url = args.base_url
    if args.api_key:
        settings.api_key = args.api_key

    settings.validate()

    # Initialize client
    creator = DifyAppCreator(settings.base_url, settings.api_key, settings.timeout)

    # Step 1-2: Create the application
    logger.info("Creating application '%s' (mode=%s)...", args.name, args.mode)
    app = creator.create_app(
        name=args.name,
        mode=args.mode,
        description=args.description,
    )
    logger.info("Application created: id=%s", app.id)

    # Step 3: Configure model and prompt
    model_config = ModelConfig(
        provider=args.provider,
        model_id=args.model,
        prompt_template=args.prompt,
        completion_params=CompletionParams(
            temperature=args.temperature,
            max_tokens=args.max_tokens,
        ),
    )

    # Step 4: Configure features
    features = FeatureConfig(
        citation=args.enable_citation,
        suggested_questions_after_answer=args.enable_suggested_questions,
    )

    if args.prompt or args.enable_citation or args.enable_suggested_questions:
        logger.info("Configuring model and features...")
        creator.configure_model(app.id, model_config, features)
        logger.info("Configuration applied successfully.")

    print(f"\nApplication created successfully!")
    print(f"  ID:   {app.id}")
    print(f"  Name: {app.name}")
    print(f"  Mode: {app.mode}")
    if app.api_base_url:
        print(f"  API:  {app.api_base_url}")


if __name__ == "__main__":
    main()
