# ADR-001: Azure as the Cloud Platform

- **Status:** Accepted — target architecture
- **Date:** 2026-12-05
- **Decision owners:** Platform architecture

## Context
The platform requires a cloud foundation for application hosting, identity, secrets, event ingestion, lakehouse processing, AI/ML, monitoring and DevSecOps. The reference implementation is intended to demonstrate an integrated Microsoft Azure and Azure Databricks architecture.

## Decision
Use Microsoft Azure as the primary cloud platform. Use Central US (`centralus`) as the reference deployment region, subject to service availability, quota, residency and cost validation for each deployment.

## Rationale
Azure provides an integrated set of services aligned to the target design, including Entra ID, Managed Identities, Key Vault, Container Apps, PostgreSQL, Event Hubs, ADLS Gen2, Databricks and Azure Monitor.

## Consequences
- Azure-native identity, security and operational services form the default integration model.
- Region selection remains a deployment parameter where residency or service availability requires another region.
