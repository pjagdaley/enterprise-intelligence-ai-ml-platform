# Enterprise Intelligence & AI/ML Platform

## Azure Infrastructure and Cost Plan

**Version:** 0.1 --- Planning estimate\
**Date:** 25 November 2026\
**Target region:** Central US (`centralus`), subject to validation\
**Status:** No resources approved for provisioning yet

## 1. Deployment strategy

The project will use a new, isolated Azure resource group and Terraform
state. Existing Azure lab resources must not be reused, modified or
deleted.

The intended schedule is:

-   **Before 2 December 2026:** deploy and validate non-Databricks Azure
    components while the Azure Free Trial is active, subject to
    available credit, service eligibility and explicit cost approval.
-   **After subscription conversion:** convert to Pay-As-You-Go and
    verify eligibility for the Azure Databricks 14-day Premium trial.
-   **3--4 December:** deploy and integrate Databricks, if trial
    eligibility and service quotas are confirmed.
-   **Following one day:** execute integrated validation and dismantle
    resources that are no longer required.

The Databricks trial is not assumed to cover underlying Azure
infrastructure charges. Trial eligibility, terms and remaining credits
must be checked in the Azure portal at the time of deployment.

## 2. Proposed resource inventory

  -----------------------------------------------------------------------------
  Resource          Purpose           Deployment         Cost behaviour /
                                      approach           control
  ----------------- ----------------- ------------------ ----------------------
  Resource group    Isolate project   New                No direct resource
                    resources         project-specific   charge
                                      group              

  Azure Container   Host FastAPI      Consumption where  Scale-to-zero where
  Apps environment  services          suitable           supported; validate
  and apps                                               minimum replicas and
                                                         networking

  Azure Container   Store container   Basic or suitable  Registry storage and
  Registry          images            low tier           operations may incur
                                                         charges

  Azure Database    Operational       Smallest suitable  Compute and storage
  for PostgreSQL    database          supported SKU      charges; stop/delete
  Flexible Server                                        behaviour and backup
                                                         retention must be
                                                         checked

  Storage account   Lake and          Standard storage,  Storage, transactions
  with ADLS Gen2    artifacts         appropriate        and data retrieval
                                      redundancy         charges

  Event Hubs        Transaction event Standard tier if   Provisioned
  namespace         ingestion         required           throughput/capacity
                                                         may continue billing

  Key Vault         Secrets and keys  Standard           Operations and premium
                                                         features may affect
                                                         cost

  Microsoft Foundry LLM inference     Select an          Token or
  model deployment                    available low-cost provisioned-capacity
                                      model/deployment   billing depends on
                                                         deployment type

  Azure AI Search   RAG retrieval     Smallest suitable  Provisioned search
                                      supported tier     capacity can continue
                                                         billing while service
                                                         exists

  Application       Telemetry         Minimal ingestion  Ingestion and
  Insights / Log                      and retention      retention can drive
  Analytics                                              costs

  Azure Databricks  Spark, Delta,     Create after       DBUs and underlying
  workspace         Unity Catalog and subscription       compute may be
                    MLflow            transition and     separate; terminate
                                      eligibility check  compute after use

  Supporting        VNet, private     Minimum required   Private endpoints, NAT
  networking        endpoints, DNS if topology           and related components
                    required                             can incur ongoing
                                                         charges
  -----------------------------------------------------------------------------

## 3. Cost estimation method

Do not treat an early planning range as a quote. Exact cost depends on
selected SKU, region, usage, capacity, storage, redundancy, network
topology, model deployment type and trial credits.

Before provisioning, calculate each resource using the Azure Pricing
Calculator and verify the SKU in Central US. Record: - Resource SKU and
region - Estimated hourly and monthly rate - Expected hours deployed -
Expected storage and data volume - Trial-credit applicability - Deletion
and residual-charge behaviour

Use this formula for short-lived resources:

`Estimated cost = hourly or usage rate × expected usage + storage + network + ancillary charges`

For capacity-based services that remain billable while idle, include the
full period from creation until deletion.

## 4. Cost controls

-   Set Azure Cost Management budgets and alerts before deployment where
    supported.
-   Check remaining Free Trial credit and spending limits.
-   Do not deploy a service until its SKU and regional availability are
    checked.
-   Use Container Apps scale-to-zero where feasible.
-   Terminate Databricks compute and SQL warehouses when not in use.
-   Avoid GPU compute and premium networking unless required.
-   Limit Log Analytics ingestion and retention.
-   Use small synthetic datasets and bounded test workloads.
-   Avoid leaving Azure AI Search or Event Hubs provisioned after
    testing if not needed.
-   Keep a resource inventory with owner, purpose, creation date and
    teardown action.
-   Run Terraform destroy only after preserving required code, state and
    artifacts and confirming dependencies.

## 5. Teardown checklist

Before teardown: 1. Stop traffic and scheduled jobs. 2. Export or
preserve required synthetic datasets, model artifacts and logs. 3.
Confirm Terraform state is current and backed up securely. 4. Identify
resources not managed by the Terraform state. 5. Check for retained
backups, storage, logs, container images, snapshots and private
networking resources. 6. Destroy resources in dependency-safe order. 7.
Verify the resource group and subscription cost view for remaining
billable resources.

Do not delete the Terraform state before the infrastructure has been
reconciled and teardown is verified.

## 6. Approval gate

No Azure resources are to be created until the user explicitly
approves: - The final resource inventory and architecture - Central US
availability and quota checks - Exact SKU choices - The itemized
short-duration cost estimate - The planned teardown procedure

**Budget ceiling:** to be confirmed by the user after itemized pricing
validation. Earlier planning ranges are indicative only and are not an
approved spend limit.
