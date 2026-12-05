# Architecture Decision Records (ADRs)

This folder records the major architectural decisions for the Enterprise Intelligence & AI/ML Platform. Each decision is maintained as a separate, numbered document so it can be reviewed, referenced and superseded independently.

## Decision index

| ADR | Decision | Record |
|---|---|---|
| ADR-001 | Azure as the cloud platform and Central US as the reference region | [01](01-cloud-platform-and-region.md) |
| ADR-002 | Domain-oriented microservices with FastAPI | [02](02-domain-microservices-and-api-style.md) |
| ADR-003 | Azure Container Apps as the default application runtime | [03](03-container-apps-as-default-runtime.md) |
| ADR-004 | PostgreSQL for operational state; lakehouse for analytics | [04](04-operational-database-and-data-ownership.md) |
| ADR-005 | Azure Event Hubs as the event ingestion backbone | [05](05-event-hubs-for-asynchronous-integration.md) |
| ADR-006 | ADLS Gen2, Databricks, Delta Lake and Medallion architecture | [06](06-adls-databricks-delta-medallion-lakehouse.md) |
| ADR-007 | Unity Catalog for lakehouse governance | [07](07-unity-catalog-governance.md) |
| ADR-008 | MLflow for experiment tracking and model lifecycle | [08](08-mlflow-model-lifecycle.md) |
| ADR-009 | Governed RAG and tenant-aware enterprise retrieval | [09](09-governed-rag-and-enterprise-search.md) |
| ADR-010 | LangGraph and MCP for governed agent workflows | [10](10-langgraph-and-mcp-agent-orchestration.md) |
| ADR-011 | Terraform and GitHub Actions OIDC for delivery | [11](11-terraform-and-oidc-based-delivery.md) |

## Status convention

- **Proposed:** under review; not yet approved.
- **Accepted:** selected for the target architecture.
- **Superseded:** replaced by a later ADR; retain the record and link to its replacement.
- **Rejected:** considered but not selected; retain the rationale.

The records in this package use **Accepted — target architecture** to distinguish approved design direction from implementation evidence. An accepted ADR does not imply that the capability has already been deployed, tested or operated in production.

## Updating decisions

Do not silently rewrite a materially changed decision. Create a new numbered ADR, explain what it supersedes, and update this index. Keep decision statements concise and record meaningful trade-offs and operational consequences.
