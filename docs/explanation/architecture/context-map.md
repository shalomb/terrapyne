[← AGENTS](../../../AGENTS.md)

# Context Map

```mermaid
graph LR
  tfc["HCP Terraform / TFE API v2"] -->|JSON:API over HTTPS| this["terrapyne"]
  creds["Terraform CLI credentials file"] -->|token| this
  backend["Terraform cloud/remote backend config"] -->|org + workspace context| this
  this -->|Python SDK| scripts["user scripts and services"]
  this -->|tfc CLI, JSON output| agents["shells, CI jobs, AI agents"]
```

| Neighbour | Relation | Contract | Pinned version |
|---|---|---|---|
| HCP Terraform / Terraform Enterprise | upstream | [API v2](https://developer.hashicorp.com/terraform/cloud-docs/api-docs) | v2 (unversioned beyond major) |
| Terraform CLI | upstream | `~/.terraform.d/credentials.tfrc.json`, `cloud`/`remote` backend blocks | — |
| Python scripts | downstream | `terrapyne` SDK ([reference](../../reference/sdk.md)) | this repo's version |
| Shells, CI, agents | downstream | `tfc` CLI ([reference](../../reference/cli-reference.md)) | this repo's version |
