output "private_endpoint_id" {
  description = "ID of the Key Vault private endpoint"
  value       = azurerm_private_endpoint.key_vault.id
}

output "private_dns_zone_id" {
  description = "ID of the Key Vault private DNS zone"
  value       = azurerm_private_dns_zone.key_vault.id
}

output "private_ip_address" {
  description = "Private IP allocated to the endpoint"
  value       = azurerm_private_endpoint.key_vault.private_service_connection[0].private_ip_address
}