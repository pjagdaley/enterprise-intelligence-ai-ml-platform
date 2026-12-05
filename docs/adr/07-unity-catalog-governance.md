# ADR-007: Unity Catalog for Lakehouse Governance

- **Status:** Accepted — target architecture
- **Date:** 2026-12-05
- **Decision owners:** Data governance and platform architecture

## Context
Lakehouse tables, models and related data assets require centralized discovery, permissions and lineage. The platform also requires tenant-aware authorization and least-privilege access.

## Decision
Use Databricks Unity Catalog as the primary governance layer for supported catalogs, schemas, tables, models, permissions and lineage. Enforce tenant and domain access at the data plane through governed identities and permissions; a tenant identifier by itself is not a security boundary.

## Rationale
Centralized governance improves discoverability, access consistency and lineage across data and AI assets.

## Consequences
- Catalog, schema, object ownership and group/role conventions must be defined.
- Service identities and user groups receive least-privilege grants.
- Tenant isolation must also be enforced in storage, APIs, search, event consumers and application authorization; Unity Catalog alone does not provide end-to-end tenant isolation.
- Capabilities depend on the selected Databricks edition and configuration.
