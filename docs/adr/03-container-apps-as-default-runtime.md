# ADR-003: Azure Container Apps as the Default Application Runtime

- **Status:** Accepted — target architecture
- **Date:** 2026-12-05
- **Decision owners:** Platform architecture

## Context
The platform's API and orchestration services require container hosting, controlled deployment, scaling and operational isolation. Kubernetes may be appropriate for some specialized workloads but adds operational complexity.

## Decision
Use Azure Container Apps as the default runtime for containerized application services. Consider Azure Kubernetes Service (AKS) only when Kubernetes-specific control, workload density, networking or platform requirements justify its additional operational overhead.

## Rationale
Container Apps provides a managed container application platform suited to independently deployable APIs and workers while keeping the default platform footprint simpler than a self-managed Kubernetes operating model.

## Consequences
- Container images are built, scanned, stored in Azure Container Registry and promoted through controlled environments.
- Runtime configuration, managed identity, health probes, scaling limits and ingress policies must be defined per service.
- AKS remains an explicit exception requiring an architecture justification and operating model.
