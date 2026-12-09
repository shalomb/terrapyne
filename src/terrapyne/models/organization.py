"""Organization models."""

from __future__ import annotations

from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, Field

from terrapyne.models.utils import parse_iso_datetime


class Organization(BaseModel):
    """Terraform Cloud organization model."""

    id: str
    name: str
    external_id: str | None = Field(None, alias="external-id")
    email: str | None = None
    collaborator_auth_policy: str | None = Field(None, alias="collaborator-auth-policy")
    plan_identifier: str | None = Field(None, alias="plan-identifier")
    cost_estimation_enabled: bool = Field(False, alias="cost-estimation-enabled")
    session_timeout: int | None = Field(None, alias="session-timeout")
    default_execution_mode: str | None = Field(None, alias="default-execution-mode")
    created_at: datetime | None = Field(None, alias="created-at")

    model_config = ConfigDict(populate_by_name=True)

    @classmethod
    def from_api_response(cls, data: dict[str, Any]) -> Organization:
        """Create Organization instance from TFC API response.

        Args:
            data: API response data dict (contains 'id', 'type', 'attributes')

        Returns:
            Organization instance
        """
        attrs = data.get("attributes", {})

        created_at = None
        if attrs.get("created-at"):
            created_at = parse_iso_datetime(attrs["created-at"])

        org_id = data.get("id") or attrs.get("name", "")
        org_name = attrs.get("name") or data.get("id", "")

        return cls.model_construct(
            id=org_id,
            name=org_name,
            external_id=attrs.get("external-id"),
            email=attrs.get("email"),
            collaborator_auth_policy=attrs.get("collaborator-auth-policy"),
            plan_identifier=attrs.get("plan-identifier"),
            cost_estimation_enabled=attrs.get("cost-estimation-enabled", False),
            session_timeout=attrs.get("session-timeout"),
            default_execution_mode=attrs.get("default-execution-mode"),
            created_at=created_at,
        )
