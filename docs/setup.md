# Environment variables setup

Environment configuration is optional for existing chess agents and games.
It is only needed if you want to use an LLM host.

Any host with an OpenAI SDK-compatible API is acceptable. Use the endpoint,
model name, and authentication required by your chosen host.

We currently use Microsoft Foundry as our LLM host.

The LLM chess agent and connection code are not implemented yet; existing games
are unchanged.

The project includes the OpenAI SDK (`openai`), `azure-identity` for Microsoft
Entra authentication, and `python-dotenv` for direct SDK calls without LangChain.

## Dependencies

From the project root, install the project dependencies:

```powershell
uv sync
```

## Environment configuration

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
credentials and is safe to commit. Installing `python-dotenv` alone does not load
`.env`; explicit loading will be added with the connection code. This setup makes
no API calls.

## Authentication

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

Other hosts may require an API key or another credential instead; they do not
require `az login`. Follow your host's authentication instructions and never
commit credentials.

## Planned SDK connection

The client will use `LLM_ENDPOINT` as the OpenAI SDK's `base_url` and `LLM_MODEL`
as the request's `model`, with the authentication required by the host.
For our current Azure CLI setup, `AzureCliCredential()` and
`get_bearer_token_provider(credential, "https://cognitiveservices.azure.com/.default")`
will supply refreshable tokens through the SDK's `api_key` parameter.
