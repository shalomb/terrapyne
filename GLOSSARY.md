# Glossary

Use these exact terms in ADRs, scenarios, code and docs. Terraform terms follow the [HCP Terraform documentation](https://developer.hashicorp.com/terraform/cloud-docs); only terms Terrapyne uses differently, or adds, need care here.

| Term | Meaning | Avoid |
|---|---|---|
| HCP Terraform | The SaaS platform at `app.terraform.io`. Terrapyne also supports Terraform Enterprise (self-hosted) via the host setting. | TFC (fine in code and the `tfc` command, not in prose headings) |
| Organization | The top-level HCP Terraform tenant that owns projects, workspaces and teams. | org (in prose), account |
| Project | A named group of workspaces inside an organization. | folder |
| Workspace | One Terraform configuration with its own state, variables and runs. | stack, environment |
| Run | One plan (and optional apply) executed in a workspace. | job, build, pipeline |
| Plan / Apply | The two phases of a run, each with its own status and log. | — |
| State version | One immutable snapshot of a workspace's state, with its outputs. | state file (unless the raw file is meant) |
| Variable set | Variables shared across workspaces or projects. | varset (in prose; fine in the command) |
| Run trigger | A link that queues a run in one workspace when another workspace applies. | — |
| SDK | The importable `terrapyne` Python package; `TFCClient` is its entry point. | library, API client |
| CLI | The `tfc` (alias `terrapyne`) command, built on the SDK. | tool, wrapper |
| Profile | A named set of CLI settings (host, organization, ...) selected with `tfc profile use`. | context, config |
| Workspace context | The organization and workspace detected from the Terraform backend in the current directory. | auto-detect |
| Escape hatch | `tfc api`: raw REST calls for endpoints without a high-level command. Use it last. | raw mode |
| Agent session | A time-boxed grant that lets an autonomous agent run destructive commands via `tfc harness exec` ([ADR-007](docs/explanation/architecture/ADR-007-session-gated-deletions-for-agents.md)). | — |
