
data "azurerm_client_config" "current" {}

module "key_vault" {
  source = "../../modules/key-vault"

  key_vault_name      = var.key_vault_name
  location            = local.location
  resource_group_name = azurerm_resource_group.platform["core"].name
  tenant_id           = data.azurerm_client_config.current.tenant_id
  tags                = local.common_tags
}

module "application_identity" {
  source = "../../modules/managed-identity"

  identity_name       = "id-ei-dev-app-centralus"
  location            = local.location
  resource_group_name = azurerm_resource_group.platform["core"].name
  tags                = local.common_tags
}
