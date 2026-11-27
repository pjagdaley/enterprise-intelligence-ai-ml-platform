
resource "azurerm_role_assignment" "application_key_vault_secrets" {
  scope                = module.key_vault.key_vault_id
  role_definition_name = "Key Vault Secrets User"
  principal_id         = module.application_identity.principal_id
}
