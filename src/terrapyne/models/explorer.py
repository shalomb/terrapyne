"""Explorer models for HCP Terraform."""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel, ConfigDict


def _get_attr(attrs: dict[str, Any], key: str, default: Any = None) -> Any:
    """Lookup attribute supporting both kebab-case and snake_case keys."""
    kebab = key.replace("_", "-")
    snake = key.replace("-", "_")
    if kebab in attrs:
        return attrs[kebab]
    if snake in attrs:
        return attrs[snake]
    return default


def _parse_workspaces_field(val: Any) -> list[str] | list[dict[str, Any]] | None:
    """Normalize Explorer 'workspaces' attribute (comma-separated string or list)."""
    if val is None:
        return None
    if isinstance(val, str):
        items = [w.strip() for w in val.split(",") if w.strip()]
        return items
    if isinstance(val, list):
        return val
    return [str(val)]


class ExplorerWorkspaceRow(BaseModel):
    """Row returned by Explorer workspaces view."""

    id: str
    workspace_name: str
    workspace_id: str | None = None
    project_name: str | None = None
    project_external_id: str | None = None
    current_run_status: str | None = None
    resources_drifted: int | None = None
    drifted: bool | None = None
    all_checks_succeeded: bool | None = None
    current_rum_count: int | None = None
    vcs_repo_identifier: str | None = None
    workspace_terraform_version: str | None = None
    workspace_count: int | None = None

    model_config = ConfigDict(populate_by_name=True)

    @classmethod
    def from_api_response(cls, data: dict[str, Any]) -> ExplorerWorkspaceRow:
        """Construct ExplorerWorkspaceRow from API response dictionary."""
        row_id = str(data.get("id", ""))
        attrs = data.get("attributes", data)

        drifted = _get_attr(attrs, "drifted")
        resources_drifted = _get_attr(attrs, "resources-drifted")
        if drifted is None and resources_drifted is not None:
            drifted = bool(resources_drifted)

        return cls(
            id=row_id,
            workspace_name=str(
                _get_attr(attrs, "workspace-name", _get_attr(attrs, "name", row_id))
            ),
            workspace_id=_get_attr(attrs, "workspace-id"),
            project_name=_get_attr(attrs, "project-name"),
            project_external_id=_get_attr(attrs, "project-external-id"),
            current_run_status=_get_attr(attrs, "current-run-status"),
            resources_drifted=int(resources_drifted) if resources_drifted is not None else None,
            drifted=bool(drifted) if drifted is not None else None,
            all_checks_succeeded=(
                bool(_get_attr(attrs, "all-checks-succeeded"))
                if _get_attr(attrs, "all-checks-succeeded") is not None
                else None
            ),
            current_rum_count=(
                int(_get_attr(attrs, "current-rum-count"))
                if _get_attr(attrs, "current-rum-count") is not None
                else None
            ),
            vcs_repo_identifier=_get_attr(attrs, "vcs-repo-identifier"),
            workspace_terraform_version=_get_attr(attrs, "workspace-terraform-version"),
            workspace_count=(
                int(_get_attr(attrs, "workspace-count"))
                if _get_attr(attrs, "workspace-count") is not None
                else None
            ),
        )


class ExplorerProviderRow(BaseModel):
    """Row returned by Explorer providers view."""

    id: str
    name: str
    source: str | None = None
    version: str | None = None
    workspace_count: int = 0
    workspaces: list[str] | list[dict[str, Any]] | None = None

    model_config = ConfigDict(populate_by_name=True)

    @classmethod
    def from_api_response(cls, data: dict[str, Any]) -> ExplorerProviderRow:
        """Construct ExplorerProviderRow from API response dictionary."""
        row_id = str(data.get("id", ""))
        attrs = data.get("attributes", data)
        ws_count = _get_attr(attrs, "workspace-count", 0)
        return cls(
            id=row_id,
            name=str(_get_attr(attrs, "name", row_id)),
            source=_get_attr(attrs, "source"),
            version=_get_attr(attrs, "version"),
            workspace_count=int(ws_count) if ws_count is not None else 0,
            workspaces=_parse_workspaces_field(_get_attr(attrs, "workspaces")),
        )


class ExplorerModuleRow(BaseModel):
    """Row returned by Explorer modules view."""

    id: str
    name: str
    source: str | None = None
    version: str | None = None
    workspace_count: int = 0
    workspaces: list[str] | list[dict[str, Any]] | None = None

    model_config = ConfigDict(populate_by_name=True)

    @classmethod
    def from_api_response(cls, data: dict[str, Any]) -> ExplorerModuleRow:
        """Construct ExplorerModuleRow from API response dictionary."""
        row_id = str(data.get("id", ""))
        attrs = data.get("attributes", data)
        ws_count = _get_attr(attrs, "workspace-count", 0)
        return cls(
            id=row_id,
            name=str(_get_attr(attrs, "name", row_id)),
            source=_get_attr(attrs, "source"),
            version=_get_attr(attrs, "version"),
            workspace_count=int(ws_count) if ws_count is not None else 0,
            workspaces=_parse_workspaces_field(_get_attr(attrs, "workspaces")),
        )


class ExplorerTFVersionRow(BaseModel):
    """Row returned by Explorer tf_versions view."""

    id: str
    version: str
    workspace_count: int = 0
    workspaces: list[str] | list[dict[str, Any]] | None = None

    model_config = ConfigDict(populate_by_name=True)

    @classmethod
    def from_api_response(cls, data: dict[str, Any]) -> ExplorerTFVersionRow:
        """Construct ExplorerTFVersionRow from API response dictionary."""
        row_id = str(data.get("id", ""))
        attrs = data.get("attributes", data)
        ws_count = _get_attr(attrs, "workspace-count", 0)
        return cls(
            id=row_id,
            version=str(_get_attr(attrs, "version", row_id)),
            workspace_count=int(ws_count) if ws_count is not None else 0,
            workspaces=_parse_workspaces_field(_get_attr(attrs, "workspaces")),
        )


class ExplorerSavedView(BaseModel):
    """Saved query view in Explorer."""

    id: str
    name: str
    view_type: str | None = None
    created_at: str | None = None
    updated_at: str | None = None
    filters: list[Any] | dict[str, Any] | None = None
    columns: list[str] | None = None

    model_config = ConfigDict(populate_by_name=True)

    @classmethod
    def from_api_response(cls, data: dict[str, Any]) -> ExplorerSavedView:
        """Construct ExplorerSavedView from API response dictionary."""
        row_id = str(data.get("id", ""))
        attrs = data.get("attributes", data)
        return cls(
            id=row_id,
            name=str(_get_attr(attrs, "name", "")),
            view_type=_get_attr(attrs, "view-type"),
            created_at=_get_attr(attrs, "created-at"),
            updated_at=_get_attr(attrs, "updated-at"),
            filters=_get_attr(attrs, "filters"),
            columns=_get_attr(attrs, "columns"),
        )
