locals {
  project_name = var.project_name
  environment  = var.environment
  location     = var.location

  resource_prefix = "${local.project_name}-${local.environment}"

  common_tags = merge(
    var.common_tags,
    {
      deployment_region = local.location
    }
  )
  resource_groups = {
    core = "rg-ei-dev-core-centralus"
    data = "rg-ei-dev-data-centralus"
    ai   = "rg-ei-dev-ai-centralus"
    ops  = "rg-ei-dev-ops-centralus"
  }
}