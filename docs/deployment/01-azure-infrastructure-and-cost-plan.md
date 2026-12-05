# Enterprise Intelligence & AI/ML Platform

## Azure Infrastructure, Capacity and Cost Plan

**Version:** 2.0\
**Target region:** Central US (`centralus`), subject to validation\
**Architecture profile:** Production-oriented target design with a
cost-controlled reference implementation

## 1. Infrastructure strategy

The platform is designed to support enterprise deployments with
different isolation, capacity, availability and regulatory requirements.
The production topology is not assumed to be a single fixed SKU
configuration. Each enterprise deployment selects a service profile
based on workload, data classification, residency, SLOs and cost
envelope.

The initial banking reference implementation uses synthetic data and a
limited development footprint. Production capacity settings must be
established through workload modelling and performance testing.

Existing Azure lab resources are not reused or modified. A new project
resource group and protected Terraform state are used.

## 2. Deployment profiles

  ---------------------------------------------------------------------------------
  Profile                 Intended use            Architecture characteristics
  ----------------------- ----------------------- ---------------------------------
  Reference / development Functional engineering  Small SKUs, bounded data,
                          and integration         scale-to-zero where suitable,
                                                  limited retention, no HA claims

  Production standard     Business-critical       Zone-aware services where
                          enterprise workloads    supported, private networking,
                                                  autoscaling, HA database,
                                                  monitored backups, defined SLOs

  Production regulated /  High-sensitivity or     Dedicated tenant data plane,
  dedicated               strict isolation        isolated
                          workloads               subscription/network/resources,
                                                  customer-managed keys where
                                                  required, stronger audit and
                                                  residency controls, tested DR
  ---------------------------------------------------------------------------------

The production profiles are design options. Actual service availability,
regional support, quotas and SKU suitability must be confirmed before
deployment.

## 3. Resource inventory and production responsibilities

  -----------------------------------------------------------------------
  Layer                   Azure services          Production
                                                  responsibility
  ----------------------- ----------------------- -----------------------
  Edge and API security   Azure Front Door, WAF,  Edge protection, API
                          API Management (as      policy, throttling,
                          required)               quotas, versioning and
                                                  controlled ingress

  Application compute     Azure Container Apps or Stateless service
                          AKS where justified     hosting, horizontal
                                                  scaling, rollout and
                                                  workload isolation

  Container supply chain  Azure Container         Private image storage,
                          Registry                image scanning
                                                  integration and
                                                  controlled promotion

  Identity                Microsoft Entra ID,     Workforce/workload
                          Managed Identities      identity, federation
                                                  and least privilege

  Secrets and keys        Azure Key Vault         Secret lifecycle,
                                                  certificates and key
                                                  management

  Operational database    Azure Database for      Transactional
                          PostgreSQL Flexible     persistence, HA,
                          Server                  backup/PITR, connection
                                                  management and read
                                                  scaling where required

  Event backbone          Azure Event Hubs        Partitioned event
                                                  ingestion, consumer
                                                  isolation, retention
                                                  and throughput scaling

  Data lake               ADLS Gen2               Durable raw/curated
                                                  data, lifecycle
                                                  policies, access
                                                  control and recovery

  Lakehouse               Azure Databricks,       Batch/stream
                          Spark, Delta Lake,      processing, data
                          Lakeflow                quality, transformation
                                                  and feature engineering

  Data/AI governance      Unity Catalog           Catalog, schema, table,
                                                  model permissions and
                                                  lineage

  MLOps                   MLflow, model registry  Experiment tracking,
                          and serving             model approval,
                                                  deployment, monitoring
                                                  and rollback

  GenAI                   Microsoft Foundry       Model deployment,
                                                  evaluation and model
                                                  lifecycle integration

  Retrieval               Azure AI Search         Indexing, hybrid/vector
                                                  retrieval,
                                                  replicas/partitions as
                                                  required

  Agent runtime           LangGraph services and  Stateful orchestration,
                          MCP servers on          authorized tools, human
                          application compute     approval and audit

  Observability           Azure Monitor,          Metrics, logs, traces,
                          Application Insights,   alerting, SLO reporting
                          Log Analytics,          and incident diagnosis
                          OpenTelemetry           

  Network                 VNet, private           Network segmentation,
                          endpoints, private DNS, private service access
                          firewall/NAT as         and controlled egress
                          required                

  Governance              Azure Policy, RBAC,     Policy enforcement,
                          resource locks/tags and resource governance and
                          audit                   accountability

  Delivery                Terraform, GitHub       Repeatable
                          Actions, OIDC           infrastructure and
                                                  controlled application
                                                  deployment
  -----------------------------------------------------------------------

## 4. Capacity assumptions for initial production sizing

The following is a planning profile, not a final SKU bill of materials:

-   1,000 concurrent active client sessions as an initial load-design
    baseline.
-   100 requests/second sustained API throughput as a starting test
    profile, with burst tests above baseline.
-   Stateless API services scale horizontally.
-   Transactional PostgreSQL capacity is sized using connection count,
    write rate, query mix, storage growth and HA requirements.
-   Event Hubs partitions and throughput are sized using average and
    peak events/second, event size, retention and consumer parallelism.
-   ADLS capacity is sized from daily ingest, retention, Delta table
    growth, checkpoints and lifecycle policy.
-   Databricks compute is sized by job duration, data volume,
    concurrency and streaming freshness.
-   AI Search capacity is sized by index size, vector dimensions, query
    rate, indexing throughput and availability requirements.
-   Foundry model deployment is sized using tokens/second, context
    length, concurrency, model availability and latency requirements.

A thousand concurrent sessions does not imply a thousand enterprise
tenants. A thousand tenants require a separate tenant lifecycle,
isolation and noisy-neighbour capacity model.

## 5. Performance and service objectives

Initial target objectives to validate:

  -----------------------------------------------------------------------
  Workload                            Initial target
  ----------------------------------- -----------------------------------
  Simple authenticated read API       p95 ≤ 300 ms

  Synchronous transaction acceptance  p95 ≤ 500 ms, excluding
                                      asynchronous analytics and external
                                      payment rails

  Fraud model inference               p95 ≤ 150 ms at the inference
                                      service boundary, subject to
                                      model/serving choice

  Event publish acknowledgement       p95 ≤ 100 ms under defined event
                                      load

  Event-to-lakehouse freshness        Defined separately in
                                      seconds/minutes based on streaming
                                      architecture

  Critical API availability           Initial objective 99.9% monthly,
                                      subject to architecture and support
                                      tier

  Critical data recovery              Initial design objective RPO ≤ 15
                                      minutes and RTO ≤ 4 hours where
                                      supported and validated
  -----------------------------------------------------------------------

These are proposed engineering objectives, not measured performance,
contractual SLAs or achieved production results. They require
representative load tests, dependency measurements and failure
exercises.

## 6. Cost estimation and approval

A production-oriented architecture can have materially different cost
from the short-lived reference deployment. Costs are driven by
provisioned capacity, HA/zone redundancy, search replicas and
partitions, event throughput, database compute/storage, Databricks DBUs
and underlying compute, model inference, network egress, private
endpoints and log ingestion.

Before provisioning: 1. Select the deployment profile. 2. Validate
Central US service and SKU availability. 3. Confirm quotas and model
deployment capacity. 4. Build an itemized estimate in the Azure Pricing
Calculator. 5. Separate fixed hourly capacity charges from usage-based
charges. 6. Calculate expected deployment-window cost and steady-state
production cost separately. 7. Record trial credit applicability and any
services not covered by trials. 8. Obtain explicit approval for the
architecture and budget.

Do not represent an indicative monthly range as a verified quote. The
approved cost ceiling is established only after the SKU-level estimate
is reviewed.

## 7. Cost and operational controls

-   Use autoscaling and scale-to-zero only where compatible with latency
    and availability objectives.
-   Apply Databricks job clusters or appropriate serverless/job compute
    rather than idle interactive compute.
-   Terminate unused Databricks compute and SQL warehouses.
-   Configure database backup retention and storage lifecycle
    intentionally.
-   Set Log Analytics ingestion and retention controls.
-   Use budget alerts and cost allocation tags per tenant, environment
    and capability.
-   Track AI tokens, model throughput, search capacity and agent tool
    usage.
-   Avoid unnecessary private endpoints, NAT, firewalls and dedicated
    capacity in the reference deployment.
-   Keep a complete resource inventory and explicit teardown procedure
    for temporary environments.

## 8. Teardown and recovery

For temporary validation environments, preserve Terraform state, source
code, selected synthetic datasets and required model artifacts before
destruction. Identify resources outside Terraform, retained backups,
storage, images, logs, private endpoints and search/event capacity.
Destroy in dependency-safe order and verify the subscription cost view
afterwards.

Production environments are not dismantled as part of normal validation.
They use controlled change, backup, recovery, retention and
decommissioning procedures.

## 9. Approval gate

No resource is provisioned until the user explicitly approves: -
Deployment profile and architecture - Resource inventory and exact
SKUs - Central US availability and quotas - Itemized deployment and
steady-state estimates - Security/network topology - Backup, recovery
and teardown approach
