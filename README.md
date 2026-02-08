# Dify Application Creation Workflow

> Python SDK that automates the full lifecycle of creating, configuring, debugging, and deploying LLM-powered applications on the Dify platform.

## Overview

### What is this?

A Python client library that wraps the [Dify](https://github.com/langgenius/dify) console REST API to programmatically manage AI applications. Instead of clicking through the Dify web dashboard, you can script the entire process — from choosing an app type to monitoring production usage.

### Why use this?

Creating and managing Dify applications through the web UI is fine for one-off work, but becomes tedious when you need to:

- Provision multiple applications with consistent configurations
- Automate CI/CD pipelines that create or update Dify apps
- Script repeatable workflows (e.g. staging → production promotion)
- Integrate Dify app management into existing tooling

This SDK turns 7 manual dashboard steps into a few lines of Python.

### When to use this?

Use this workflow when you want to programmatically manage the Dify application lifecycle. It is a good fit if you are:

- Building automation around Dify (CI/CD, provisioning scripts)
- Managing multiple Dify applications consistently
- Importing/exporting application definitions (DSL YAML) across environments
- Integrating Dify app creation into a larger orchestration system

**Example use cases:**

- Spin up a customer support chatbot with preconfigured prompts and deploy it via API
- Import a YAML DSL definition from version control and deploy to a staging Dify instance
- Batch-create multiple applications with different model configurations
- Monitor application usage statistics from a CLI dashboard

---

## Quick Start

### Prerequisites

- Python 3.10+
- A running Dify instance (self-hosted or cloud)
- A Dify console API key (Settings > API Keys in the dashboard)

### Installation

```bash
git clone https://github.com/leeroopedia/workflow-langgenius-dify-application-creation.git
cd workflow-langgenius-dify-application-creation
pip install -r requirements.txt
```

For development (includes test dependencies):

```bash
pip install -r requirements-dev.txt
```

Or install as a package:

```bash
pip install -e .
```

### Basic Usage

```bash
# Set your Dify credentials
export DIFY_BASE_URL="http://localhost/console/api"
export DIFY_API_KEY="your-console-api-key"

# Create a chatbot application
python scripts/create_app.py --name "My Chatbot" --mode chat --prompt "You are a helpful assistant."

# Debug / test it
python scripts/debug_app.py --app-id <APP_ID> --query "Hello!"

# Deploy it (enable API + web app)
python scripts/deploy_app.py --app-id <APP_ID> --generate-key

# Monitor usage
python scripts/monitor_app.py --app-id <APP_ID>
```

---

## Project Structure

```
workflow-langgenius-dify-application-creation/
├── README.md
├── LICENSE
├── requirements.txt              # Runtime dependencies
├── requirements-dev.txt          # Test dependencies
├── setup.py                      # Package installation
├── config/
│   └── default.yaml              # Default configuration template
├── src/
│   └── dify_app_creator/
│       ├── __init__.py            # Package entry point
│       ├── client.py              # High-level workflow orchestrator
│       ├── api/
│       │   ├── __init__.py
│       │   ├── base.py            # HTTP client (GET/POST/SSE)
│       │   ├── apps.py            # App CRUD (Steps 1-2)
│       │   ├── model_config.py    # Model/prompt config (Steps 3-4)
│       │   ├── debug.py           # Debug/preview (Step 5)
│       │   ├── deployment.py      # Deploy/API keys (Step 6)
│       │   └── monitoring.py      # Stats/logs/tracing (Step 7)
│       ├── models/
│       │   ├── __init__.py
│       │   └── app.py             # Data models (AppMode, ModelConfig, etc.)
│       └── config/
│           ├── __init__.py
│           └── settings.py        # Settings from env vars or YAML
├── scripts/
│   ├── create_app.py              # Create an app (Steps 1-4)
│   ├── debug_app.py               # Test/debug an app (Step 5)
│   ├── deploy_app.py              # Deploy and manage API access (Step 6)
│   ├── monitor_app.py             # View statistics and logs (Step 7)
│   └── import_dsl.py              # Import from YAML DSL file
├── examples/
│   ├── full_workflow.py           # End-to-end example (all 7 steps)
│   └── import_and_deploy.py       # DSL import + deploy example
└── tests/
    ├── test_models.py             # Data model unit tests
    └── test_settings.py           # Configuration unit tests
```

**Why this structure?**

The codebase is organized as an **API client library** because the workflow's primary concern is interacting with the Dify REST API. The `api/` directory maps one module per workflow step group, the `models/` directory holds typed data structures matching Dify's schema, and `scripts/` provides ready-to-use CLI entry points for each phase of the lifecycle.

---

## Configuration

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `DIFY_BASE_URL` | Dify console API endpoint | `http://localhost/console/api` |
| `DIFY_API_KEY` | Console API key (required) | — |
| `DIFY_TIMEOUT` | HTTP request timeout in seconds | `30` |

### YAML Config File

Alternatively, use a YAML config file:

```yaml
dify:
  base_url: "https://my-dify-instance.com/console/api"
  api_key: "your-key-here"
  timeout: 30
```

Pass it to any script with `--config config/my_settings.yaml`.

---

## Detailed Usage

### The 7-Step Workflow

This SDK implements Dify's application creation workflow as a linear pipeline:

#### Step 1-2: Create or Import an Application

```python
from dify_app_creator.client import DifyAppCreator
from dify_app_creator.models.app import AppMode

creator = DifyAppCreator("http://localhost/console/api", "your-key")

# Create from scratch
app = creator.create_app("My Bot", AppMode.CHAT, description="A helpful bot")

# Or import from DSL
response = creator.import_from_dsl(yaml_content="...", name="Imported Bot")
```

**Available app modes:** `chat`, `completion`, `workflow`, `advanced-chat`, `agent-chat`

#### Step 3-4: Configure Model, Prompt, and Features

```python
from dify_app_creator.models.app import ModelConfig, FeatureConfig, PromptVariable, CompletionParams

config = ModelConfig(
    provider="openai",
    model_id="gpt-4",
    prompt_template="You are {{role}}. Help the user with {{topic}}.",
    prompt_variables=[
        PromptVariable(key="role", name="Role"),
        PromptVariable(key="topic", name="Topic"),
    ],
    completion_params=CompletionParams(temperature=0.5, max_tokens=1024),
    opening_statement="Hello! How can I help?",
)

features = FeatureConfig(
    citation=True,
    suggested_questions_after_answer=True,
)

creator.configure_model(app.id, config, features)
```

#### Step 5: Debug and Preview

```python
# Blocking call — returns the full response
response = creator.debug_chat(app.id, "What can you help with?", inputs={"role": "assistant", "topic": "coding"})
print(response)

# Or stream token-by-token
for chunk in creator.debug.send_chat_message(app.id, "Hello"):
    print(chunk, end="", flush=True)
```

#### Step 6: Deploy

```python
# Enable API + web app
creator.deploy(app.id, enable_api=True, enable_site=True)

# Generate an API key
key = creator.deployment.generate_api_key(app.id)

# Get an embed script for external websites
script = creator.deployment.generate_embed_script(token="share-token", bot_name="My Bot")
print(script)
```

#### Step 7: Monitor

```python
stats = creator.get_statistics(app.id, start="2025-01-01", end="2025-01-31")
print(stats["messages"])
print(stats["token_costs"])

# Browse conversation logs
logs = creator.monitoring.get_chat_messages(app.id, page=1, limit=20)
```

### CLI Scripts

Each script supports `--help` for full option documentation:

```bash
python scripts/create_app.py --help
python scripts/debug_app.py --help
python scripts/deploy_app.py --help
python scripts/monitor_app.py --help
python scripts/import_dsl.py --help
```

---

## Development

### Running Tests

```bash
PYTHONPATH=src pytest tests/ -v
```

### Code Style

- Python 3.10+ with type hints on all public APIs
- Docstrings follow Google style (Args, Returns, Raises)
- One responsibility per module in `api/`

---

## Workflow Diagram

```
┌───────────────────┐     ┌──────────────────────┐     ┌─────────────────────────┐
│ Step 1: App Type  │────>│ Step 2: Initialize   │────>│ Step 3: Model & Prompt  │
│ Selection         │     │ (create or import)   │     │ Configuration           │
└───────────────────┘     └──────────────────────┘     └────────────┬────────────┘
                                                                    │
                                                                    v
┌───────────────────┐     ┌──────────────────────┐     ┌─────────────────────────┐
│ Step 7: Monitor   │<────│ Step 6: Deploy       │<────│ Step 4: Feature Config  │
│ & Optimize        │     │ (API, web, embed)    │     │                         │
└───────────────────┘     └──────────────────────┘     └────────────┬────────────┘
                                                                    │
                                                                    v
                                                       ┌─────────────────────────┐
                                                       │ Step 5: Debug & Preview │
                                                       └─────────────────────────┘
```

---

## References

- [Dify GitHub Repository](https://github.com/langgenius/dify)
- [Dify Documentation](https://docs.dify.ai)
- [Dify API Reference](https://docs.dify.ai/guides/application-publishing/developing-with-apis)

---

## License

MIT License — see [LICENSE](LICENSE) for details.
