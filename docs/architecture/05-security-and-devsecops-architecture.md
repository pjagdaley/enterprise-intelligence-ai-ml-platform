# Security and DevSecOps Architecture

## Purpose
This document defines the target security, identity, governance and software-delivery controls for the Enterprise Intelligence & AI/ML Platform.

## Identity and access management
Microsoft Entra ID integrates workforce and application identity. Managed identities are preferred for Azure workload-to-resource access. Role-based access control follows least privilege, separation of duties and environment boundaries. Privileged access is time-bound and auditable where supported.

Tenant context is established from trusted identity claims and server-side policy. A tenant identifier supplied by a client is not trusted as an authorization decision. Tenant isolation is enforced across APIs, databases, storage paths, event consumers, search indexes, model assets and audit records.

## Secrets, keys and data protection
Azure Key Vault manages secrets, certificates and keys. Secrets are not committed to source control, embedded in images or exposed in logs. Encryption in transit and at rest is enabled according to service capabilities and policy. Customer-managed keys are used where regulatory or contractual requirements justify them.

Data is classified and governed through access policies, retention, minimization, masking or tokenization where appropriate, and auditable access. Synthetic data is used for the banking reference environment.

## Network security
Production topology uses network segmentation, private endpoints and private DNS for supported services, and controlled outbound connectivity. Internet-facing ingress is protected through appropriate edge controls and WAF policies. Egress paths are explicitly governed; NAT and firewall architecture are sized and costed according to the selected deployment profile.

## Application and AI security
API controls include authentication, authorization, schema validation, throttling, request limits and audit. Service-to-service calls use workload identity and explicit trust boundaries.

GenAI controls include tenant-scoped retrieval, document ACL enforcement, prompt-injection defenses, input/output validation, sensitive-data handling, tool allowlists, server-side authorization, rate limits, human approval and traceability. Models do not receive unrestricted infrastructure or database credentials.

## Infrastructure as Code and CI/CD
Terraform modules define reusable infrastructure and environment configuration. Remote state is protected, access-controlled and versioned. Plans are reviewed before apply. GitHub Actions uses OIDC federation to Azure, avoiding long-lived deployment secrets.

The delivery pipeline includes source validation, unit/integration tests, dependency and container scanning, image build, artifact publication, environment promotion and approval gates. Configuration is separated from source code and secrets are injected at runtime from approved secret stores.

## Governance and validation
Azure Policy, resource tags, RBAC, activity logs and service audit records support governance. Logs avoid credentials and unnecessary sensitive payloads; retention follows classification and compliance requirements.

Validation includes negative authorization tests, tenant-boundary tests, secret scanning, dependency/container scanning, API abuse tests, prompt-injection and retrieval authorization tests, tool misuse tests, and review of network exposure. Security posture depends on selected service tiers, configuration, operational procedures and customer responsibilities.
