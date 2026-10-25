"""Organization API methods."""

from __future__ import annotations

from collections.abc import Iterator
from fnmatch import fnmatch
from typing import TYPE_CHECKING

from terrapyne.models.organization import Organization

if TYPE_CHECKING:
    from terrapyne.api.client import TFCClient


class OrganizationAPI:
    """Organization API operations."""

    def __init__(self, client: TFCClient) -> None:
        """Initialize organization API.

        Args:
            client: TFC API client
        """
        self.client = client

    def list(self, search: str | None = None) -> tuple[Iterator[Organization], int | None]:
        """List accessible organizations with optional client-side search filtering.

        Args:
            search: Search pattern for organization names (wildcards like takeda* or substring)

        Returns:
            Tuple of (iterator of Organization instances, total count or None)
        """
        items_iterator, total_count = self.client.paginate("/organizations")

        def org_iterator() -> Iterator[Organization]:
            for item in items_iterator:
                org = Organization.from_api_response(item)
                if search:
                    if "*" in search or "?" in search:
                        if not fnmatch(org.name.lower(), search.lower()):
                            continue
                    elif search.lower() not in org.name.lower():
                        continue
                yield org

        return org_iterator(), None if search else total_count

    def get(self, organization: str | None = None) -> Organization:
        """Get organization details.

        Args:
            organization: Organization name (uses client default if not specified)

        Returns:
            Organization instance

        Raises:
            ValueError: If no organization is specified or found in context
            TFCAPIError: If API call fails
        """
        org = self.client.get_organization(organization)
        response = self.client.get(f"/organizations/{org}")
        return Organization.from_api_response(response["data"])
