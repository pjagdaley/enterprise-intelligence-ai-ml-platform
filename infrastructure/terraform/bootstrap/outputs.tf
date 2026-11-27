output "resource_group_name" {
  description = "Terraform state resource group"
  value       = azurerm_resource_group.state.name
}

output "storage_account_name" {
  description = "Terraform state storage account"
  value       = azurerm_storage_account.state.name
}

output "container_name" {
  description = "Terraform state Blob container"
  value       = azurerm_storage_container.state.name
}