"""Unit and API tests for TFC Explorer support."""

from __future__ import annotations

from unittest.mock import MagicMock, patch

import pytest

from terrapyne.api.client import TFCClient
from terrapyne.api.explorer import ExplorerAPI, ExplorerFilterBuilder, compile_explorer_filters
from terrapyne.core.exceptions import TFCAuthenticationError, TFCNotFoundError
from terrapyne.models.explorer import (
    ExplorerModuleRow,
    ExplorerProviderRow,
    ExplorerSavedView,
    ExplorerTFVersionRow,
    ExplorerWorkspaceRow,
)


class TestExplorerModels:
    """Test Pydantic models for Explorer view types."""

    def test_explorer_workspace_row_kebab_case(self):
        data = {
            "id": "ws-100",
            "type": "explorer-workspaces",
            "attributes": {
                "workspace-name": "prod-app",
                "workspace-count": 1,
                "project-name": "Production",
                "project-external-id": "prj-123",
                "current-run-status": "applied",
                "resources-drifted": 2,
                "drifted": True,
                "all-checks-succeeded": True,
                "current-rum-count": 50,
                "vcs-repo-identifier": "org/prod-app",
                "workspace-terraform-version": "1.7.0",
            },
        }
        row = ExplorerWorkspaceRow.from_api_response(data)
        assert row.id == "ws-100"
        assert row.workspace_name == "prod-app"
        assert row.project_name == "Production"
        assert row.project_external_id == "prj-123"
        assert row.current_run_status == "applied"
        assert row.resources_drifted == 2
        assert row.drifted is True
        assert row.all_checks_succeeded is True
        assert row.current_rum_count == 50
        assert row.vcs_repo_identifier == "org/prod-app"
        assert row.workspace_terraform_version == "1.7.0"

    def test_explorer_workspace_row_snake_case(self):
        data = {
            "id": "ws-200",
            "attributes": {
                "workspace_name": "stage-app",
                "project_name": "Staging",
                "project_external_id": "prj-456",
                "current_run_status": "planned",
                "drifted": False,
                "all_checks_succeeded": False,
                "current_rum_count": 10,
                "vcs_repo_identifier": "org/stage-app",
                "workspace_terraform_version": "1.8.0",
            },
        }
        row = ExplorerWorkspaceRow.from_api_response(data)
        assert row.id == "ws-200"
        assert row.workspace_name == "stage-app"
        assert row.project_name == "Staging"
        assert row.drifted is False
        assert row.all_checks_succeeded is False

    def test_explorer_provider_row(self):
        data = {
            "id": "prov-1",
            "attributes": {
                "name": "hashicorp/aws",
                "source": "registry.terraform.io/hashicorp/aws",
                "version": "5.30.0",
                "workspace-count": 12,
                "workspaces": ["ws-1", "ws-2"],
            },
        }
        row = ExplorerProviderRow.from_api_response(data)
        assert row.id == "prov-1"
        assert row.name == "hashicorp/aws"
        assert row.source == "registry.terraform.io/hashicorp/aws"
        assert row.version == "5.30.0"
        assert row.workspace_count == 12
        assert row.workspaces == ["ws-1", "ws-2"]

    def test_explorer_module_row(self):
        data = {
            "id": "mod-1",
            "attributes": {
                "name": "terraform-aws-modules/vpc/aws",
                "source": "terraform-aws-modules/vpc/aws",
                "version": "5.1.0",
                "workspace_count": 8,
            },
        }
        row = ExplorerModuleRow.from_api_response(data)
        assert row.id == "mod-1"
        assert row.name == "terraform-aws-modules/vpc/aws"
        assert row.version == "5.1.0"
        assert row.workspace_count == 8

    def test_explorer_tf_version_row(self):
        data = {
            "id": "tf-1.6.0",
            "attributes": {
                "version": "1.6.0",
                "workspace-count": 25,
            },
        }
        row = ExplorerTFVersionRow.from_api_response(data)
        assert row.id == "tf-1.6.0"
        assert row.version == "1.6.0"
        assert row.workspace_count == 25

    def test_explorer_provider_row_comma_separated_workspaces(self):
        data = {
            "id": "prov-live",
            "attributes": {
                "name": "TakedaSharedTags",
                "source": "app.terraform.io/takeda/TakedaSharedTags",
                "version": "1.0.0",
                "workspace-count": 2,
                "workspaces": "ws-1, ws-2",
            },
        }
        row = ExplorerProviderRow.from_api_response(data)
        assert row.workspaces == ["ws-1", "ws-2"]

    def test_explorer_tf_version_row_comma_separated_workspaces(self):
        data = {
            "id": "tf-1.15.1",
            "attributes": {
                "version": "1.15.1",
                "workspace-count": 1,
                "workspaces": "tec-man-dad-dev-10345-tag-automation",
            },
        }
        row = ExplorerTFVersionRow.from_api_response(data)
        assert row.workspaces == ["tec-man-dad-dev-10345-tag-automation"]

    def test_explorer_saved_view(self):
        data = {
            "id": "sq-123",
            "attributes": {
                "name": "Drifted Workspaces",
                "view-type": "workspaces",
                "created-at": "2024-01-01T00:00:00Z",
            },
        }
        view = ExplorerSavedView.from_api_response(data)
        assert view.id == "sq-123"
        assert view.name == "Drifted Workspaces"
        assert view.view_type == "workspaces"


class TestCompileExplorerFilters:
    """Test Explorer filter compiler and DSL."""

    def test_compile_equality(self):
        res = compile_explorer_filters(expressions=["project_name=10345-MAN"])
        assert res == {"filter[0][project_name][is][0]": "10345-MAN"}

    def test_compile_inequality(self):
        res = compile_explorer_filters(expressions=["status!=applied"])
        assert res == {"filter[0][status][is_not][0]": "applied"}

    def test_compile_contains(self):
        res = compile_explorer_filters(expressions=["name~prod"])
        assert res == {"filter[0][name][contains][0]": "prod"}

    def test_compile_does_not_contain(self):
        res = compile_explorer_filters(expressions=["name!~test"])
        assert res == {"filter[0][name][does not contain][0]": "test"}

    def test_compile_comparisons(self):
        res = compile_explorer_filters(expressions=["count>=10", "count<=50", "rum>100", "rum<500"])
        assert res["filter[0][count][gteq][0]"] == "10"
        assert res["filter[1][count][lteq][0]"] == "50"
        assert res["filter[2][rum][gt][0]"] == "100"
        assert res["filter[3][rum][lt][0]"] == "500"

    def test_compile_with_extra_filters(self):
        res = compile_explorer_filters(
            expressions=["project_name=Core"],
            extra_filters=[("drifted", "is", "true")],
        )
        assert res["filter[0][drifted][is][0]"] == "true"
        assert res["filter[1][project_name][is][0]"] == "Core"

    def test_compile_strips_quotes(self):
        res = compile_explorer_filters(expressions=['name="my-app"'])
        assert res == {"filter[0][name][is][0]": "my-app"}

    def test_compile_invalid_expression_raises(self):
        with pytest.raises(ValueError, match="Invalid filter expression"):
            compile_explorer_filters(expressions=["invalid_no_operator"])

    def test_explorer_filter_builder_class(self):
        builder = ExplorerFilterBuilder()
        builder.add("name", "contains", "aws")
        builder.add_expr("version=1.0.0")
        res = builder.build()
        assert res["filter[0][name][contains][0]"] == "aws"
        assert res["filter[1][version][is][0]"] == "1.0.0"


class TestTFCClientGetText:
    """Test get_text method on TFCClient."""

    def test_get_text_success(self):
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.text = "col1,col2\nval1,val2\n"

        with patch("httpx.Client.request", return_value=mock_response):
            client = TFCClient(credentials=MagicMock(get_headers=lambda: {}))
            text = client.get_text("/organizations/test-org/explorer/export/csv")
            assert text == "col1,col2\nval1,val2\n"

    def test_get_text_error_handling(self):
        mock_response = MagicMock()
        mock_response.status_code = 404
        mock_response.text = "Not Found"
        import httpx

        mock_response.raise_for_status.side_effect = httpx.HTTPStatusError(
            "Not Found", request=MagicMock(), response=mock_response
        )

        with patch("httpx.Client.request", return_value=mock_response):
            client = TFCClient(credentials=MagicMock(get_headers=lambda: {}))
            with pytest.raises(TFCNotFoundError):
                client.get_text("/nonexistent")


class TestExplorerAPI:
    """Test ExplorerAPI query and export_csv methods."""

    def test_query_workspaces(self):
        mock_client = MagicMock()
        from terrapyne.api.client import _PaginatedResult

        items = [
            {
                "id": "ws-1",
                "type": "explorer-workspaces",
                "attributes": {
                    "workspace-name": "app-prod",
                    "project-name": "Core",
                    "drifted": True,
                },
            }
        ]
        mock_client.paginate.return_value = (_PaginatedResult(items, []), 1)
        mock_client.get_organization.return_value = "my-org"

        api = ExplorerAPI(mock_client)
        rows = api.query("workspaces", organization="my-org")

        assert len(rows) == 1
        assert isinstance(rows[0], ExplorerWorkspaceRow)
        assert rows[0].workspace_name == "app-prod"
        assert rows[0].drifted is True

        mock_client.paginate.assert_called_once_with(
            "/organizations/my-org/explorer",
            params={"type": "workspaces"},
        )

    def test_query_versions_maps_to_tf_versions(self):
        mock_client = MagicMock()
        from terrapyne.api.client import _PaginatedResult

        items = [
            {
                "id": "1.7.5",
                "attributes": {"version": "1.7.5", "workspace-count": 10},
            }
        ]
        mock_client.paginate.return_value = (_PaginatedResult(items, []), 1)
        mock_client.get_organization.return_value = "my-org"

        api = ExplorerAPI(mock_client)
        rows = api.query("versions", organization="my-org", sort="-workspace_count")

        assert len(rows) == 1
        assert isinstance(rows[0], ExplorerTFVersionRow)
        assert rows[0].version == "1.7.5"
        assert rows[0].workspace_count == 10

        mock_client.paginate.assert_called_once_with(
            "/organizations/my-org/explorer",
            params={"type": "tf_versions", "sort": "-workspace_count"},
        )

    def test_query_with_small_limit_uses_single_page_get(self):
        mock_client = MagicMock()
        mock_client.get_organization.return_value = "my-org"
        mock_client.get.return_value = {
            "data": [
                {
                    "id": "prov-1",
                    "attributes": {"name": "aws", "workspace-count": 5},
                },
                {
                    "id": "prov-2",
                    "attributes": {"name": "null", "workspace-count": 2},
                },
            ]
        }

        api = ExplorerAPI(mock_client)
        rows = api.query("providers", organization="my-org", limit=1)

        assert len(rows) == 1
        assert rows[0].name == "aws"
        mock_client.get.assert_called_once_with(
            "/organizations/my-org/explorer",
            params={"type": "providers", "page[size]": 1, "page[number]": 1},
        )
        mock_client.paginate.assert_not_called()

    def test_query_forbidden_raises_actionable_error(self):
        mock_client = MagicMock()
        mock_client.get_organization.return_value = "my-org"
        mock_client.paginate.side_effect = TFCAuthenticationError("403 Forbidden", status_code=403)

        api = ExplorerAPI(mock_client)
        with pytest.raises(TFCAuthenticationError) as exc_info:
            api.query("workspaces", organization="my-org")

        assert "Read all workspaces" in str(exc_info.value)
        assert "Owners" in str(exc_info.value)

    def test_export_csv_calls_get_text(self):
        mock_client = MagicMock()
        mock_client.get_organization.return_value = "my-org"
        mock_client.get_text.return_value = "workspace_name,drifted\napp-prod,true\n"

        api = ExplorerAPI(mock_client)
        csv_out = api.export_csv("workspaces", organization="my-org")

        assert "app-prod,true" in csv_out
        mock_client.get_text.assert_called_once_with(
            "/organizations/my-org/explorer/export/csv",
            params={"type": "workspaces"},
        )

    def test_export_csv_forbidden_raises_actionable_error(self):
        mock_client = MagicMock()
        mock_client.get_organization.return_value = "my-org"
        mock_client.get_text.side_effect = TFCAuthenticationError("403 Forbidden", status_code=403)

        api = ExplorerAPI(mock_client)
        with pytest.raises(TFCAuthenticationError) as exc_info:
            api.export_csv("workspaces", organization="my-org")

        assert "Read all workspaces" in str(exc_info.value)
