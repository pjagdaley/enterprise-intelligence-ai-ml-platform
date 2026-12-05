# ADR-011: Terraform and GitHub Actions OIDC for Delivery

- **Status:** Accepted — target architecture
- **Date:** 2026-12-05
- **Decision owners:** DevSecOps and platform architecture

## Context
Infrastructure and application delivery must be repeatable, reviewable and avoid long-lived deployment credentials.

## Decision
Use Terraform for infrastructure as code and GitHub Actions for CI/CD. Configure GitHub Actions to authenticate to Azure through OIDC federation rather than storing long-lived Azure client secrets. Protect and access-control remote Terraform state; require plan review and appropriate approval gates before apply and production promotion.

## Rationale
Declarative infrastructure and federated workload identity improve repeatability, auditability and credential hygiene.

## Consequences
- Terraform modules, environment-specific variables, state locking/protection and change review are required.
- Pipeline permissions must be narrowly scoped and separated by environment.
- Build, test, dependency/container scanning, artifact publication and controlled promotion form the delivery path.
- OIDC trust configuration and repository/environment protections become part of the security baseline.
