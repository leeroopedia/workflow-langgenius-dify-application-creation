#!/usr/bin/env python3
"""
Full Application Creation Workflow Example

Demonstrates all 7 steps of the Dify Application Creation workflow:
1. App Type Selection
2. App Initialization
3. Model and Prompt Configuration
4. Feature Configuration
5. Debug and Preview
6. Deployment and API Access
7. Monitoring and Optimization

Prerequisites:
    - A running Dify instance
    - Console API key (set DIFY_API_KEY env var)
"""

import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from dify_app_creator.client import DifyAppCreator
from dify_app_creator.models.app import (
    AppMode,
    CompletionParams,
    FeatureConfig,
    ModelConfig,
    PromptVariable,
)


def main() -> None:
    # Initialise client
    base_url = os.environ.get("DIFY_BASE_URL", "http://localhost/console/api")
    api_key = os.environ.get("DIFY_API_KEY", "")
    if not api_key:
        print("Set DIFY_API_KEY environment variable first.")
        sys.exit(1)

    creator = DifyAppCreator(base_url, api_key)

    # ── Step 1 & 2: Create a chatbot ──
    print("Step 1-2: Creating a chatbot application...")
    app = creator.create_app(
        name="Customer Support Bot",
        mode=AppMode.CHAT,
        description="AI-powered customer support assistant",
    )
    print(f"  Created: {app.name} (id={app.id})")

    # ── Step 3: Configure model and prompt ──
    print("\nStep 3: Configuring model and prompt...")
    model_config = ModelConfig(
        provider="openai",
        model_id="gpt-4",
        mode="chat",
        prompt_template=(
            "You are a helpful customer support assistant for Acme Corp. "
            "Be polite, concise, and helpful. The customer's name is {{name}}."
        ),
        prompt_variables=[
            PromptVariable(key="name", name="Customer Name", type="string"),
        ],
        completion_params=CompletionParams(
            temperature=0.3,
            max_tokens=1024,
        ),
        opening_statement="Hello! Welcome to Acme Corp support. How can I help you today?",
        suggested_questions=[
            "What are your business hours?",
            "How do I reset my password?",
            "What's your return policy?",
        ],
    )

    # ── Step 4: Configure features ──
    print("Step 4: Enabling features...")
    features = FeatureConfig(
        suggested_questions_after_answer=True,
        citation=True,
        speech_to_text=True,
    )

    creator.configure_model(app.id, model_config, features)
    print("  Model and features configured.")

    # ── Step 5: Debug and preview ──
    print("\nStep 5: Testing with debug chat...")
    response = creator.debug_chat(
        app.id,
        "What are your business hours?",
        inputs={"name": "Alice"},
    )
    print(f"  Bot response: {response[:200]}...")

    # ── Step 6: Deploy ──
    print("\nStep 6: Deploying application...")
    creator.deploy(app.id, enable_api=True, enable_site=True)

    # Generate API key for external access
    key_data = creator.deployment.generate_api_key(app.id)
    print(f"  API key generated: {key_data}")

    # Generate embed script
    embed = creator.deployment.generate_embed_script(
        token=app.site.get("access_token", "demo-token"),
        bot_name="Acme Support",
    )
    print(f"  Embed script:\n{embed}")

    # ── Step 7: Monitor ──
    print("\nStep 7: Checking statistics...")
    stats = creator.get_statistics(app.id)
    print(f"  Statistics: {stats}")

    print(f"\nWorkflow complete! App ID: {app.id}")


if __name__ == "__main__":
    main()
