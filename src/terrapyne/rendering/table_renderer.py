"""TableRenderer base class for unified table rendering.

This module provides a base class for rendering TFC entities as Rich tables.
It consolidates the logic from the 11+ render_* functions into a cohesive pattern.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from collections.abc import Sequence
from datetime import datetime
from typing import TYPE_CHECKING, Generic, TypeVar

from rich.panel import Panel
from rich.table import Table
from rich.text import Text

from terrapyne.rendering.logging import console

if TYPE_CHECKING:
    from rich.console import Console

    from terrapyne.models.diagnostic import Diagnostic
    from terrapyne.models.explorer import (
        ExplorerModuleRow,
        ExplorerProviderRow,
        ExplorerTFVersionRow,
        ExplorerWorkspaceRow,
    )
    from terrapyne.models.plan import Plan
    from terrapyne.models.project import Project
    from terrapyne.models.run import Run
    from terrapyne.models.workspace import Workspace

T = TypeVar("T")  # Generic entity type


class TableRenderer(ABC, Generic[T]):
    """Abstract base class for table renderers.

    Subclasses must implement:
    - get_title(): Return the table title
    - get_columns(): Return list of column names
    - get_row(entity): Return list of values for the entity
    """

    def get_title(self, count: int | None = None) -> str:
        """Get table title. Can be overridden by subclasses."""
        return "Table"

    @abstractmethod
    def get_columns(self) -> list[str]:
        """Return list of column names."""
        pass

    @abstractmethod
    def get_row(self, entity: T) -> list[str]:
        """Return list of values for a single entity."""
        pass

    def add_columns(self, table: Table) -> None:  # type: ignore[name-defined]
        """Add columns to table. Override to customise width/wrap per column."""
        for column in self.get_columns():
            table.add_column(column, style="cyan", no_wrap=False)

    def render(
        self,
        entities: Sequence[T],
        title: str | None = None,
        total_count: int | None = None,
        console_instance: Console | None = None,
    ) -> None:
        """Render entities as a Rich table.

        Args:
            entities: List of entities to render
            title: Optional custom table title
            total_count: Optional total count for pagination info
            console_instance: Optional Console instance (defaults to global console)
        """
        table = Table(
            title=title or self.get_title(),
            show_header=True,
            header_style="bold magenta",
        )

        # Add columns — subclasses may override add_columns() for custom widths
        self.add_columns(table)

        # Add rows
        for entity in entities:
            table.add_row(*self.get_row(entity))

        # Print table
        out_console = console_instance or console
        out_console.print(table)

        # Print pagination info if provided
        if total_count is not None:
            out_console.print(f"\n[dim]Showing: {len(entities)} of {total_count}[/dim]")
        else:
            out_console.print(f"\n[dim]Showing: {len(entities)}[/dim]")


class DetailRenderer(ABC, Generic[T]):
    """Abstract base class for detail renderers (single entity)."""

    @abstractmethod
    def get_title(self, entity: T) -> str:
        """Get title for the detail table."""
        pass

    @abstractmethod
    def get_fields(self, entity: T) -> list[tuple[str, str]]:
        """Return list of (property, value) tuples."""
        pass

    def render(self, entity: T, console_instance: Console | None = None) -> None:
        """Render a single entity with all its details.

        Args:
            entity: Entity to render
            console_instance: Optional Console instance
        """
        table = Table(title=self.get_title(entity), show_header=False, box=None)

        table.add_column("Property", style="bold cyan", width=25)
        table.add_column("Value")

        for property_name, value in self.get_fields(entity):
            table.add_row(property_name, value)

        out_console = console_instance or console
        out_console.print(table)


# Concrete implementations for each entity type


class WorkspaceTableRenderer(TableRenderer["Workspace"]):
    """Render workspace list as a table."""

    def __init__(self, no_truncate: bool = False) -> None:
        self.no_truncate = no_truncate

    def get_title(self, count: int | None = None) -> str:
        return "Workspaces"

    def get_columns(self) -> list[str]:
        return ["Workspace", "Project", "Environment", "TF Version", "VCS Branch", "Locked"]

    def add_columns(self, table: Table) -> None:  # type: ignore[override]
        table.add_column("Workspace", style="cyan", no_wrap=self.no_truncate)
        table.add_column("Project", style="cyan", no_wrap=False)
        table.add_column("Environment", style="cyan", no_wrap=False)
        table.add_column("TF Version", style="cyan", no_wrap=False)
        table.add_column("VCS Branch", style="cyan", no_wrap=False)
        table.add_column("Locked", style="cyan", no_wrap=False)

    def get_row(self, entity: Workspace) -> list[str]:
        from terrapyne.models.workspace import Workspace

        if not isinstance(entity, Workspace):
            return []

        vcs_branch = (entity.vcs_repo.branch or "N/A") if entity.vcs_repo else "N/A"
        project_display = entity.project_name or entity.project_id or "-"
        return [
            entity.name,
            project_display,
            entity.environment or "-",
            entity.terraform_version or "-",
            vcs_branch,
            "🔒" if entity.locked else "",
        ]


class WorkspaceDetailRenderer(DetailRenderer["Workspace"]):
    """Render workspace detail information."""

    def get_title(self, entity: Workspace) -> str:
        from terrapyne.models.workspace import Workspace

        if not isinstance(entity, Workspace):
            return "Workspace"
        return f"Workspace: {entity.name}"

    def get_fields(self, entity: Workspace) -> list[tuple[str, str]]:
        from terrapyne.models.workspace import Workspace

        if not isinstance(entity, Workspace):
            return []

        fields: list[tuple[str, str]] = [
            ("ID", entity.id),
            ("Name", entity.name),
        ]

        project_name = getattr(entity, "project_name", None)
        project_id = getattr(entity, "project_id", None)

        if project_name:
            fields.append(("Project", project_name))
        elif project_id:
            fields.append(("Project ID", project_id))

        if entity.environment:
            fields.append(("Environment", entity.environment))

        fields.extend(
            [
                ("Terraform Version", entity.terraform_version or "N/A"),
                ("Working Directory", entity.working_directory or "/"),
                ("Execution Mode", entity.execution_mode or "remote"),
                (
                    "Auto Apply",
                    "✅ Enabled" if entity.auto_apply else "❌ Disabled",
                ),
                ("Locked", "🔒 Yes" if entity.locked else "No"),
            ]
        )

        if entity.created_at:
            fields.append(("Created", self._format_datetime(entity.created_at)))

        if entity.tag_names:
            fields.append(("", ""))
            fields.append(("Tags", ", ".join(entity.tag_names)))

        return fields

    @staticmethod
    def _format_datetime(dt: datetime) -> str:
        """Format datetime for display."""
        return dt.strftime("%Y-%m-%d %H:%M:%S")


class RunTableRenderer(TableRenderer["Run"]):
    """Render run list as a table."""

    def get_title(self, count: int | None = None) -> str:
        return "Runs"

    def get_columns(self) -> list[str]:
        return ["Run ID", "Status", "Created", "Changes", "Created By"]

    def add_columns(self, table: Table) -> None:  # type: ignore[override]
        """Add columns with Run ID forced to no_wrap so IDs are never truncated."""
        # Run ID: fixed width, no wrapping — must be copy-pasteable
        table.add_column("Run ID", style="cyan", no_wrap=True, min_width=22)
        table.add_column("Status", style="cyan", no_wrap=False)
        table.add_column("Created", style="cyan", no_wrap=False)
        table.add_column("Changes", style="cyan", no_wrap=False)
        table.add_column("Created By", style="cyan", no_wrap=False)

    def get_row(self, entity: Run) -> list[str]:
        from terrapyne.models.run import Run

        if not isinstance(entity, Run):
            return []

        created_str = entity.created_at.strftime("%Y-%m-%d %H:%M:%S") if entity.created_at else "-"

        changes = sum(
            [
                entity.resource_additions or 0,
                entity.resource_changes or 0,
                entity.resource_destructions or 0,
            ]
        )

        return [
            entity.id,
            entity.status,
            created_str,
            str(changes),
            entity.message or "-",
        ]


class RunDetailRenderer(DetailRenderer["Run"]):
    """Render run detail information."""

    def __init__(
        self,
        workspace_name: str | None = None,
        organization: str | None = None,
        plan: Plan | None = None,
        diagnostics: Sequence[Diagnostic] | None = None,
    ) -> None:
        """Initialize renderer with optional workspace name, organization, plan, and diagnostics."""
        self.workspace_name = workspace_name
        self.organization = organization
        self.plan = plan
        self.diagnostics = list(diagnostics or [])

    def get_title(self, entity: Run) -> str:
        from terrapyne.models.run import Run

        if not isinstance(entity, Run):
            return "Run"
        return f"Run: {entity.id}"

    def get_fields(self, entity: Run) -> list[tuple[str, str]]:
        from terrapyne.models.run import Run

        if not isinstance(entity, Run):
            return []

        fields: list[tuple[str, str]] = [
            ("ID", entity.id),
            (
                "Status",
                f"{entity.status.emoji} {entity.status.value}"
                if hasattr(entity.status, "emoji")
                else str(entity.status),
            ),
        ]

        if self.workspace_name:
            fields.append(("Workspace", self.workspace_name))

        if entity.message:
            fields.append(("Message", entity.message))

        if entity.created_at:
            fields.append(
                (
                    "Created",
                    entity.created_at.strftime("%Y-%m-%d %H:%M:%S"),
                )
            )

        # Separator before changes
        fields.append(("", ""))

        # Resource changes (from plan if available, otherwise from run)
        resource_additions = 0
        resource_changes = 0
        resource_destructions = 0

        if self.plan:
            resource_additions = self.plan.resource_additions
            resource_changes = self.plan.resource_changes
            resource_destructions = self.plan.resource_destructions
        else:
            resource_additions = entity.resource_additions or 0
            resource_changes = entity.resource_changes or 0
            resource_destructions = entity.resource_destructions or 0

        fields.extend(
            [
                (
                    "Resource Additions",
                    str(resource_additions),
                ),
                ("Resource Changes", str(resource_changes)),
                (
                    "Resource Destructions",
                    str(resource_destructions),
                ),
            ]
        )

        # Separator before run type
        fields.append(("", ""))

        # Run type
        if entity.is_destroy:
            run_type = "destroy"
        elif entity.auto_apply:
            run_type = "plan-and-apply"
        else:
            run_type = "plan-only"
        fields.append(("Type", run_type))

        if entity.auto_apply is not None:
            auto_apply_display = "✅ Yes" if entity.auto_apply else "❌ No"
            fields.append(("Auto Apply", auto_apply_display))

        # Add URL at the end if we have organization and workspace
        if self.organization and self.workspace_name:
            from terrapyne.core.browser import get_run_url

            url = get_run_url(self.organization, self.workspace_name, entity.id)
            fields.append(("", ""))  # Separator
            fields.append(("URL", url))

        return fields

    def render(self, entity: Run, console_instance: Console | None = None) -> None:  # type: ignore[override]
        super().render(entity, console_instance=console_instance)
        if self.diagnostics:
            render_diagnostics(self.diagnostics, console_instance=console_instance)


def render_diagnostics(
    diagnostics: Sequence[Diagnostic],
    console_instance: Console | None = None,
) -> None:
    """Render structured diagnostics (module health alerts, errors, warnings) as Rich panels.

    Args:
        diagnostics: Sequence of Diagnostic instances to render
        console_instance: Rich Console to output to, defaults to global console
    """
    if not diagnostics:
        return

    out_console = console_instance or console
    from terrapyne.models.diagnostic import DiagnosticSeverity

    module_health = [d for d in diagnostics if d.is_module_deprecation]
    errors = [d for d in diagnostics if d.severity == DiagnosticSeverity.ERROR]
    warnings = [
        d
        for d in diagnostics
        if d.severity == DiagnosticSeverity.WARNING and not d.is_module_deprecation
    ]

    if module_health:
        out_console.print()
        alert_text = Text()
        for i, diag in enumerate(module_health):
            if i > 0:
                alert_text.append("\n\n")
            module_label = diag.module_source or "Module"
            version_label = f" (v{diag.module_version})" if diag.module_version else ""
            alert_text.append(f"⚠️  {module_label}{version_label}\n", style="bold yellow")
            detail_msg = diag.detail or diag.summary
            alert_text.append(f"   {detail_msg}", style="dim")

        panel = Panel(
            alert_text,
            title=f"[bold yellow]⚠️  Module Health Alerts ({len(module_health)})[/bold yellow]",
            border_style="yellow",
            expand=False,
        )
        out_console.print(panel)

    if errors:
        out_console.print()
        err_text = Text()
        for i, diag in enumerate(errors):
            if i > 0:
                err_text.append("\n\n")
            err_text.append(f"❌ {diag.summary}\n", style="bold red")
            if diag.detail:
                err_text.append(f"   {diag.detail}", style="dim")
            if diag.filename:
                loc = f"on {diag.filename}" + (f" line {diag.line}" if diag.line else "")
                err_text.append(f"\n   {loc}", style="dim")

        panel = Panel(
            err_text,
            title=f"[bold red]❌ Error Diagnostic ({len(errors)})[/bold red]",
            border_style="red",
            expand=False,
        )
        out_console.print(panel)

    if warnings:
        out_console.print()
        warn_text = Text()
        for i, diag in enumerate(warnings):
            if i > 0:
                warn_text.append("\n\n")
            warn_text.append(f"⚠️  {diag.summary}\n", style="bold yellow")
            if diag.detail:
                warn_text.append(f"   {diag.detail}", style="dim")

        panel = Panel(
            warn_text,
            title=f"[bold yellow]⚠️  Warnings ({len(warnings)})[/bold yellow]",
            border_style="yellow",
            expand=False,
        )
        out_console.print(panel)


class ProjectTableRenderer(TableRenderer["Project"]):
    """Render project list as a table."""

    def __init__(self, workspace_counts: dict[str, int] | None = None) -> None:
        """Initialize renderer with optional workspace counts."""
        self.workspace_counts = workspace_counts or {}

    def get_title(self, count: int | None = None) -> str:
        return "Projects"

    def get_columns(self) -> list[str]:
        return ["Project", "Description", "Workspaces", "Created"]

    def get_row(self, entity: Project) -> list[str]:
        from terrapyne.models.project import Project

        if not isinstance(entity, Project):
            return []

        created_str = entity.created_at.strftime("%Y-%m-%d") if entity.created_at else "-"

        # Use actual workspace count if provided, otherwise fall back to resource_count
        if entity.id in self.workspace_counts:
            workspace_count = str(self.workspace_counts[entity.id])
        else:
            workspace_count = str(entity.resource_count)

        return [
            entity.name,
            entity.description or "-",
            workspace_count,
            created_str,
        ]


class ProjectDetailRenderer(DetailRenderer["Project"]):
    """Render project detail information."""

    def __init__(self, workspace_count: int | None = None) -> None:
        """Initialize renderer with optional workspace count."""
        self.workspace_count = workspace_count

    def get_title(self, entity: Project) -> str:
        from terrapyne.models.project import Project

        if not isinstance(entity, Project):
            return "Project"
        return f"Project: {entity.name}"

    def get_fields(self, entity: Project) -> list[tuple[str, str]]:
        from terrapyne.models.project import Project

        if not isinstance(entity, Project):
            return []

        fields: list[tuple[str, str]] = [
            ("ID", entity.id),
            ("Name", entity.name),
        ]

        if entity.description:
            fields.append(("Description", entity.description))

        # Use actual workspace count if provided, otherwise fall back to resource_count
        if self.workspace_count is not None:
            fields.append(("Workspaces", str(self.workspace_count)))
        else:
            fields.append(("Workspaces", str(entity.resource_count)))

        if entity.created_at:
            fields.append(
                (
                    "Created",
                    entity.created_at.strftime("%Y-%m-%d %H:%M:%S"),
                )
            )

        return fields


class ExplorerWorkspaceTableRenderer(TableRenderer["ExplorerWorkspaceRow"]):  # type: ignore
    """Table renderer for Explorer workspace inventory."""

    def get_title(self, count: int | None = None) -> str:
        if count is not None:
            return f"Explorer Workspaces ({count})"
        return "Explorer Workspaces"

    def get_columns(self) -> list[str]:
        return [
            "Workspace",
            "Project",
            "Run Status",
            "Drifted",
            "Checks",
            "RUM Count",
            "Terraform Version",
        ]

    def add_columns(self, table: Table) -> None:  # type: ignore[override]
        table.add_column("Workspace", style="bold cyan", no_wrap=True)
        table.add_column("Project", style="blue")
        table.add_column("Run Status")
        table.add_column("Drifted", justify="center")
        table.add_column("Checks", justify="center")
        table.add_column("RUM Count", justify="right")
        table.add_column("Terraform Version", style="green")

    def get_row(self, entity: ExplorerWorkspaceRow) -> list[str]:  # type: ignore
        drift_str = "Yes" if entity.drifted else ("No" if entity.drifted is False else "-")
        checks_str = (
            "Pass"
            if entity.all_checks_succeeded
            else ("Fail" if entity.all_checks_succeeded is False else "-")
        )
        return [
            entity.workspace_name,
            entity.project_name or "-",
            entity.current_run_status or "-",
            drift_str,
            checks_str,
            str(entity.current_rum_count) if entity.current_rum_count is not None else "-",
            entity.workspace_terraform_version or "-",
        ]


class ExplorerProviderTableRenderer(TableRenderer["ExplorerProviderRow"]):  # type: ignore
    """Table renderer for Explorer provider inventory."""

    def get_title(self, count: int | None = None) -> str:
        if count is not None:
            return f"Explorer Providers ({count})"
        return "Explorer Providers"

    def get_columns(self) -> list[str]:
        return ["Provider", "Source", "Version", "Workspaces"]

    def add_columns(self, table: Table) -> None:  # type: ignore[override]
        table.add_column("Provider", style="bold cyan")
        table.add_column("Source", style="dim")
        table.add_column("Version", style="green")
        table.add_column("Workspaces", justify="right")

    def get_row(self, entity: ExplorerProviderRow) -> list[str]:  # type: ignore
        return [
            entity.name,
            entity.source or "-",
            entity.version or "-",
            str(entity.workspace_count),
        ]


class ExplorerModuleTableRenderer(TableRenderer["ExplorerModuleRow"]):  # type: ignore
    """Table renderer for Explorer module inventory."""

    def get_title(self, count: int | None = None) -> str:
        if count is not None:
            return f"Explorer Modules ({count})"
        return "Explorer Modules"

    def get_columns(self) -> list[str]:
        return ["Module", "Source", "Version", "Workspaces"]

    def add_columns(self, table: Table) -> None:  # type: ignore[override]
        table.add_column("Module", style="bold cyan")
        table.add_column("Source", style="dim")
        table.add_column("Version", style="green")
        table.add_column("Workspaces", justify="right")

    def get_row(self, entity: ExplorerModuleRow) -> list[str]:  # type: ignore
        return [
            entity.name,
            entity.source or "-",
            entity.version or "-",
            str(entity.workspace_count),
        ]


class ExplorerTFVersionTableRenderer(TableRenderer["ExplorerTFVersionRow"]):  # type: ignore
    """Table renderer for Explorer Terraform version inventory."""

    def get_title(self, count: int | None = None) -> str:
        if count is not None:
            return f"Explorer Terraform Versions ({count})"
        return "Explorer Terraform Versions"

    def get_columns(self) -> list[str]:
        return ["Terraform Version", "Workspaces"]

    def add_columns(self, table: Table) -> None:  # type: ignore[override]
        table.add_column("Terraform Version", style="bold green")
        table.add_column("Workspaces", justify="right")

    def get_row(self, entity: ExplorerTFVersionRow) -> list[str]:  # type: ignore
        return [
            entity.version,
            str(entity.workspace_count),
        ]
