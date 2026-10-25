"""Tests for Organization model and OrganizationAPI."""

from datetime import datetime, timezone
from unittest.mock import MagicMock

import pytest

from terrapyne.api.client import TFCClient
from terrapyne.api.organizations import OrganizationAPI
from terrapyne.models.organization import Organization


@pytest.fixture
def mock_client():
    client = MagicMock(spec=TFCClient)
    client.organization = None
    return client


@pytest.fixture
def org_api(mock_client):
    return OrganizationAPI(mock_client)


def test_organization_model_from_api_response_full():
    """Test creating Organization model from complete API response."""
    data = {
        "id": "takeda",
        "type": "organizations",
        "attributes": {
            "name": "takeda",
            "external-id": "org-abc12345",
            "email": "admin@example.com",
            "collaborator-auth-policy": "two_factor_mandatory",
            "plan-identifier": "enterprise",
            "cost-estimation-enabled": True,
            "session-timeout": 120,
            "default-execution-mode": "remote",
            "created-at": "2024-01-15T10:30:00.000Z",
        },
    }
    org = Organization.from_api_response(data)

    assert org.id == "takeda"
    assert org.name == "takeda"
    assert org.external_id == "org-abc12345"
    assert org.email == "admin@example.com"
    assert org.collaborator_auth_policy == "two_factor_mandatory"
    assert org.plan_identifier == "enterprise"
    assert org.cost_estimation_enabled is True
    assert org.session_timeout == 120
    assert org.default_execution_mode == "remote"
    assert org.created_at == datetime(2024, 1, 15, 10, 30, tzinfo=timezone.utc)


def test_organization_model_from_api_response_minimal():
    """Test creating Organization model with minimal API response."""
    data = {
        "id": "minimal-org",
        "type": "organizations",
        "attributes": {},
    }
    org = Organization.from_api_response(data)

    assert org.id == "minimal-org"
    assert org.name == "minimal-org"
    assert org.external_id is None
    assert org.email is None
    assert org.collaborator_auth_policy is None
    assert org.plan_identifier is None
    assert org.cost_estimation_enabled is False
    assert org.session_timeout is None
    assert org.default_execution_mode is None
    assert org.created_at is None


def test_organization_model_fallback_id_and_name():
    """Test that id and name fallback to each other if one is missing in attributes."""
    data_with_name_only = {
        "attributes": {"name": "org-from-name"},
    }
    org = Organization.from_api_response(data_with_name_only)
    assert org.id == "org-from-name"
    assert org.name == "org-from-name"


def test_list_organizations_no_search(org_api, mock_client):
    """Test listing organizations without search filter."""
    raw_items = [
        {"id": "org-1", "attributes": {"name": "org-1"}},
        {"id": "org-2", "attributes": {"name": "org-2"}},
    ]
    mock_client.paginate.return_value = (iter(raw_items), 2)

    orgs_iter, total = org_api.list()
    orgs = list(orgs_iter)

    assert len(orgs) == 2
    assert [o.name for o in orgs] == ["org-1", "org-2"]
    assert total == 2
    mock_client.paginate.assert_called_once_with("/organizations")


def test_list_organizations_wildcard_search(org_api, mock_client):
    """Test listing organizations with wildcard glob filter."""
    raw_items = [
        {"id": "takeda", "attributes": {"name": "takeda"}},
        {"id": "takeda-sandbox", "attributes": {"name": "takeda-sandbox"}},
        {"id": "acme-corp", "attributes": {"name": "acme-corp"}},
    ]
    mock_client.paginate.return_value = (iter(raw_items), 3)

    orgs_iter, total = org_api.list(search="takeda*")
    orgs = list(orgs_iter)

    assert len(orgs) == 2
    assert [o.name for o in orgs] == ["takeda", "takeda-sandbox"]
    assert total is None
    mock_client.paginate.assert_called_once_with("/organizations")


def test_list_organizations_substring_search(org_api, mock_client):
    """Test listing organizations with case-insensitive substring filter."""
    raw_items = [
        {"id": "takeda", "attributes": {"name": "takeda"}},
        {"id": "takeda-sandbox", "attributes": {"name": "takeda-sandbox"}},
        {"id": "acme-corp", "attributes": {"name": "ACME-Corp"}},
    ]
    mock_client.paginate.return_value = (iter(raw_items), 3)

    orgs_iter, total = org_api.list(search="corp")
    orgs = list(orgs_iter)

    assert len(orgs) == 1
    assert orgs[0].name == "ACME-Corp"
    assert total is None


def test_get_organization_with_argument(org_api, mock_client):
    """Test getting an organization by explicit name."""
    mock_client.get_organization.side_effect = lambda o=None: o or mock_client.organization
    mock_client.get.return_value = {
        "data": {
            "id": "takeda",
            "type": "organizations",
            "attributes": {
                "name": "takeda",
                "external-id": "org-12345",
            },
        }
    }

    org = org_api.get("takeda")

    assert org.id == "takeda"
    assert org.external_id == "org-12345"
    mock_client.get.assert_called_once_with("/organizations/takeda")


def test_get_organization_uses_client_default(org_api, mock_client):
    """Test getting an organization using client's default organization."""
    mock_client.organization = "default-org"
    mock_client.get_organization.side_effect = lambda o=None: o or mock_client.organization
    mock_client.get.return_value = {
        "data": {
            "id": "default-org",
            "type": "organizations",
            "attributes": {"name": "default-org"},
        }
    }

    org = org_api.get()

    assert org.name == "default-org"
    mock_client.get.assert_called_once_with("/organizations/default-org")


def test_get_organization_raises_without_org(org_api, mock_client):
    """Test get raises ValueError when no organization is provided or set on client."""

    def _raise(org=None):
        if not org and not mock_client.organization:
            raise ValueError("Organization not specified.")
        return org or mock_client.organization

    mock_client.get_organization.side_effect = _raise

    with pytest.raises(ValueError, match="Organization not specified"):
        org_api.get()


def test_client_cached_property_organizations():
    """Test TFCClient.organizations property instantiation."""
    client = TFCClient(organization="test-org")
    assert isinstance(client.organizations, OrganizationAPI)
    assert client.organizations.client is client
