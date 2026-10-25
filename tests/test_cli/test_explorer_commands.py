"""BDD tests for tfc explore / tfc explorer CLI commands."""

from __future__ import annotations

import re
from unittest.mock import MagicMock, patch

import pytest
from pytest_bdd import given, parsers, scenario, then, when
from typer.testing import CliRunner

from terrapyne.cli.main import app
from terrapyne.core.exceptions import TFCAuthenticationError
from terrapyne.models import (
    ExplorerModuleRow,
    ExplorerProviderRow,
    ExplorerTFVersionRow,
    ExplorerWorkspaceRow,
)

runner = CliRunner()


@pytest.fixture
def explorer_ctx():
    return {
        "captured_query_params": None,
        "result": None,
    }


# ============================================================================
# Scenarios
# ============================================================================


@scenario("../features/explorer.feature", "Query providers across an organization")
def test_query_providers():
    pass


@scenario("../features/explorer.feature", "Query modules across an organization")
def test_query_modules():
    pass


@scenario("../features/explorer.feature", "Query Terraform versions across an organization")
def test_query_versions():
    pass


@scenario(
    "../features/explorer.feature",
    "Query workspaces view with convenience flags and where expressions",
)
def test_query_workspaces():
    pass


@scenario(
    "../features/explorer.feature",
    "Query workspaces with project flag as external ID",
)
def test_query_workspaces_project_id():
    pass


@scenario("../features/explorer.feature", "Export Explorer query results as CSV")
def test_export_csv():
    pass


@scenario("../features/explorer.feature", "Actionable error on 403 Forbidden")
def test_explorer_403_forbidden():
    pass


@scenario("../features/explorer.feature", "Explorer alias works identically")
def test_explorer_alias():
    pass


# ============================================================================
# Given Steps
# ============================================================================


@given(parsers.parse('the TFC Explorer API returns providers for organization "{org}"'))
def mock_providers_api(explorer_ctx, org):
    explorer_ctx["org"] = org
    explorer_ctx["view_type"] = "providers"
    explorer_ctx["mock_rows"] = [
        ExplorerProviderRow(
            id="prov-aws",
            name="TakedaSharedTags",
            source="registry.terraform.io/takeda/shared-tags",
            version="1.2.0",
            workspace_count=15,
        )
    ]


@given(parsers.parse('the TFC Explorer API returns modules for organization "{org}"'))
def mock_modules_api(explorer_ctx, org):
    explorer_ctx["org"] = org
    explorer_ctx["view_type"] = "modules"
    explorer_ctx["mock_rows"] = [
        ExplorerModuleRow(
            id="mod-vpc",
            name="terraform-aws-vpc",
            source="registry.terraform.io/terraform-aws-modules/vpc/aws",
            version="5.0.0",
            workspace_count=8,
        )
    ]


@given(parsers.parse('the TFC Explorer API returns versions for organization "{org}"'))
def mock_versions_api(explorer_ctx, org):
    explorer_ctx["org"] = org
    explorer_ctx["view_type"] = "versions"
    explorer_ctx["mock_rows"] = [
        ExplorerTFVersionRow(
            id="1.5.7",
            version="1.5.7",
            workspace_count=42,
        )
    ]


@given(parsers.parse('the TFC Explorer API returns workspaces for organization "{org}"'))
def mock_workspaces_api(explorer_ctx, org):
    explorer_ctx["org"] = org
    explorer_ctx["view_type"] = "workspaces"
    explorer_ctx["mock_rows"] = [
        ExplorerWorkspaceRow(
            id="ws-abc",
            workspace_name="prod-payment-service",
            project_name="10345-MAN",
            project_external_id="prj-xyz123",
            current_run_status="applied",
            drifted=True,
            all_checks_succeeded=True,
            current_rum_count=120,
            vcs_repo_identifier="takeda/payment-service",
            workspace_terraform_version="1.6.2",
        )
    ]


@given(parsers.parse('the TFC Explorer API returns CSV export for organization "{org}"'))
def mock_csv_export(explorer_ctx, org):
    explorer_ctx["org"] = org
    explorer_ctx["csv_text"] = (
        "workspace_name,project_name,drifted\nprod-payment-service,10345-MAN,true\n"
    )


@given(parsers.parse('the TFC Explorer API returns a 403 Forbidden error for organization "{org}"'))
def mock_forbidden(explorer_ctx, org):
    explorer_ctx["org"] = org
    explorer_ctx["error"] = TFCAuthenticationError(
        "TFC Explorer requires Owners, 'Read all workspaces', or 'Read all projects' organization permissions.",
        status_code=403,
    )


# ============================================================================
# When Steps
# ============================================================================


@when(parsers.parse('I run "{command}"'))
def run_command(explorer_ctx, command):
    argv = command.split()[1:]  # strip 'tfc'
    org = explorer_ctx.get("org", "takeda")

    def mock_query(view_type, organization=None, filters=None, sort=None, fields=None, limit=None):
        explorer_ctx["captured_query_params"] = {
            "view_type": view_type,
            "organization": organization,
            "filters": filters,
            "sort": sort,
            "fields": fields,
            "limit": limit,
        }
        if "error" in explorer_ctx:
            raise explorer_ctx["error"]
        return explorer_ctx.get("mock_rows", [])

    def mock_export_csv(view_type, organization=None, filters=None, sort=None, fields=None):
        explorer_ctx["captured_query_params"] = {
            "view_type": view_type,
            "organization": organization,
            "filters": filters,
            "sort": sort,
            "fields": fields,
        }
        if "error" in explorer_ctx:
            raise explorer_ctx["error"]
        return explorer_ctx.get("csv_text", "")

    mock_client = MagicMock()
    mock_client.explorer.query.side_effect = mock_query
    mock_client.explorer.export_csv.side_effect = mock_export_csv

    mock_enter = MagicMock()
    mock_enter.__enter__.return_value = mock_client
    mock_enter.__exit__.return_value = False

    with (
        patch("terrapyne.cli.explore_cmd.get_client", return_value=mock_enter),
        patch("terrapyne.cli.explore_cmd.validate_context", return_value=(org, None)),
    ):
        result = runner.invoke(app, argv)
        explorer_ctx["result"] = result


# ============================================================================
# Then Steps
# ============================================================================


@then("the command succeeds")
def command_succeeds(explorer_ctx):
    res = explorer_ctx["result"]
    assert res.exit_code == 0, f"Command failed: {res.output}\nStderr: {getattr(res, 'stderr', '')}"


@then("the command exits with code 1")
def command_fails(explorer_ctx):
    res = explorer_ctx["result"]
    assert res.exit_code != 0


@then(parsers.parse('the output contains "{expected}"'))
def output_contains(explorer_ctx, expected):
    res = explorer_ctx["result"]
    assert expected in res.output


@then(
    parsers.parse(
        'the Explorer API received filter for "{field}" with operator "{operator}" and value "{value}"'
    )
)
def api_received_filter(explorer_ctx, field, operator, value):
    filters = explorer_ctx["captured_query_params"].get("filters") or {}
    pattern = re.compile(rf"^filter\[\d+\]\[{re.escape(field)}\]\[{re.escape(operator)}\]\[0\]$")
    matched = False
    for k, v in filters.items():
        if pattern.match(k) and v == value:
            matched = True
            break
    assert matched, (
        f"Expected filter for {field} [{operator}] = {value}, but got filters: {filters}"
    )


@then("stderr indicates insufficient Explorer permissions")
def stderr_indicates_permissions(explorer_ctx):
    res = explorer_ctx["result"]
    output = res.output + (res.stderr if hasattr(res, "stderr") and res.stderr else "")
    assert "Read all workspaces" in output or "Owners" in output or "permissions" in output
