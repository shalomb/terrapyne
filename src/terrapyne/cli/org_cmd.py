"""Organization CLI commands."""

from __future__ import annotations

import typer

from terrapyne.cli.context_helpers import get_client, validate_context
from terrapyne.cli.error_handlers import handle_cli_errors
from terrapyne.cli.output_helpers import effective_format
from terrapyne.rendering.logging import console
from terrapyne.rendering.rich_tables import (
    render_organization_detail,
    render_organizations,
)

app = typer.Typer(help="Organization discovery and inspection commands")


@app.callback(invoke_without_command=True)
def _show_help(ctx: typer.Context) -> None:
    if ctx.invoked_subcommand is None:
        console.print(ctx.get_help())


@app.command("list")
@handle_cli_errors
def org_list(
    ctx: typer.Context,
    search: str | None = typer.Option(
        None, "--search", "-s", help="Filter organizations by wildcard pattern or substring"
    ),
    limit: int = typer.Option(100, "--limit", "-n", help="Maximum number of organizations to show"),
    output_format: str = typer.Option("table", "--format", "-f", help="Output format: table, json"),
) -> None:
    """List accessible organizations without requiring an organization context."""
    with get_client(ctx) as client:
        orgs_iter, total_count = client.organizations.list(search=search)
        orgs = list(orgs_iter)[:limit]
        fmt = effective_format(ctx, output_format)

        if not orgs:
            if fmt == "json":
                from terrapyne.cli.output_helpers import emit_json

                emit_json([])
                return
            if search:
                console.print(f"[yellow]No organizations found matching '{search}'[/yellow]")
            else:
                console.print("[yellow]No organizations found[/yellow]")
            return

        if fmt == "json":
            from terrapyne.cli.output_helpers import emit_json

            emit_json([o.model_dump(mode="json") for o in orgs])
            return

        title = f"Organizations matching '{search}'" if search else "Organizations"
        render_organizations(orgs, title=title, total_count=total_count)


@app.command("show")
@handle_cli_errors
def org_show(
    ctx: typer.Context,
    organization: str | None = typer.Argument(
        None, help="Organization name (auto-detected from context if available)"
    ),
    organization_option: str | None = typer.Option(
        None, "--organization", "-o", help="TFC organization"
    ),
    output_format: str = typer.Option("table", "--format", "-f", help="Output format: table, json"),
) -> None:
    """Show organization details and metadata."""
    target_org = organization or organization_option
    if target_org:
        org = target_org
    else:
        org, _ = validate_context(None, ctx=ctx)

    with get_client(ctx, organization=org) as client:
        org_obj = client.organizations.get(org)

        if effective_format(ctx, output_format) == "json":
            from terrapyne.cli.output_helpers import emit_json

            emit_json(org_obj.model_dump(mode="json"))
            return

        render_organization_detail(org_obj)
