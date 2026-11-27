output "project_name" {
  description = "Project identifier"
  value       = local.project_name
}

output "environment" {
  description = "Deployment environment"
  value       = local.environment
}

output "deployment_region" {
  description = "Azure deployment region"
  value       = local.location
}

output "resource_prefix" {
  description = "Standard resource naming prefix"
  value       = local.resource_prefix
}

output "resource_group_names" {
  description = "Azure resource group names"
  value = {
    for key, rg in azurerm_resource_group.platform :
    key => rg.name
  }
}

// Managed Identity outputs
output "identity_id" {
  description = "Managed Identity Azure resource ID"
  value       = module.application_identity.identity_id
}

output "client_id" {
  description = "Managed Identity client ID"
  value       = module.application_identity.client_id
}

output "principal_id" {
  description = "Managed Identity Entra service principal ID"
  value       = module.application_identity.principal_id
}
