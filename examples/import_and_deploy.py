#!/usr/bin/env python3
"""
Import from DSL and Deploy Example

Shows how to import an existing application from a YAML DSL file
and deploy it in one step.

Prerequisites:
    - A running Dify instance
    - Console API key (set DIFY_API_KEY env var)
"""

import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from dify_app_creator.client import DifyAppCreator
from dify_app_creator.models.app import DSLImportStatus


def main() -> None:
    base_url = os.environ.get("DIFY_BASE_URL", "http://localhost/console/api")
    api_key = os.environ.get("DIFY_API_KEY", "")
    if not api_key:
        print("Set DIFY_API_KEY environment variable first.")
        sys.exit(1)

    creator = DifyAppCreator(base_url, api_key)

    # Example DSL content (normally loaded from a file)
    sample_dsl = """
app:
  name: "Translation Assistant"
  mode: "completion"
  description: "Translates text between languages"
model_config:
  provider: "openai"
  model_id: "gpt-4"
  prompt_template: "Translate the following {{source_lang}} text to {{target_lang}}:\\n\\n{{text}}"
  prompt_variables:
    - key: "source_lang"
      name: "Source Language"
      type: "string"
    - key: "target_lang"
      name: "Target Language"
      type: "string"
    - key: "text"
      name: "Text to Translate"
      type: "paragraph"
"""

    print("Importing application from DSL...")
    response = creator.import_from_dsl(
        yaml_content=sample_dsl,
        name="My Translation Bot",
    )

    if response.status in (DSLImportStatus.COMPLETED.value, DSLImportStatus.COMPLETED_WITH_WARNINGS.value):
        print(f"Import successful! App ID: {response.app_id}")

        # Deploy immediately
        print("Deploying...")
        creator.deploy(response.app_id or "")
        print("Deployment complete!")
    elif response.status == DSLImportStatus.PENDING.value:
        print(f"Version mismatch: imported={response.imported_dsl_version}, system={response.current_dsl_version}")
        print("Confirm via creator.apps.import_dsl_confirm(response.id)")
    else:
        print(f"Import failed: {response.status}")


if __name__ == "__main__":
    main()
