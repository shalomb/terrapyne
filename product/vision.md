[← AGENTS](../AGENTS.md)

# Vision

**For** platform engineers, SREs and automation authors **who** script HCP Terraform and Terraform Enterprise, **Terrapyne** is a typed Python SDK and scriptable CLI **that** turns the JSON:API into validated models and pipe-friendly commands.
**Unlike** raw REST calls, the web UI or the Terraform provider for TFE, **it** works from the shell, from Python and from autonomous agents with the same contract: typed errors, JSON output and safe defaults.

## Outcomes

- An engineer answers "what is running, failing or drifting?" across an organization from one command.
- A Python script uses `TFCClient` without hand-writing pagination, polling or JSON:API parsing.
- An agent uses the CLI non-interactively and cannot delete resources without a session grant.
- Plan output is machine-readable even when only plain-text logs exist.

## Out of scope

- Replacing the Terraform CLI or running `terraform plan`/`apply` locally (`tfc local` only detects the runner).
- Managing HCP Terraform as code; use the `tfe` Terraform provider.
- A GUI or web dashboard.
