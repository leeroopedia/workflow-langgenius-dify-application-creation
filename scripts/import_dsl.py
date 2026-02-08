#!/usr/bin/env python3
"""
Import a Dify application from a YAML DSL file.

An alternative to creating from scratch — imports a complete application
definition including prompts, models, and features from a portable YAML format.

Usage:
    python scripts/import_dsl.py --file my_app.yaml
    python scripts/import_dsl.py --url https://example.com/app.yaml
    python scripts/import_dsl.py --file my_app.yaml --name "Renamed App"
"""

import argparse
import logging
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from dify_app_creator.client import DifyAppCreator
from dify_app_creator.config.settings import Settings
from dify_app_creator.models.app import DSLImportStatus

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
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--file", type=str, help="Path to YAML DSL file")
    group.add_argument("--url", type=str, help="URL to YAML DSL file")
    parser.add_argument("--name", default=None, help="Override app name")
    parser.add_argument("--description", default=None, help="Override app description")
    parser.add_argument("--force", action="store_true", help="Auto-confirm version mismatches")
    parser.add_argument("--config", type=str, help="Path to settings YAML config file")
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

    # Read DSL content
    yaml_content = None
    yaml_url = None
    if args.file:
        filepath = Path(args.file)
        if not filepath.exists():
            logger.error("File not found: %s", filepath)
            sys.exit(1)
        yaml_content = filepath.read_text()
        logger.info("Loaded DSL from %s (%d bytes)", filepath, len(yaml_content))
    else:
        yaml_url = args.url
        logger.info("Importing DSL from URL: %s", yaml_url)

    # Import
    response = creator.import_from_dsl(
        yaml_content=yaml_content,
        yaml_url=yaml_url,
        name=args.name,
        description=args.description,
    )

    if response.status in (DSLImportStatus.COMPLETED.value, DSLImportStatus.COMPLETED_WITH_WARNINGS.value):
        print(f"\nImport successful!")
        print(f"  App ID: {response.app_id}")
        print(f"  Status: {response.status}")
    elif response.status == DSLImportStatus.PENDING.value:
        print(f"\nImport pending — version mismatch detected.")
        print(f"  Imported version: {response.imported_dsl_version}")
        print(f"  System version:   {response.current_dsl_version}")
        if args.force:
            logger.info("Auto-confirming import...")
            confirm = creator.apps.import_dsl_confirm(response.id)
            print(f"  Confirmed: App ID = {confirm.app_id}")
        else:
            print(f"  Run again with --force to auto-confirm, or confirm via the UI.")
            print(f"  Import ID: {response.id}")
    else:
        print(f"\nImport failed: {response.status}")
        sys.exit(1)


if __name__ == "__main__":
    main()
