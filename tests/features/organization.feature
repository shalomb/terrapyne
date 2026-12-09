Feature: Organization discovery and inspection
  As a DevOps engineer or autonomous agent
  I want to discover accessible Terraform Cloud organizations and inspect their settings
  So I can operate without requiring an existing organization context or resorting to raw API calls

  Scenario: List accessible organizations without an active org context
    Given a valid TFC API token
    And no organization context is configured
    When I run "tfc org list"
    Then the command should succeed
    And the output should contain "Name"
    And the output should contain "Email"
    And the output should contain "Collaborator Auth Policy"
    And the output should contain "Plan / Trial"
    And the output should contain "Created"

  Scenario: List organizations with wildcard search and JSON output
    Given multiple organizations exist: "takeda", "takeda-sandbox", "acme-corp"
    When I run "tfc org list --search takeda* --format json"
    Then the command should succeed
    And the JSON output should be a list of 2 organizations
    And the JSON output should contain organization "takeda"
    And the JSON output should contain organization "takeda-sandbox"

  Scenario: List organizations with substring search
    Given multiple organizations exist: "takeda", "takeda-sandbox", "acme-corp"
    When I run "tfc org list --search corp --format json"
    Then the command should succeed
    And the JSON output should be a list of 1 organizations
    And the JSON output should contain organization "acme-corp"

  Scenario: Show organization details by argument
    Given an organization "takeda" exists in TFC
    When I run "tfc org show takeda"
    Then the command should succeed
    And the output should contain "Organization: takeda"
    And the output should contain "External ID"
    And the output should contain "Default Execution Mode"

  Scenario: Show organization details with JSON output
    Given an organization "takeda" exists in TFC
    When I run "tfc org show takeda --format json"
    Then the command should succeed
    And the JSON output should contain field "name" with value "takeda"
    And the JSON output should contain field "external_id" with value "org-123456"

  Scenario: Show organization details resolved from context
    Given an organization "takeda" exists in TFC
    And the organization context resolves "takeda"
    When I run "tfc org show"
    Then the command should succeed
    And the output should contain "Organization: takeda"

  Scenario: Show organization fails when no organization specified or in context
    Given no organization context is configured
    When I run "tfc org show"
    Then the command should fail
    And the error should mention "No organization specified"

  Scenario: List organizations when none found
    Given no organizations exist in TFC
    When I run "tfc org list"
    Then the command should succeed
    And the output should contain "No organizations found"

  Scenario: List organizations when none match search
    Given multiple organizations exist: "takeda", "takeda-sandbox", "acme-corp"
    When I run "tfc org list --search nonexistent"
    Then the command should succeed
    And the output should contain "No organizations found matching 'nonexistent'"

  Scenario: List organizations when none match search in JSON mode
    Given multiple organizations exist: "takeda", "takeda-sandbox", "acme-corp"
    When I run "tfc org list --search nonexistent --format json"
    Then the command should succeed
    And the JSON output should be a list of 0 organizations
