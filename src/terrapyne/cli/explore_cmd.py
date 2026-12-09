"""Typer subcommands for HCP Terraform Explorer."""

from __future__ import annotations

from typing import Annotated

import typer

from terrapyne.api.explorer import compile_explorer_filters
from terrapyne.cli.context_helpers import get_client, validate_context
from terrapyne.cli.error_handlers import handle_cli_errors
from terrapyne.cli.output_helpers import effective_format, emit_json
from terrapyne.rendering.rich_tables import (
    render_explorer_modules,
    render_explorer_providers,
    render_explorer_tf_versions,
    render_explorer_workspaces,
)

app = typer.Typer(
    help="Query organization-wide workspace, provider, module, and Terraform version inventory via TFC Explorer"
)


@app.command("workspaces")
@handle_cli_errors
def explore_workspaces(
    ctx: typer.Context,
    organization: Annotated[
        str | None, typer.Option("--organization", "-o", help="TFC organization name")
    ] = None,
    search: Annotated[
        str | None, typer.Option("--search", "-s", help="Filter workspaces containing substring")
    ] = None,
    project: Annotated[
        str | None, typer.Option("--project", help="Filter by project name or external ID (prj-*)")
    ] = None,
    drifted: Annotated[
        bool, typer.Option("--drifted", help="Filter for drifted workspaces")
    ] = False,
    failed_checks: Annotated[
        bool,
        typer.Option("--failed-checks", help="Filter for workspaces with failed health checks"),
    ] = False,
    where: Annotated[
        list[str] | None,
        typer.Option(
            "--where", "-w", help="Custom filter expression (e.g. key=val, key!=val, key~val)"
        ),
    ] = None,
    sort: Annotated[str | None, typer.Option("--sort", help="Sort field")] = None,
    fields: Annotated[
        str | None, typer.Option("--fields", help="Comma-separated fields to return")
    ] = None,
    limit: Annotated[
        int | None, typer.Option("--limit", "-n", help="Maximum results to return")
    ] = None,
    csv: Annotated[
        bool, typer.Option("--csv", help="Export results as CSV directly to stdout")
    ] = False,
    output_format: Annotated[
        str, typer.Option("--format", "-f", help="Output format: table, json")
    ] = "table",
) -> None:
    """Query organization-wide workspace health, drift, and metadata."""
    org, _ = validate_context(organization=organization, ctx=ctx)

    extra_filters: list[tuple[str, str, str]] = []
    if search:
        extra_filters.append(("workspace_name", "contains", search))
    if project:
        if project.startswith("prj-"):
            extra_filters.append(("project_external_id", "is", project))
        else:
            extra_filters.append(("project_name", "is", project))
    if drifted:
        extra_filters.append(("drifted", "is", "true"))
    if failed_checks:
        extra_filters.append(("all_checks_succeeded", "is", "false"))

    compiled_filters = compile_explorer_filters(
        expressions=where,
        extra_filters=extra_filters if extra_filters else None,
    )

    with get_client(ctx, organization=org) as client:
        if csv or output_format.lower() == "csv":
            csv_text = client.explorer.export_csv(
                "workspaces",
                organization=org,
                filters=compiled_filters,
                sort=sort,
                fields=fields,
            )
            print(csv_text, end="")
            return

        rows = client.explorer.query(
            "workspaces",
            organization=org,
            filters=compiled_filters,
            sort=sort,
            fields=fields,
            limit=limit,
        )

        fmt = effective_format(ctx, output_format)
        if fmt == "json":
            emit_json([r.model_dump(mode="json") for r in rows])
            return

        render_explorer_workspaces(rows, title=f"Explorer Workspaces in {org}")


@app.command("providers")
@handle_cli_errors
def explore_providers(
    ctx: typer.Context,
    organization: Annotated[
        str | None, typer.Option("--organization", "-o", help="TFC organization name")
    ] = None,
    search: Annotated[
        str | None, typer.Option("--search", "-s", help="Filter providers containing substring")
    ] = None,
    version: Annotated[
        str | None, typer.Option("--version", help="Filter by provider version")
    ] = None,
    where: Annotated[
        list[str] | None, typer.Option("--where", "-w", help="Custom filter expression")
    ] = None,
    sort: Annotated[
        str | None,
        typer.Option("--sort", help="Sort field (default: -workspace_count)"),
    ] = "-workspace_count",
    fields: Annotated[
        str | None, typer.Option("--fields", help="Comma-separated fields to return")
    ] = None,
    limit: Annotated[
        int | None, typer.Option("--limit", "-n", help="Maximum results to return")
    ] = None,
    csv: Annotated[
        bool, typer.Option("--csv", help="Export results as CSV directly to stdout")
    ] = False,
    output_format: Annotated[
        str, typer.Option("--format", "-f", help="Output format: table, json")
    ] = "table",
) -> None:
    """Query organization-wide Terraform provider inventory and workspace usage."""
    org, _ = validate_context(organization=organization, ctx=ctx)

    extra_filters: list[tuple[str, str, str]] = []
    if search:
        extra_filters.append(("name", "contains", search))
    if version:
        extra_filters.append(("version", "is", version))

    compiled_filters = compile_explorer_filters(
        expressions=where,
        extra_filters=extra_filters if extra_filters else None,
    )

    with get_client(ctx, organization=org) as client:
        if csv or output_format.lower() == "csv":
            csv_text = client.explorer.export_csv(
                "providers",
                organization=org,
                filters=compiled_filters,
                sort=sort,
                fields=fields,
            )
            print(csv_text, end="")
            return

        rows = client.explorer.query(
            "providers",
            organization=org,
            filters=compiled_filters,
            sort=sort,
            fields=fields,
            limit=limit,
        )

        fmt = effective_format(ctx, output_format)
        if fmt == "json":
            emit_json([r.model_dump(mode="json") for r in rows])
            return

        render_explorer_providers(rows, title=f"Explorer Providers in {org}")


@app.command("modules")
@handle_cli_errors
def explore_modules(
    ctx: typer.Context,
    organization: Annotated[
        str | None, typer.Option("--organization", "-o", help="TFC organization name")
    ] = None,
    search: Annotated[
        str | None, typer.Option("--search", "-s", help="Filter modules containing substring")
    ] = None,
    version: Annotated[
        str | None, typer.Option("--version", help="Filter by module version")
    ] = None,
    where: Annotated[
        list[str] | None, typer.Option("--where", "-w", help="Custom filter expression")
    ] = None,
    sort: Annotated[
        str | None,
        typer.Option("--sort", help="Sort field (default: -workspace_count)"),
    ] = "-workspace_count",
    fields: Annotated[
        str | None, typer.Option("--fields", help="Comma-separated fields to return")
    ] = None,
    limit: Annotated[
        int | None, typer.Option("--limit", "-n", help="Maximum results to return")
    ] = None,
    csv: Annotated[
        bool, typer.Option("--csv", help="Export results as CSV directly to stdout")
    ] = False,
    output_format: Annotated[
        str, typer.Option("--format", "-f", help="Output format: table, json")
    ] = "table",
) -> None:
    """Query organization-wide Terraform module inventory and workspace usage."""
    org, _ = validate_context(organization=organization, ctx=ctx)

    extra_filters: list[tuple[str, str, str]] = []
    if search:
        extra_filters.append(("name", "contains", search))
    if version:
        extra_filters.append(("version", "is", version))

    compiled_filters = compile_explorer_filters(
        expressions=where,
        extra_filters=extra_filters if extra_filters else None,
    )

    with get_client(ctx, organization=org) as client:
        if csv or output_format.lower() == "csv":
            csv_text = client.explorer.export_csv(
                "modules",
                organization=org,
                filters=compiled_filters,
                sort=sort,
                fields=fields,
            )
            print(csv_text, end="")
            return

        rows = client.explorer.query(
            "modules",
            organization=org,
            filters=compiled_filters,
            sort=sort,
            fields=fields,
            limit=limit,
        )

        fmt = effective_format(ctx, output_format)
        if fmt == "json":
            emit_json([r.model_dump(mode="json") for r in rows])
            return

        render_explorer_modules(rows, title=f"Explorer Modules in {org}")


@app.command("versions")
@handle_cli_errors
def explore_versions(
    ctx: typer.Context,
    organization: Annotated[
        str | None, typer.Option("--organization", "-o", help="TFC organization name")
    ] = None,
    search: Annotated[
        str | None,
        typer.Option("--search", "-s", help="Filter Terraform versions containing substring"),
    ] = None,
    where: Annotated[
        list[str] | None, typer.Option("--where", "-w", help="Custom filter expression")
    ] = None,
    sort: Annotated[
        str | None,
        typer.Option("--sort", help="Sort field (default: -workspace_count)"),
    ] = "-workspace_count",
    fields: Annotated[
        str | None, typer.Option("--fields", help="Comma-separated fields to return")
    ] = None,
    limit: Annotated[
        int | None, typer.Option("--limit", "-n", help="Maximum results to return")
    ] = None,
    csv: Annotated[
        bool, typer.Option("--csv", help="Export results as CSV directly to stdout")
    ] = False,
    output_format: Annotated[
        str, typer.Option("--format", "-f", help="Output format: table, json")
    ] = "table",
) -> None:
    """Query organization-wide Terraform version inventory and workspace distribution."""
    org, _ = validate_context(organization=organization, ctx=ctx)

    extra_filters: list[tuple[str, str, str]] = []
    if search:
        extra_filters.append(("version", "contains", search))

    compiled_filters = compile_explorer_filters(
        expressions=where,
        extra_filters=extra_filters if extra_filters else None,
    )

    with get_client(ctx, organization=org) as client:
        if csv or output_format.lower() == "csv":
            csv_text = client.explorer.export_csv(
                "versions",
                organization=org,
                filters=compiled_filters,
                sort=sort,
                fields=fields,
            )
            print(csv_text, end="")
            return

        rows = client.explorer.query(
            "versions",
            organization=org,
            filters=compiled_filters,
            sort=sort,
            fields=fields,
            limit=limit,
        )

        fmt = effective_format(ctx, output_format)
        if fmt == "json":
            emit_json([r.model_dump(mode="json") for r in rows])
            return

        render_explorer_tf_versions(rows, title=f"Explorer Terraform Versions in {org}")
