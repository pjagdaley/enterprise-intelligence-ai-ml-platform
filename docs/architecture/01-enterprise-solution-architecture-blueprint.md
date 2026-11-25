# Enterprise Intelligence & AI/ML Platform

## Enterprise Solution Architecture Blueprint

**Version:** 0.1 --- Working baseline\
**Date:** 25 November 2026\
**Status:** Proposed; subject to user approval before Azure provisioning

## 1. Purpose and scope

Build an industry-agnostic, cloud-native Enterprise Intelligence & AI/ML
Platform using Microsoft Azure and Azure Databricks. Banking is the
first reference implementation. The platform patterns should be reusable
across healthcare, insurance, retail, manufacturing and other
industries.

The six mandatory capability domains are:

1.  Cloud-Native Enterprise Architecture
2.  Real-Time Data Engineering and Lakehouse
3.  Production MLOps
4.  Governed Generative AI and Agentic AI
5.  DevSecOps and Platform Engineering
6.  Enterprise Governance, Security and Resilience

**Delivery constraint:** prioritize a working integrated demonstrator
over production-grade completeness. Use synthetic banking data only.

## 2. Architecture principles

-   Separate reusable platform capabilities from banking-specific
    business logic.
-   Separate transactional processing, analytical processing and AI
    orchestration.
-   Use managed Azure services where they reduce operational effort.
-   Use Terraform for repeatable infrastructure provisioning.
-   Use managed identities and least-privilege authorization where
    supported.
-   Keep compute short-lived and costs observable.
-   Defer optional services unless a demonstrated requirement justifies
    them.
-   Do not provision Azure resources until the architecture and cost
    estimate are explicitly approved.

## 3. Logical architecture

``` text
Channels / Synthetic Banking Producers
                 |
       API and Event Integration
          |               |
     FastAPI APIs     Azure Event Hubs
          |               |
      PostgreSQL          |
                          v
                    ADLS Gen2
                          |
                 Azure Databricks
             Spark / Delta / Lakeflow
                          |
               Bronze -> Silver -> Gold
                          |
          +---------------+----------------+
          |                                |
       MLflow                         Analytics
  Fraud model lifecycle
          |
   Model inference API

AI interaction:
FastAPI -> LangGraph orchestrator
             |             |
       Azure AI Search   MCP tools
             |             |
       Foundry model   Authorized banking APIs
             |
    Guardrails / human approval
             |
     Response / approved action / audit
```

## 4. Capability and component responsibilities

  -----------------------------------------------------------------------
  Capability              Initial implementation  Responsibility
  ----------------------- ----------------------- -----------------------
  Cloud-native            Azure Container Apps,   Host customer, account
  application             FastAPI                 and transaction APIs
                                                  and AI-facing services

  Operational persistence Azure Database for      Store operational
                          PostgreSQL              banking entities and
                                                  transaction state

  Secrets and workload    Key Vault, Managed      Protect secrets and
  identity                Identity, Entra ID      authenticate
                                                  users/workloads

  Event integration       Azure Event Hubs        Ingest transaction
                                                  events asynchronously

  Data lake               ADLS Gen2               Store raw and curated
                                                  data, Delta data and
                                                  checkpoints

  Data processing         Azure Databricks,       Transform batch and
                          Spark, Delta Lake       streaming data

  Data governance         Unity Catalog           Govern data and model
                                                  assets, permissions and
                                                  lineage

  MLOps                   MLflow and model        Track experiments,
                          registry                register and manage
                                                  model versions

  Model inference         Databricks Model        Expose fraud
                          Serving or FastAPI      predictions to
                                                  application workflows

  Generative AI           Microsoft Foundry       Model access,
                                                  deployment and
                                                  evaluation

  Enterprise retrieval    Azure AI Search         Index and retrieve
                                                  synthetic banking
                                                  policies and knowledge

  Agent orchestration     LangGraph               Manage stateful agent
                                                  workflows

  Tool integration        MCP server              Expose explicitly
                                                  authorized business
                                                  tools

  CI/CD                   GitHub Actions with     Build, validate and
                          OIDC                    deploy without stored
                                                  Azure credentials

  Infrastructure          Terraform               Provision and tear down
                                                  Azure resources

  Observability           Azure Monitor /         Collect application and
                          Application Insights    platform telemetry
  -----------------------------------------------------------------------

Product names, feature availability, SKU availability and regional
support must be rechecked at implementation time.

## 5. Banking reference implementation

Initial business capabilities:

-   Customer management
-   Account management
-   Transaction and payment initiation
-   Fraud detection and investigation
-   Customer and transaction analytics
-   Banking policy knowledge assistant

The first end-to-end scenario is a synthetic banking transfer:

1.  A client submits a transfer request to the transaction API.
2.  The API authenticates and validates the request and applies
    transaction rules.
3.  PostgreSQL stores operational state.
4.  The service publishes a transaction event to Event Hubs.
5.  The data pipeline lands the event in ADLS and processes it through
    Bronze, Silver and Gold.
6.  A fraud model scores transaction features through an inference
    interface.
7.  Business rules determine the next action; the model score alone does
    not authorize a payment.
8.  A LangGraph investigation agent can retrieve policy evidence and
    call authorized MCP tools.
9.  Sensitive actions require human approval.
10. Decisions and actions are auditable.

The synchronous payment response must not depend on a Spark micro-batch
completing. The transactional and analytical paths are asynchronous and
have separate latency and failure policies.

## 6. Initial deployment decisions

  -----------------------------------------------------------------------
  Area                    Initial decision        Deferred
  ----------------------- ----------------------- -----------------------
  Compute                 Azure Container Apps    AKS

  Operational database    PostgreSQL Flexible     Cosmos DB
                          Server                  

  Streaming               Event Hubs              Self-managed Kafka

  Lakehouse               ADLS Gen2 +             Fabric / Synapse
                          Databricks + Delta      

  Search                  Azure AI Search         Separate vector
                                                  database

  Agent framework         LangGraph + MCP         Multiple competing
                                                  orchestration
                                                  frameworks

  Infrastructure          Terraform               Parallel Bicep
                                                  implementation

  Environments            One isolated            Separate full
                          development environment dev/test/prod estates
  -----------------------------------------------------------------------

The initial MLOps implementation prioritizes one fraud model.
Credit-risk capability is represented in the architecture and
repository, but a second fully trained and served model is optional if
time permits.

## 7. Security and governance baseline

-   Entra ID for user identity and application authentication where
    applicable.
-   Managed identities for Azure workload-to-service authentication
    where supported.
-   Key Vault for secrets, certificates and keys.
-   Least-privilege Azure RBAC and application-level authorization.
-   TLS for service communication and encryption at rest through service
    defaults.
-   Unity Catalog permissions for governed data and model assets.
-   Synthetic data only; no real customer or payment data.
-   MCP tools call authorized application APIs, not unrestricted
    database access.
-   Human approval for sensitive or irreversible actions.
-   Centralized application and platform logs with controlled retention.

Private networking, multi-region resilience, formal SLOs and
comprehensive DR are not part of the initial short-lived demonstrator
unless required by service constraints or explicitly approved.

## 8. Key architecture risks and controls

  -----------------------------------------------------------------------
  Risk                                Control
  ----------------------------------- -----------------------------------
  Trial credit or service quota       Check subscription balance, quota
  exhaustion                          and SKU before deployment

  Regional feature unavailability     Validate Central US service and
                                      model availability before selecting
                                      dependencies

  AI service capacity or model quota  Select an available
  unavailable                         model/deployment or defer that
                                      component; do not assume
                                      availability

  Event duplication or retries        Use event identifiers, idempotent
                                      consumers and reconciliation

  Fraud model false positives         Treat score as decision support;
                                      apply explicit business rules and
                                      review

  Agent unsafe tool execution         Allowlist tools, validate
                                      arguments, authorize each action
                                      and require approval

  Residual charges after testing      Inventory resources and explicitly
                                      destroy billable services and
                                      retained capacity
  -----------------------------------------------------------------------

## 9. Success criteria

The demonstrator is successful when a synthetic transaction can be
submitted through the API, persisted in PostgreSQL, emitted to Event
Hubs, processed into governed lakehouse tables, scored by a fraud model,
and investigated through a governed AI workflow with traceable tool
calls and approval controls.

The implementation is a demonstrator, not a production banking service
or a claim of regulatory certification.
