"""Main CLI entry point for terrapyne."""

from __future__ import annotations

import sys
from pathlib import Path

import typer

from terrapyne.cli import (
    api_cmd,
    debug_cmd,
    explore_cmd,
    harness_cmd,
    local_cmd,
    profile_cmd,
    project_cmd,
    run_cmd,
    state_cmd,
    team_cmd,
    varset_cmd,
    vcs_cmd,
    workspace_cmd,
)
from terrapyne.cli.output_helpers import configure_for_agent_context, set_quiet_mode
from terrapyne.rendering.logging import console

# Use the invocation name (e.g., "tfc" or "terrapyne") instead of hardcoded name
_prog = Path(sys.argv[0]).name
app = typer.Typer(
    name=_prog,
    help="Terraform Cloud CLI orchestrator for DevOps engineers",
)
# Add profile commands
app.add_typer(profile_cmd.app, name="profile")

# Add raw API gateway command (escape hatch)

app.command(
    name="api",
    help=(
        "Low-level escape hatch for raw TFC/TFE REST API endpoints. "
        "Prefer high-level subcommands ('tfc workspace', 'tfc run', etc.)"
    ),
)(api_cmd.api_command)

# Add workspace commands
app.add_typer(workspace_cmd.app, name="workspace")

# Add run commands
app.add_typer(run_cmd.app, name="run")

# Add team commands
app.add_typer(team_cmd.app, name="team")

# Add VCS commands
app.add_typer(vcs_cmd.app, name="vcs")

# Add debug commands
app.add_typer(debug_cmd.app, name="debug")

# Add project commands
app.add_typer(project_cmd.app, name="project")

# Add state commands
app.add_typer(state_cmd.app, name="state")

# Add varset commands
app.add_typer(varset_cmd.app, name="varset")

# Add local runner commands
app.add_typer(local_cmd.app, name="local")

# Add agent harness commands
app.add_typer(harness_cmd.harness_app, name="harness")

# Add explore commands
app.add_typer(explore_cmd.app, name="explore")
app.add_typer(explore_cmd.app, name="explorer", hidden=True)


def version_callback(value: bool) -> None:
    """Show version and exit."""
    if value:
        console.print("terrapyne version 0.1.0")
        raise typer.Exit()


@app.callback(invoke_without_command=True)
def main(
    ctx: typer.Context,
    version: bool | None = typer.Option(
        None,
        "--version",
        callback=version_callback,
        is_eager=True,
        help="Show version and exit",
    ),
    quiet: bool = typer.Option(
        False,
        "--quiet",
        "-q",
        help="Suppress all UI output (data only)",
    ),
    debug: bool = typer.Option(
        False,
        "--debug",
        help="Enable API call tracing and verbose logging",
    ),
    cache_ttl: int = typer.Option(
        0,
        "--cache-ttl",
        help="Cache API responses for N seconds (0 to disable)",
    ),
    profile: str | None = typer.Option(
        None,
        "--profile",
        "-p",
        help="Use a specific configuration profile",
    ),
) -> None:
    """Terraform Cloud CLI orchestrator for DevOps engineers."""
    from terrapyne.cli.output_helpers import setup_logging

    # Detect agent/automation context before anything else so all downstream
    # commands inherit the right console state and output defaults.
    agent_ctx = configure_for_agent_context()

    set_quiet_mode(quiet)
    setup_logging(debug)

    # Initialize ctx.obj if it's None or not a dict
    if ctx.obj is None or not isinstance(ctx.obj, dict):
        ctx.obj = {}

    ctx.obj["cache_ttl"] = cache_ttl
    ctx.obj["agent_context"] = agent_ctx
    ctx.obj["profile"] = profile

    if debug and agent_ctx.is_agent:
        console.print(f"[dim]Agent context detected: {agent_ctx.reason}[/dim]")

    if ctx.invoked_subcommand is None and not quiet:
        console.print(ctx.get_help())
