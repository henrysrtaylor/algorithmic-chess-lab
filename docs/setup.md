# Setup

## Prerequisites

- Python 3.12 or later
- [Git](https://git-scm.com/downloads)
- [uv](https://docs.astral.sh/uv/)

Azure CLI and an LLM deployment are optional; they are only needed for the LLM
agent. Random, Greedy, Minimax, and MCTS run locally without Azure credentials.

### Install uv

On Windows, run in PowerShell:

```powershell
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

On Linux or macOS:

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

## Clone the repository

```powershell
git clone https://github.com/henrysrtaylor/algorithmic-chess-lab.git
cd algorithmic-chess-lab
```

## Dependencies

From the project root, install the project dependencies:

```powershell
uv sync
```

This creates or updates `.venv` and installs the project and development
dependencies. Use `uv run` for the commands below; manual virtual-environment
activation is not required.

## Play a game

Configure the players and game settings in [app/main.py](../app/main.py).
The current example uses a human as White and an LLM as Black in the GUI.

To play without an LLM host, change the Black configuration to:

```python
black_config: AgentConfig = make_config("random")
```

Alternatively, complete the [optional LLM setup](#optional-llm-setup) below.
Then run from the project root:

```powershell
uv run python -m app.main
```

See [Playing games](playing-games.md) for GUI controls and headless examples,
and [Agent configuration](agent-configuration.md) for local agent settings.

## Run a tournament

Edit the grids and move limit in [app/tournament.py](../app/tournament.py), then
run:

```powershell
uv run python -m app.tournament
```

The supplied tournament uses local agents and does not require LLM configuration.
Results are saved under `eval/` as CSV traces and JSON summaries. See
[Tournaments](tournaments.md) for details.

## Optional LLM setup

Skip this section when using only local agents.

We currently use Microsoft Foundry as our LLM host.

The project uses the OpenAI SDK (`openai`), `azure-identity` for Microsoft Entra
authentication, and `python-dotenv`, without LangChain. LLM moves make billable
API requests.

### Environment configuration

From the project root, copy the [environment template](../.env.example) if you
do not already have a local `.env`:

```powershell
Copy-Item .env.example .env
```

Fill in these values in `.env`:

- `LLM_ENDPOINT`: the OpenAI SDK-compatible base URL, including your host's API
  path (for example, `/v1/` or `/openai/v1/`). Use an inference endpoint, not a
  project-management URL.
- `LLM_MODEL`: the model identifier accepted by your host. On Azure this is the
  deployment name, which may differ from the underlying model name. The template
  uses `gpt-5.5`; change it to match your host.

`.env` and its local variants are ignored by Git; `.env.example` contains no
credentials and is safe to commit. `LLMConfig` loads the root `.env` when created;
values already set in your shell take precedence.

### Authentication

Authentication depends on your host; endpoint compatibility does not imply the
same authentication method. Our current local setup uses Microsoft Entra through
the [Azure CLI](https://learn.microsoft.com/en-us/cli/azure/install-azure-cli):

```powershell
az login
```

Use `az login --tenant YOUR-TENANT-ID` if needed. Your user needs an inference role
on the Azure resource, such as **Cognitive Services OpenAI User** for Azure OpenAI
models. Signing in alone does not grant model access. Azure CLI manages the login
session; do not put access tokens in `.env`.

Other hosts are acceptable if their APIs support the OpenAI SDK and the strict
JSON structured output used for legal moves. The current client uses Azure CLI
authentication; other hosts may require adapting authentication in
[llm_agent.py](../chesslab/agents/llm_agent.py). Follow your host's authentication
instructions and never commit credentials.
