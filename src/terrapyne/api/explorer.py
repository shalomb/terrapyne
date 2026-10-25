"""HCP Terraform Explorer API client module."""

from __future__ import annotations

import re
from typing import TYPE_CHECKING, Any, Literal, overload

from terrapyne.core.exceptions import TFCAPIError, TFCAuthenticationError
from terrapyne.models.explorer import (
    ExplorerModuleRow,
    ExplorerProviderRow,
    ExplorerTFVersionRow,
    ExplorerWorkspaceRow,
)

if TYPE_CHECKING:
    from terrapyne.api.client import TFCClient

OPERATOR_MAP: dict[str, str] = {
    "!=": "is_not",
    ">=": "gteq",
    "<=": "lteq",
    "!~": "does not contain",
    "==": "is",
    "=": "is",
    "~": "contains",
    ">": "gt",
    "<": "lt",
}

FILTER_OP_REGEX = re.compile(r"^([^!=~><]+?)\s*(!=|>=|<=|!~|==|=|=|~|>|<)\s*(.+)$")


def compile_explorer_filters(
    expressions: list[str] | None = None,
    extra_filters: list[tuple[str, str, str]] | None = None,
) -> dict[str, str]:
    """Compile filter expressions and explicit filter tuples into TFC indexed query params.

    Args:
        expressions: List of filter expression strings (e.g. 'project_name=Core', 'count>=5')
        extra_filters: Explicit (field, operator, value) tuples

    Returns:
        Dictionary mapping 'filter[i][field][op][0]' to value strings.

    Raises:
        ValueError: If an expression cannot be parsed into field, operator, and value.
    """
    filters: list[tuple[str, str, str]] = []

    if extra_filters:
        for f, op, val in extra_filters:
            normalized_op = OPERATOR_MAP.get(op, op)
            filters.append((f.strip(), normalized_op.strip(), str(val).strip()))

    if expressions:
        for expr in expressions:
            match = FILTER_OP_REGEX.match(expr.strip())
            if not match:
                raise ValueError(
                    f"Invalid filter expression: '{expr}'. Expected format: field<op>value (e.g. status=applied, count>5)"
                )
            field, op_symbol, val = match.groups()
            operator = OPERATOR_MAP.get(op_symbol, op_symbol)
            clean_val = val.strip().strip("'\"")
            filters.append((field.strip(), operator, clean_val))

    result: dict[str, str] = {}
    for i, (field, op, val) in enumerate(filters):
        result[f"filter[{i}][{field}][{op}][0]"] = str(val)

    return result


class ExplorerFilterBuilder:
    """Builder for constructing indexed Explorer filters."""

    def __init__(self) -> None:
        self.expressions: list[str] = []
        self.extra_filters: list[tuple[str, str, str]] = []

    def add(self, field: str, operator: str, value: Any) -> ExplorerFilterBuilder:
        self.extra_filters.append((field, operator, str(value)))
        return self

    def add_expr(self, expr: str) -> ExplorerFilterBuilder:
        self.expressions.append(expr)
        return self

    def build(self) -> dict[str, str]:
        return compile_explorer_filters(
            expressions=self.expressions,
            extra_filters=self.extra_filters,
        )


class ExplorerAPI:
    """API manager for HCP Terraform Explorer."""

    def __init__(self, client: TFCClient) -> None:
        self.client = client

    def _normalize_view_type(self, view_type: str) -> str:
        vt = view_type.lower().strip()
        if vt in ("versions", "tf_versions", "tf-versions", "version"):
            return "tf_versions"
        if vt in ("workspaces", "workspace"):
            return "workspaces"
        if vt in ("providers", "provider"):
            return "providers"
        if vt in ("modules", "module"):
            return "modules"
        return vt

    def _parse_row(
        self, normalized_view_type: str, item: dict[str, Any]
    ) -> ExplorerWorkspaceRow | ExplorerProviderRow | ExplorerModuleRow | ExplorerTFVersionRow:
        if normalized_view_type == "workspaces":
            return ExplorerWorkspaceRow.from_api_response(item)
        if normalized_view_type == "providers":
            return ExplorerProviderRow.from_api_response(item)
        if normalized_view_type == "modules":
            return ExplorerModuleRow.from_api_response(item)
        if normalized_view_type == "tf_versions":
            return ExplorerTFVersionRow.from_api_response(item)
        return ExplorerWorkspaceRow.from_api_response(item)

    @overload
    def query(
        self,
        view_type: Literal["workspaces", "workspace"],
        organization: str | None = ...,
        filters: dict[str, str] | None = ...,
        sort: str | None = ...,
        fields: str | None = ...,
        limit: int | None = ...,
    ) -> list[ExplorerWorkspaceRow]: ...

    @overload
    def query(
        self,
        view_type: Literal["providers", "provider"],
        organization: str | None = ...,
        filters: dict[str, str] | None = ...,
        sort: str | None = ...,
        fields: str | None = ...,
        limit: int | None = ...,
    ) -> list[ExplorerProviderRow]: ...

    @overload
    def query(
        self,
        view_type: Literal["modules", "module"],
        organization: str | None = ...,
        filters: dict[str, str] | None = ...,
        sort: str | None = ...,
        fields: str | None = ...,
        limit: int | None = ...,
    ) -> list[ExplorerModuleRow]: ...

    @overload
    def query(
        self,
        view_type: Literal["versions", "tf_versions", "tf-versions", "version"],
        organization: str | None = ...,
        filters: dict[str, str] | None = ...,
        sort: str | None = ...,
        fields: str | None = ...,
        limit: int | None = ...,
    ) -> list[ExplorerTFVersionRow]: ...

    @overload
    def query(
        self,
        view_type: str,
        organization: str | None = ...,
        filters: dict[str, str] | None = ...,
        sort: str | None = ...,
        fields: str | None = ...,
        limit: int | None = ...,
    ) -> list[Any]: ...

    def query(
        self,
        view_type: str,
        organization: str | None = None,
        filters: dict[str, str] | None = None,
        sort: str | None = None,
        fields: str | None = None,
        limit: int | None = None,
    ) -> list[Any]:
        """Query organization-wide Explorer view inventory.

        Args:
            view_type: One of 'workspaces', 'providers', 'modules', 'versions'
            organization: Organization name
            filters: Compiled filter query parameters (from compile_explorer_filters)
            sort: Sort field (e.g. '-workspace_count', 'workspace_name')
            fields: Comma-separated fields to return
            limit: Maximum items to return

        Returns:
            List of typed Explorer row models
        """
        org = self.client.get_organization(organization)
        api_view_type = self._normalize_view_type(view_type)
        params: dict[str, Any] = {"type": api_view_type}
        if filters:
            params.update(filters)
        if sort:
            params["sort"] = sort
        if fields:
            params["fields"] = fields

        try:
            if limit is not None and 0 < limit <= 100:
                single_params = params.copy()
                single_params["page[size]"] = limit
                single_params["page[number]"] = 1
                response = self.client.get(
                    f"/organizations/{org}/explorer",
                    params=single_params,
                )
                items = response.get("data", [])
            else:
                paginated_result, _ = self.client.paginate(
                    f"/organizations/{org}/explorer",
                    params=params,
                )
                items = paginated_result.items
        except (TFCAuthenticationError, TFCAPIError) as e:
            if getattr(e, "status_code", None) == 403:
                raise TFCAuthenticationError(
                    "TFC Explorer requires Owners, 'Read all workspaces', or 'Read all projects' organization permissions.",
                    status_code=403,
                    response=getattr(e, "response", None),
                ) from e
            raise

        if limit is not None:
            items = items[:limit]

        return [self._parse_row(api_view_type, item) for item in items]

    def export_csv(
        self,
        view_type: str,
        organization: str | None = None,
        filters: dict[str, str] | None = None,
        sort: str | None = None,
        fields: str | None = None,
    ) -> str:
        """Export Explorer query results as raw CSV.

        Args:
            view_type: One of 'workspaces', 'providers', 'modules', 'versions'
            organization: Organization name
            filters: Compiled filter query parameters
            sort: Sort field
            fields: Comma-separated fields to return

        Returns:
            Raw CSV string
        """
        org = self.client.get_organization(organization)
        api_view_type = self._normalize_view_type(view_type)
        params: dict[str, Any] = {"type": api_view_type}
        if filters:
            params.update(filters)
        if sort:
            params["sort"] = sort
        if fields:
            params["fields"] = fields

        try:
            return self.client.get_text(
                f"/organizations/{org}/explorer/export/csv",
                params=params,
            )
        except (TFCAuthenticationError, TFCAPIError) as e:
            if getattr(e, "status_code", None) == 403:
                raise TFCAuthenticationError(
                    "TFC Explorer requires Owners, 'Read all workspaces', or 'Read all projects' organization permissions.",
                    status_code=403,
                    response=getattr(e, "response", None),
                ) from e
            raise
