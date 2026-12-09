# Terrapyne

[![CI](https://github.com/shalomb/terrapyne/actions/workflows/pytest.yaml/badge.svg)](https://github.com/shalomb/terrapyne/actions/workflows/pytest.yaml)
[![Python 3.12+](https://img.shields.io/badge/python-3.12%2B-3776AB.svg?logo=python&logoColor=white)](https://www.python.org/downloads/)
[![License: Apache 2.0](https://img.shields.io/badge/license-Apache%202.0-blue.svg)](LICENSE)
[![Typed: Pydantic v2](https://img.shields.io/badge/typed-pydantic%20v2-E92063.svg)](https://docs.pydantic.dev/)
[![Code style: Ruff](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/astral-sh/ruff/main/assets/badge/v2.json)](https://github.com/astral-sh/ruff)
[![Status: Alpha](https://img.shields.io/badge/status-alpha-orange.svg)](CHANGELOG.md)

**A typed Python SDK and a scriptable CLI for HCP Terraform (Terraform Cloud) and Terraform Enterprise.**

Terrapyne is one codebase with two front doors:

| | **SDK** — `import terrapyne` | **CLI** — `tfc` |
|---|---|---|
| For | Platform tooling, CI/CD, GitOps bots, portals, agents | Engineers at a terminal, shell scripts, pipelines |
| Gives you | Pydantic models, pagination, polling, typed errors | Task-shaped commands, rich tables, `--format json` |
| Built on | `httpx` + `pydantic` + `tenacity` | The SDK itself, via `typer` + `rich` |

The CLI is a thin layer over the SDK, so anything you can do at the prompt you can also do in Python, with the same models and the same behaviour.

## Why Terrapyne

The HCP Terraform REST API is complete but low level: JSON:API envelopes, cursor pagination, asynchronous runs that must be polled, and logs that must be fetched separately. Every team that automates against it ends up writing the same plumbing. Terrapyne is that plumbing, done once and tested.

**As a library**

- **Typed resources.** Workspaces, runs, plans, applies, projects, teams, state versions, variable sets and VCS connections are Pydantic v2 models, so editors and `mypy` catch mistakes before the API does.
- **Higher-order operations.** `runs.poll_until_complete()`, workspace cloning (with variables and VCS settings), run triggers and state output retrieval are single calls, not loops you maintain.
- **A clear error hierarchy.** `TFCNotFoundError`, `TFCAuthenticationError`, `TFCRateLimitError`, `TFCConflictError` and friends let you handle failures by type rather than by status code.
- **Retries and resilience.** Transient failures and rate limits are retried with backoff.
- **Plain-text plan parsing.** Remote runs only expose human-readable plan logs; `PlanParser` turns them into structured resource changes.

**As a CLI**

- **Built around questions, not endpoints.** `tfc run errors` finds what is failing across an organisation; `tfc workspace health` and `tfc run diagnostics` explain why.
- **Script-ready.** Every listing and show command supports `--format json`; `--quiet` suppresses UI output for clean piping into `jq`.
- **Context-aware.** Run inside a Terraform working directory and the organisation and workspace are detected from the backend configuration.
- **Profiles.** Named profiles switch between organisations and hosts, including Terraform Enterprise.
- **Agent-friendly.** Predictable, structured output and non-interactive defaults make it a safe tool surface for LLM agents.

## Installation

Terrapyne is a standard `pyproject.toml` project managed with [uv](https://docs.astral.sh/uv/). It is not yet on PyPI, so install from GitHub:

```bash
# Run the CLI without installing anything
uvx --from git+https://github.com/shalomb/terrapyne tfc --help

# Install the CLI as a tool on your PATH
uv tool install git+https://github.com/shalomb/terrapyne

# Add the SDK to your project
uv add git+https://github.com/shalomb/terrapyne
```

Requires Python 3.12 or later.

## Authentication

Terrapyne reuses your existing Terraform credentials. A token is resolved in this order:

1. The `TFC_TOKEN` environment variable
2. Terraform's credentials file, `~/.terraform.d/credentials.tfrc.json` (as written by `terraform login`)

## CLI quick start

```bash
# What is failing across the organisation right now?
tfc run errors

# Why is this workspace unhealthy?
tfc workspace health my-workspace

# Stream logs from a run in progress
tfc run follow run-AbC123xyz

# Read a state output for use in a script
tfc state outputs my-workspace db_endpoint --raw

# Trigger a plan and wait for it, with machine-readable output
tfc run trigger my-workspace --format json

# Clone a workspace, its variables and VCS settings
tfc workspace clone app-staging app-pentest --with-variables --with-vcs

# Compose with standard Unix tools
tfc workspace list --search app- --format json | jq -r '.[].name'
```

Command groups: `workspace`, `run`, `project`, `team`, `state`, `varset`, `vcs`, `profile`, `debug`, `local`. `tfc api` is available as a low-level escape hatch for endpoints not yet covered. Run `tfc <group> --help` for details, or see the [CLI reference](docs/reference/cli-reference.md).

## SDK quick start

```python
from terrapyne import TFCClient

with TFCClient(organization="my-org") as client:
    ws = client.workspaces.get("web-frontend")

    run = client.runs.create(
        workspace_id=ws.id,
        message="Automated update via Terrapyne",
    )

    final = client.runs.poll_until_complete(
        run.id,
        callback=lambda r: print(f"status: {r.status.value}"),
    )

    print(f"{final.id} finished as {final.status.value}")
```

Handling failures by type:

```python
from terrapyne import TFCClient, TFCNotFoundError

with TFCClient(organization="my-org") as client:
    try:
        ws = client.workspaces.get("does-not-exist")
    except TFCNotFoundError:
        ...
```

The client exposes `workspaces`, `runs`, `projects`, `teams`, `state_versions`, `vcs`, `varsets` and `run_triggers`. See the [SDK guide](docs/reference/sdk.md) and the runnable scripts in [`examples/`](examples/).

## Troubleshoot

| Symptom | Try |
|---|---|
| `TFCAuthenticationError` or 401 | Set `TFC_TOKEN`, or run `terraform login` to write `~/.terraform.d/credentials.tfrc.json` |
| "No organization specified" | Pass `-o/--organization` to the subcommand, run inside a directory with a Terraform `cloud`/`remote` backend, or select one with `tfc profile use` |
| Unexpected API responses | Re-run with `tfc --debug ...` to trace each API call |
| Rate limiting on large organizations | Add `--cache-ttl 60` to reuse responses between calls |
| Agent cannot delete a resource | Destructive commands from agents need a session; see [ADR-007](docs/explanation/architecture/ADR-007-session-gated-deletions-for-agents.md) |

Bugs and feature requests: [GitHub issues](https://github.com/shalomb/terrapyne/issues).

## Documentation

| Topic | Link |
|---|---|
| SDK reference | [docs/reference/sdk.md](docs/reference/sdk.md) |
| CLI reference | [docs/reference/cli-reference.md](docs/reference/cli-reference.md) |
| Architecture decisions | [docs/explanation/architecture/](docs/explanation/architecture/) |
| Plan parser design | [docs/explanation/plan-parser.md](docs/explanation/plan-parser.md) |
| Behaviour specifications | [docs/explanation/bdd-specifications.md](docs/explanation/bdd-specifications.md) |
| Examples | [examples/](examples/) |

## Development

Contributors and agents: start at [AGENTS.md](AGENTS.md).

Everything runs through [uv](https://docs.astral.sh/uv/); there is no virtualenv to activate and no `requirements.txt`.

```bash
uv sync                                     # create .venv with runtime + dev dependencies
uv run pytest                               # unit, integration and BDD tests
uv run ruff check . && uv run ruff format . # lint and format
uv run mypy src/                            # type check (blocking)
uv run ty check src/                        # type check with ty (advisory while in beta)
uv build                                    # build sdist and wheel
```

`make help` lists the full test ladder (`make test-fast` is the inner loop).

The project is developed test-first: Gherkin specifications in `tests/features/` describe behaviour, unit tests drive the implementation, and every commit follows the Conventional Commits format. See [CONTRIBUTING.md](CONTRIBUTING.md) for the workflow and [SECURITY.md](SECURITY.md) for reporting vulnerabilities.

## License

Licensed under the [Apache License, Version 2.0](LICENSE).
