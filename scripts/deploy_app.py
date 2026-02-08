#!/usr/bin/env python3
"""
Deploy a Dify application and manage API access.

Implements Step 6 of the Application Creation workflow.
Enables API/web app access, generates API keys, and optionally
produces an embed script for third-party websites.

Usage:
    python scripts/deploy_app.py --app-id abc123
    python scripts/deploy_app.py --app-id abc123 --generate-key
    python scripts/deploy_app.py --app-id abc123 --embed --token share-token-here
    python scripts/deploy_app.py --app-id abc123 --api-only
"""

import argparse
import logging
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from dify_app_creator.api.deployment import DeploymentAPI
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
    parser.add_argument("--app-id", required=True, help="Application ID to deploy")
    parser.add_argument("--api-only", action="store_true", help="Enable API access only (no web app)")
    parser.add_argument("--site-only", action="store_true", help="Enable web app only (no API)")
    parser.add_argument("--generate-key", action="store_true", help="Generate a new API key")
    parser.add_argument("--list-keys", action="store_true", help="List existing API keys")
    parser.add_argument("--embed", action="store_true", help="Generate embed script")
    parser.add_argument("--token", default="", help="Share token for embed script")
    parser.add_argument("--embed-base-url", default="https://udify.app", help="Base URL for embed widget")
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

    # Deploy
    enable_api = not args.site_only
    enable_site = not args.api_only

    logger.info("Deploying app %s (api=%s, site=%s)", args.app_id, enable_api, enable_site)
    result = creator.deploy(args.app_id, enable_api=enable_api, enable_site=enable_site)
    print(f"Deployment complete for app {args.app_id}")

    # Generate API key
    if args.generate_key:
        key_data = creator.deployment.generate_api_key(args.app_id)
        print(f"\nNew API Key: {key_data}")

    # List keys
    if args.list_keys:
        keys = creator.deployment.list_api_keys(args.app_id)
        print(f"\nAPI Keys ({len(keys)}):")
        for key in keys:
            print(f"  - {key.get('id', 'N/A')}: {key.get('token', 'N/A')[:20]}...")

    # Generate embed script
    if args.embed:
        if not args.token:
            logger.error("--token is required for embed script generation")
            sys.exit(1)
        script = DeploymentAPI.generate_embed_script(
            token=args.token,
            base_url=args.embed_base_url,
        )
        print(f"\nEmbed Script:\n{script}")


if __name__ == "__main__":
    main()
