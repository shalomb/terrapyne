Feature: HCP Terraform Explorer Support
  As an operator or automation agent
  I want to query organization-wide workspace inventory, providers, modules, and Terraform versions via Explorer
  So that I can monitor drift, versions, and usage in single queries without state crawling

  Scenario: Query providers across an organization
    Given the TFC Explorer API returns providers for organization "takeda"
    When I run "tfc explore providers -o takeda --search TakedaSharedTags"
    Then the command succeeds
    And the output contains "TakedaSharedTags"

  Scenario: Query modules across an organization
    Given the TFC Explorer API returns modules for organization "takeda"
    When I run "tfc explore modules -o takeda"
    Then the command succeeds
    And the output contains "terraform-aws-vpc"

  Scenario: Query Terraform versions across an organization
    Given the TFC Explorer API returns versions for organization "takeda"
    When I run "tfc explore versions -o takeda"
    Then the command succeeds
    And the output contains "1.5.7"

  Scenario: Query workspaces view with convenience flags and where expressions
    Given the TFC Explorer API returns workspaces for organization "takeda"
    When I run "tfc explore workspaces -o takeda --drifted --where project_name=10345-MAN"
    Then the command succeeds
    And the Explorer API received filter for "drifted" with operator "is" and value "true"
    And the Explorer API received filter for "project_name" with operator "is" and value "10345-MAN"

  Scenario: Query workspaces with project flag as external ID
    Given the TFC Explorer API returns workspaces for organization "takeda"
    When I run "tfc explore workspaces -o takeda --project prj-xyz123"
    Then the command succeeds
    And the Explorer API received filter for "project_external_id" with operator "is" and value "prj-xyz123"

  Scenario: Export Explorer query results as CSV
    Given the TFC Explorer API returns CSV export for organization "takeda"
    When I run "tfc explore workspaces -o takeda --csv"
    Then the command succeeds
    And the output contains "workspace_name,project_name,drifted"

  Scenario: Actionable error on 403 Forbidden
    Given the TFC Explorer API returns a 403 Forbidden error for organization "takeda"
    When I run "tfc explore workspaces -o takeda"
    Then the command exits with code 1
    And stderr indicates insufficient Explorer permissions

  Scenario: Explorer alias works identically
    Given the TFC Explorer API returns providers for organization "takeda"
    When I run "tfc explorer providers -o takeda --search TakedaSharedTags"
    Then the command succeeds
    And the output contains "TakedaSharedTags"
