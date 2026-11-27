
output "identity_id" {
  description = "Azure resource ID of the managed identity"
  value       = azurerm_user_assigned_identity.this.id
}

output "client_id" {
  description = "Client ID used by applications to select the identity"
  value       = azurerm_user_assigned_identity.this.client_id
}

output "principal_id" {
  description = "Entra ID service principal object ID used for RBAC"
  value       = azurerm_user_assigned_identity.this.principal_id
}
