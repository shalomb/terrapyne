"""BDD tests for organization CLI commands."""

import json
from unittest.mock import MagicMock, patch

import pytest
from pytest_bdd import given, parsers, scenarios, then, when
from typer.testing import CliRunner

from terrapyne.cli.main import app
from terrapyne.models.organization import Organization

scenarios("../features/organization.feature")

runner = CliRunner()


@pytest.fixture
def org_test_state():
    return {
        "org_context": None,
        "orgs": [],
        "cli_result": None,
    }


@given("a valid TFC API token")
def valid_api_token():
    pass


@given("no organization context is configured")
def no_org_context(org_test_state):
    org_test_state["org_context"] = None


@given(parsers.parse('the organization context resolves "{org}"'))
def org_context_resolves(org_test_state, org):
    org_test_state["org_context"] = org


@given(parsers.parse('multiple organizations exist: "{org1}", "{org2}", "{org3}"'))
def multiple_orgs_exist(org_test_state, org1, org2, org3):
    org_test_state["orgs"] = [
        Organization.model_construct(
            id=org1,
            name=org1,
            external_id="org-1",
            email="admin@takeda.com",
            collaborator_auth_policy="two_factor_mandatory",
            plan_identifier="enterprise",
            cost_estimation_enabled=True,
            default_execution_mode="remote",
        ),
        Organization.model_construct(
            id=org2,
            name=org2,
            external_id="org-2",
            email="sandbox@takeda.com",
            collaborator_auth_policy="password",
            plan_identifier="trial",
            cost_estimation_enabled=False,
            default_execution_mode="local",
        ),
        Organization.model_construct(
            id=org3,
            name=org3,
            external_id="org-3",
            email="contact@acme.com",
            collaborator_auth_policy="password",
            plan_identifier="free",
            cost_estimation_enabled=False,
            default_execution_mode="remote",
        ),
    ]


@given("no organizations exist in TFC")
def no_orgs_exist_in_tfc(org_test_state):
    org_test_state["orgs"] = []
    org_test_state["explicit_empty"] = True


@given(parsers.parse('an organization "{org}" exists in TFC'))
def single_org_exists(org_test_state, org):
    org_obj = Organization.model_construct(
        id=org,
        name=org,
        external_id="org-123456",
        email=f"admin@{org}.com",
        collaborator_auth_policy="two_factor_mandatory",
        plan_identifier="enterprise",
        cost_estimation_enabled=True,
        session_timeout=60,
        default_execution_mode="remote",
    )
    org_test_state["orgs"] = [org_obj]


@when(parsers.parse('I run "{command}"'))
def run_command(org_test_state, command):
    argv = command.split()[1:]  # drop 'tfc'
    mock_client = MagicMock()

    def mock_list(search=None):
        from fnmatch import fnmatch

        items = org_test_state["orgs"]
        if org_test_state.get("explicit_empty"):
            items = []
        elif not items:
            items = [
                Organization.model_construct(
                    id="default-org",
                    name="default-org",
                    external_id="org-default",
                    email="admin@default.com",
                    collaborator_auth_policy="two_factor_mandatory",
                    plan_identifier="trial",
                )
            ]
        filtered = []
        for o in items:
            if search:
                if "*" in search or "?" in search:
                    if not fnmatch(o.name.lower(), search.lower()):
                        continue
                elif search.lower() not in o.name.lower():
                    continue
            filtered.append(o)
        return iter(filtered), len(filtered)

    def mock_get(org=None):
        target = org or org_test_state["org_context"]
        for o in org_test_state["orgs"]:
            if target in (o.name, o.id):
                return o
        if target:
            return Organization.model_construct(
                id=target,
                name=target,
                external_id="org-123456",
                email=f"admin@{target}.com",
                collaborator_auth_policy="two_factor_mandatory",
                plan_identifier="enterprise",
                cost_estimation_enabled=True,
                session_timeout=60,
                default_execution_mode="remote",
            )
        raise ValueError("Organization not specified.")

    mock_client.organizations.list.side_effect = mock_list
    mock_client.organizations.get.side_effect = mock_get

    def fake_get_client(ctx=None, organization=None, host=None):
        mock_ctx = MagicMock()
        mock_ctx.__enter__.return_value = mock_client
        mock_ctx.__exit__.return_value = None
        return mock_ctx

    def fake_resolve_org(org_arg=None, **kwargs):
        return org_arg or org_test_state["org_context"]

    with (
        patch("terrapyne.cli.org_cmd.get_client", side_effect=fake_get_client),
        patch("terrapyne.cli.context_helpers.resolve_organization", side_effect=fake_resolve_org),
    ):
        result = runner.invoke(app, argv)
        org_test_state["cli_result"] = result


@then("the command should succeed")
def command_should_succeed(org_test_state):
    res = org_test_state["cli_result"]
    assert res.exit_code == 0, f"Command failed with output: {res.output}"


@then("the command should fail")
def command_should_fail(org_test_state):
    res = org_test_state["cli_result"]
    assert res.exit_code != 0, f"Command unexpectedly succeeded with output: {res.output}"


@then(parsers.parse('the output should contain "{text}"'))
def output_should_contain(org_test_state, text):
    res = org_test_state["cli_result"]
    assert text in res.output, f"Expected '{text}' in output:\n{res.output}"


@then(parsers.parse("the JSON output should be a list of {count:d} organizations"))
def json_output_count(org_test_state, count):
    res = org_test_state["cli_result"]
    data = json.loads(res.output)
    assert isinstance(data, list)
    assert len(data) == count


@then(parsers.parse('the JSON output should contain organization "{org}"'))
def json_output_contains_org(org_test_state, org):
    res = org_test_state["cli_result"]
    data = json.loads(res.output)
    names = [item["name"] for item in data]
    assert org in names


@then(parsers.parse('the JSON output should contain field "{field}" with value "{val}"'))
def json_output_field_value(org_test_state, field, val):
    res = org_test_state["cli_result"]
    data = json.loads(res.output)
    assert str(data.get(field)) == val


@then(parsers.parse('the error should mention "{msg}"'))
def error_should_mention(org_test_state, msg):
    res = org_test_state["cli_result"]
    combined = (res.output or "") + (res.stderr or "")
    assert msg.lower() in combined.lower()


def test_org_no_subcommand_shows_help():
    """Test running tfc org without subcommand prints help."""
    res = runner.invoke(app, ["org"])
    assert res.exit_code == 0
    assert "Usage:" in res.output
    assert "org [OPTIONS] COMMAND [ARGS]" in res.output
