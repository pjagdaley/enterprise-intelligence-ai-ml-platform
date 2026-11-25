# Enterprise Intelligence & AI/ML Platform

## Implementation and Deployment Plan

**Version:** 0.1 --- Delivery plan\
**Date:** 25 November 2026\
**Target:** Integrated demonstrator by 3--4 December 2026; one day of
testing, then teardown

## 1. Delivery objective

Deliver a working integrated demonstrator for the six mandatory
capability domains, using synthetic banking data. Optimize for
implementation and a coherent end-to-end flow rather than extensive
documentation or exhaustive test suites.

Three concise architecture documents are sufficient for the initial
effort: 1. Enterprise Solution Architecture Blueprint 2. Azure
Infrastructure and Cost Plan 3. Implementation and Deployment Plan

## 2. Deployment sequence

### Stage A --- Before 2 December: non-Databricks Azure components

  -----------------------------------------------------------------------
  Workstream              Main tasks              Exit condition
  ----------------------- ----------------------- -----------------------
  Repository and local    Monorepo,               Services can be built
  foundation              configuration,          locally
                          Dockerfiles, local      
                          development             

  Terraform foundation    Provider, naming,       Terraform
                          resource group, state   fmt/validate/plan
                          approach, reusable      succeeds
                          modules                 

  Application platform    Container Apps, ACR,    Customer, account and
                          FastAPI services        transaction APIs run

  Operational data        PostgreSQL, migrations, APIs persist and
                          synthetic seed data     retrieve records

  Security foundation     Entra ID integration as No credentials
                          appropriate, managed    committed; service
                          identity, Key Vault     access verified

  Event integration       Event Hubs producer and Synthetic transaction
                          consumer                events are published
                                                  and consumed

  Data lake               ADLS Gen2 containers    Consumer lands raw
                          and access              events in storage
                          configuration           

  GenAI foundation        Foundry model           RAG service retrieves
                          availability and Azure  synthetic banking
                          AI Search               policy content

  Agent foundation        LangGraph, MCP tools,   Agent calls only
                          approval step           authorized APIs/tools

  DevSecOps               GitHub Actions, OIDC    Pipeline deploys
                          federation, image build without stored Azure
                          and deployment          client secrets

  Observability           Application Insights /  Key service logs and
                          Azure Monitor           failures are visible
  -----------------------------------------------------------------------

**Important:** do not create Azure resources until the architecture,
regional availability and itemized costs have been explicitly approved.

### Stage B --- 3--4 December: Databricks integration

  -----------------------------------------------------------------------
  Workstream              Main tasks              Exit condition
  ----------------------- ----------------------- -----------------------
  Workspace               Verify PAYG conversion, Workspace created under
                          Databricks trial        the intended trial
                          eligibility, quota and  terms
                          region                  

  Lakehouse               Connect ADLS, configure Tables are queryable
                          Unity Catalog, create   and governed
                          Bronze/Silver/Gold      
                          tables                  

  Streaming               Read landed events or   Events appear in Delta
                          Event Hubs stream using tables
                          the selected supported  
                          connector               

  MLOps                   Engineer features,      Model version
                          train fraud model,      registered and
                          track with MLflow and   reproducible
                          register model          

  Inference               Deploy supported        Transaction workflow
                          serving endpoint or use can obtain a fraud
                          FastAPI inference       score

  Integration             Connect fraud score and End-to-end scenario
                          lakehouse outputs to    works
                          application/agent flow  
  -----------------------------------------------------------------------

If the Databricks trial is unavailable or quota is insufficient, do not
assume free DBUs. Pause and obtain explicit cost approval or use a
local/non-billable development fallback.

## 3. Seven-day work allocation

The schedule is an execution target, not a guarantee. Prioritize
dependencies and a vertical slice.

1.  **Day 1:** repository, Terraform foundation, PostgreSQL and
    application skeleton.
2.  **Day 2:** customer/account/transaction APIs, containers and
    identity.
3.  **Day 3:** Event Hubs, consumer and ADLS landing.
4.  **Day 4:** Foundry, Azure AI Search, RAG and synthetic policy
    corpus.
5.  **Day 5:** LangGraph, MCP tools, human approval and CI/CD.
6.  **Day 6:** Databricks workspace, Unity Catalog, Delta pipelines and
    fraud model.
7.  **Day 7:** end-to-end integration, issue correction, evidence
    capture and teardown.

Actual calendar allocation follows the subscription constraint: all
non-Databricks Azure deployment is targeted before 2 December;
Databricks is deferred until after subscription conversion and trial
eligibility verification.

## 4. Minimum end-to-end demonstration

Use a synthetic transaction:

1.  Submit a transfer through the transaction API.
2.  Validate request and business rules; persist operational state in
    PostgreSQL.
3.  Publish a transaction event to Event Hubs.
4.  Land the event in ADLS Gen2.
5.  Process the event into governed Bronze, Silver and Gold Delta
    tables.
6.  Generate features and obtain a fraud score from the registered
    model.
7.  Apply explicit business rules to determine whether review is
    required.
8.  Invoke a LangGraph fraud investigation workflow.
9.  Retrieve policy evidence from Azure AI Search and call allowlisted
    MCP tools backed by authorized APIs.
10. Require human approval for sensitive actions and record the outcome.

The payment API must not wait for Spark micro-batch completion. The
analytical and fraud investigation paths are asynchronous, with explicit
transaction states and reconciliation.

## 5. Minimum implementation controls

-   Synthetic data only.
-   No secrets in Git.
-   Idempotency key or event identifier for transaction/event handling.
-   Input validation and explicit API authorization.
-   Bounded retries and basic failure logging.
-   Model score is decision support, not sole authorization for payment
    actions.
-   Allowlisted MCP tools with server-side authorization and argument
    validation.
-   Human approval for sensitive or irreversible actions.
-   Databricks compute auto-termination.
-   Explicit resource inventory and teardown owner.

## 6. Final one-day validation and teardown

Validation: - Verify API-to-PostgreSQL flow. - Verify Event Hubs
publication and consumption. - Verify ADLS landing and Delta
transformations. - Verify Unity Catalog access controls. - Verify model
registration and inference. - Verify RAG retrieval and
citations/evidence. - Verify agent tool selection, authorization and
approval. - Verify GitHub Actions deployment path. - Capture a small set
of screenshots and logs for portfolio evidence.

Teardown: 1. Stop producers, consumers, jobs and application traffic. 2.
Preserve source code, Terraform state, selected synthetic datasets and
model artifacts. 3. Terminate Databricks compute and SQL warehouses. 4.
Destroy unneeded billable Azure services using Terraform and explicit
cleanup for unmanaged resources. 5. Check retained storage, backups,
logs, images, networking and search capacity. 6. Confirm no unwanted
resources remain and inspect Cost Management.

## 7. Definition of done

The project is complete when the minimum end-to-end synthetic banking
scenario works across application, event, lakehouse, ML and governed
agent paths, and the deployed resources can be safely dismantled without
losing the reusable source code and infrastructure definitions.
