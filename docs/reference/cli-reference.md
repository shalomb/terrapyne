# CLI Command Reference

Terrapyne provides the `tfc` command-line tool. Every command supports the `--format json` flag for structured output.

## Global Options

- `--version`: Show version and exit.
- `--quiet` / `-q`: Suppress all UI output (data only).
- `--debug`: Enable API call tracing and verbose logging.
- `--help`: Show help message and exit.

---

## `tfc api`
Low-level authenticated HTTP gateway to the Terraform Cloud REST API.

- `tfc api <endpoint>`: Execute an authenticated request against any TFC endpoint with automatic `{organization}` and `{workspace}` placeholder resolution.
  - `-X, --method`: HTTP method (`GET`, `POST`, `PATCH`, `DELETE`, `PUT`).
  - `-F, --field`: Set query parameter (GET) or JSON body field (POST/PATCH/PUT) via `key=value`.
  - `-i, --input`: Provide JSON body payload from file, string, or `-` (stdin).
  - `-o, --organization`: Organization override for `{organization}` placeholder.
  - `-w, --workspace`: Workspace override for `{workspace}` placeholder.
  - `-H, --host`: Hostname override (e.g. `app.eu.terraform.io` or private TFE host).
  - `--paginate`: Automatically follow pagination links and aggregate items.
  - `--raw`: Emit unformatted raw response text.

---

## `tfc explore`
Query organization-wide workspace, provider, module, and Terraform version inventory via TFC Explorer. *(Note: `tfc explorer` is available as an identical alias).*

- `workspaces`: Query organization-wide workspace inventory, drift status, run health, and RUM metrics.
  - `-o, --organization`: TFC organization name.
  - `-s, --search`: Filter workspaces containing substring.
  - `--project`: Filter by project name or ID (`prj-*`).
  - `--drifted`: Filter for drifted workspaces.
  - `--failed-checks`: Filter for workspaces with failed health checks.
  - `-w, --where`: Custom filter expression (`field=val`, `field!=val`, `field~val`, `field!~val`, `field>=val`, `field<=val`, `field>val`, `field<val`). Repeatable.
  - `--sort`: Sort field.
  - `--fields`: Comma-separated fields to return.
  - `-n, --limit`: Maximum results to return.
  - `--csv`: Export results as CSV directly to stdout.
  - `-f, --format`: Output format (`table`, `json`).
- `providers`: Query organization-wide Terraform provider inventory and workspace distribution.
  - `-o, --organization`: TFC organization name.
  - `-s, --search`: Filter providers containing substring.
  - `--version`: Filter by provider version.
  - `-w, --where`: Custom filter expression. Repeatable.
  - `--sort`: Sort field (default: `-workspace_count`).
  - `--fields`: Comma-separated fields to return.
  - `-n, --limit`: Maximum results to return.
  - `--csv`: Export results as CSV directly to stdout.
  - `-f, --format`: Output format (`table`, `json`).
- `modules`: Query organization-wide Terraform module inventory and workspace distribution.
  - `-o, --organization`: TFC organization name.
  - `-s, --search`: Filter modules containing substring.
  - `--version`: Filter by module version.
  - `-w, --where`: Custom filter expression. Repeatable.
  - `--sort`: Sort field (default: `-workspace_count`).
  - `--fields`: Comma-separated fields to return.
  - `-n, --limit`: Maximum results to return.
  - `--csv`: Export results as CSV directly to stdout.
  - `-f, --format`: Output format (`table`, `json`).
- `versions`: Query organization-wide Terraform version inventory and workspace distribution.
  - `-o, --organization`: TFC organization name.
  - `-s, --search`: Filter versions containing substring.
  - `-w, --where`: Custom filter expression. Repeatable.
  - `--sort`: Sort field (default: `-workspace_count`).
  - `--fields`: Comma-separated fields to return.
  - `-n, --limit`: Maximum results to return.
  - `--csv`: Export results as CSV directly to stdout.
  - `-f, --format`: Output format (`table`, `json`).

---

## `tfc workspace`
Workspace management and inspection.

- `list`: List workspaces in an organization.
- `show`: Show detailed workspace information.
- `health`: Show workspace health snapshot (status, active runs, latest commit).
- `vcs`: Show VCS configuration for a workspace.
- `variables`: List variables in a workspace. *(Legacy — prefer `workspace var list`)*
- `var-set`: Create or update workspace variables. *(Legacy — prefer `workspace var set`)*
- `var-rm`: Remove a workspace variable. *(Legacy — prefer `workspace var remove`)*
- `var-copy`: Copy all variables from one workspace to another. *(Legacy — prefer `workspace var copy`)*
- `open`: Open workspace in browser.
- `clone`: Clone a workspace with optional variables and VCS configuration.
- `create`: Create a new workspace.
- `update`: Update workspace configuration (name, Terraform version, execution mode, project).
- `delete`: Delete a workspace.
- `costs`: Show workspace TCO — total monthly cost from the latest cost estimate.

### `tfc workspace var`
Unified variable management subgroup.

- `list`: List variables for a workspace.
- `set`: Create or update a variable (`--key`, `--value`, `--category`, `--sensitive`).
- `remove`: Remove a variable by key (`--force` to skip confirmation).
- `copy`: Copy all variables from one workspace to another (`--overwrite` to replace existing).

### `tfc workspace triggers`
Run trigger relationship management.

- `list`: List upstream run trigger sources for a workspace.
- `add`: Add an upstream workspace as a run trigger source (`--source`).
- `remove`: Remove a run trigger by its ID (`--trigger-id`, `--force`).

---

## `tfc run`
Run management and monitoring.

- `list`: List runs for a workspace.
- `show`: Show detailed information for a specific run.
- `plan`: Create a new plan (run) for a workspace.
- `logs`: Fetch and print the logs for a specific run.
- `apply`: Apply infrastructure changes.
- `errors`: Find errored runs across workspaces.
- `trigger`: Trigger a new run with optional targeting or replacement.
- `watch`: Watch run progress until complete. Use `--auto-apply` to automatically confirm the run once planning or cost-estimation completes and wait for the apply to finish; use `--comment`/`-m` to attach a comment to the apply action.
- `follow`: Follow a run's logs in real-time.
- `discard`: Discard a run that is in a non-terminal state.
- `cancel`: Cancel a run that is currently planning or applying.
- `parse-plan`: Parse plain text terraform plan output.

---

## `tfc project`
Project discovery and cost aggregation.

- `list`: List all projects in organization (`--search` / `-s` to filter by name or wildcard).
- `find`: Find projects matching a pattern (`--format json` for structured output).
- `show`: Show project details and workspaces (accepts project name or `prj-*` ID).
- `teams`: List team access for a project.
- `costs`: Aggregate cost estimates across all workspaces in a project.

---

## `tfc state`
State version and output management.

- `list`: List state versions for a workspace.
- `show`: Show state version metadata.
- `pull`: Download state JSON to stdout (like `terraform state pull`).
- `outputs`: List outputs from a state version or show a single output. Use `--raw` for unquoted values.

---

## `tfc team`
Team and membership management.

- `list`: List teams in an organization.
- `show`: Show detailed team information.
- `create`: Create a new team.
- `update`: Update team information.
- `delete`: Delete a team.
- `members`: List members of a team.
- `add-member`: Add a user to a team.
- `remove-member`: Remove a user from a team.

---

## `tfc varset`
Variable set management.

- `list`: List variable sets in an organization.
- `show`: Show variables in a variable set.
- `apply`: Apply a variable set to a workspace (`--workspace`).
- `remove`: Remove a variable set from a workspace (`--workspace`).

---

## `tfc vcs`
VCS connection and repository management.

- `list`: List VCS connections in an organization.
- `show`: Show VCS configuration for a workspace.
- `repos`: List available repositories for all VCS connections.

---

## `tfc debug`
Troubleshooting and diagnostic tools.

- `run`: Diagnose run failures with log analysis.
- `workspace`: Check workspace health and configuration.

---

## `tfc harness`
Agent harness and execution session management (ADR-007).

- `exec`: Run a child command with explicit session-authorized deletion grants.
  - `--allow-delete`: Comma-separated list of deletion classes to authorize (`workspace`, `var`, `varset`, `team`, `trigger`, `api`, or `all`).
  - Usage: `tfc harness exec --allow-delete=workspace -- <command>`

