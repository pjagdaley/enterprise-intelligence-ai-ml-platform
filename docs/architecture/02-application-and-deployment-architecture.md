# Application and Deployment Architecture

## Purpose
This document defines the target application architecture and Azure deployment model for the reusable Enterprise Intelligence & AI/ML Platform. Banking is the reference domain; industry-specific adapters, data models and workflows extend the shared platform.

![Application and Azure deployment architecture](diagrams/02-application-deployment.png)

## Application components
The application tier is organized around bounded contexts and independently deployable services:
- **Customer Service:** customer profile and lifecycle operations.
- **Account Service:** account master data and account-level operations.
- **Transaction Service:** transaction validation, state transitions and event publication.
- **Fraud Inference Service:** online fraud scoring and response normalization.
- **RAG Service:** governed enterprise knowledge retrieval and grounded responses.
- **Agent Service:** stateful workflow orchestration and controlled tool execution.

FastAPI is used for Python-based APIs. Each service owns its API contract and business rules. Cross-service workflows use explicit APIs and asynchronous events rather than shared database writes.

## Edge and API management
Azure Front Door and WAF provide internet-facing edge protection where required. Azure API Management provides API publication, authentication policy integration, throttling, quotas, versioning and consumer governance. Internal service-to-service traffic uses workload identity and least-privilege authorization.

## Runtime and deployment
Azure Container Apps is the default container application runtime. AKS is an alternative where Kubernetes-specific control, workload density or networking requirements justify its operational overhead. Azure Container Registry stores container images with controlled build, scan and promotion processes.

Production environments use governed environment boundaries, private connectivity where supported, private DNS and controlled egress. Development/reference environments use smaller cost-controlled profiles.

## Data and integration
Azure Database for PostgreSQL stores transactional relational state. Services own their schemas and migrations. Azure Event Hubs decouples transaction producers from streaming consumers. Idempotency keys, event identifiers, schema versioning, retries, replay and reconciliation support reliable integration.

## Identity and operations
Microsoft Entra ID provides workforce and application identity integration. Managed identities are preferred for Azure resource access. Azure Key Vault manages secrets, certificates and keys. Azure Monitor, Application Insights, Log Analytics and OpenTelemetry provide correlated logs, metrics and traces.

## Deployment and resilience
Terraform provisions infrastructure through reviewed plans and controlled applies. GitHub Actions uses federated OIDC rather than long-lived cloud credentials. Deployment pipelines apply validation, build, test, security and approval gates. Services use health probes, bounded autoscaling, timeouts, retries with jitter, circuit breakers and graceful degradation.

Availability zones, database HA, private endpoints, regional recovery, autoscaling limits and service tiers are selected per workload profile. Capacity and latency objectives require representative load and failure testing.
