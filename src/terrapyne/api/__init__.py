"""Terraform Cloud API client."""

from .client import TFCClient
from .explorer import ExplorerAPI
from .workspaces import WorkspaceAPI

# Ensure WorkspaceAPI is attached to TFCClient
__all__ = ["ExplorerAPI", "TFCClient", "WorkspaceAPI"]
