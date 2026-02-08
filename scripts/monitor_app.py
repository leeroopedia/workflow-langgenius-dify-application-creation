#!/usr/bin/env python3
"""
Monitor a Dify application's usage and performance.

Implements Step 7 of the Application Creation workflow.
Fetches statistics (messages, conversations, users, tokens),
and optionally browses conversation logs.

Usage:
    python scripts/monitor_app.py --app-id abc123
    python scripts/monitor_app.py --app-id abc123 --start 2025-01-01 --end 2025-01-31
    python scripts/monitor_app.py --app-id abc123 --logs
    python scripts/monitor_app.py --app-id abc123 --tracing-status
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
    parser.add_argument("--app-id", required=True, help="Application ID to monitor")
    parser.add_argument("--start", default=None, help="Start date (YYYY-MM-DD)")
    parser.add_argument("--end", default=None, help="End date (YYYY-MM-DD)")
    parser.add_argument("--logs", action="store_true", help="Show conversation logs")
    parser.add_argument("--logs-page", type=int, default=1, help="Log page number")
    parser.add_argument("--logs-limit", type=int, default=10, help="Logs per page")
    parser.add_argument("--tracing-status", action="store_true", help="Show tracing configuration")
    parser.add_argument("--json-output", action="store_true", help="Output as JSON")
    parser.add_argument("--config", type=str, help="Path to YAML config file")
    parser.add_argument("--base-url", default=None, help="Dify console API URL")
    parser.add_argument("--api-key", default=None, help="Console API key")

    return parser.parse_args()


def main() -> None:
    args = parse_args()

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

    # Fetch statistics
    logger.info("Fetching statistics for app %s...", args.app_id)
    stats = creator.get_statistics(args.app_id, start=args.start, end=args.end)

    if args.json_output:
        print(json.dumps(stats, indent=2, default=str))
    else:
        print(f"\nApplication Statistics: {args.app_id}")
        print(f"{'=' * 50}")
        for category, data in stats.items():
            print(f"\n{category.replace('_', ' ').title()}:")
            if isinstance(data, dict) and "data" in data:
                for entry in data["data"][:5]:
                    print(f"  {entry}")
            else:
                print(f"  {data}")

    # Conversation logs
    if args.logs:
        logger.info("Fetching conversation logs...")
        logs = creator.monitoring.get_chat_messages(
            args.app_id,
            page=args.logs_page,
            limit=args.logs_limit,
        )
        if args.json_output:
            print(json.dumps(logs, indent=2, default=str))
        else:
            print(f"\nConversation Logs (page {args.logs_page}):")
            print(f"{'=' * 50}")
            for msg in logs.get("data", []):
                print(f"  [{msg.get('created_at', '')}] {msg.get('query', '')[:60]}...")

    # Tracing status
    if args.tracing_status:
        status = creator.monitoring.get_tracing_status(args.app_id)
        if args.json_output:
            print(json.dumps(status, indent=2, default=str))
        else:
            print(f"\nTracing Status:")
            print(f"  {status}")


if __name__ == "__main__":
    main()
