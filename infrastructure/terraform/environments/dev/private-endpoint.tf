module "key_vault_private_endpoint" {
  source = "../../modules/key-vault-private-endpoint"

  name                = "pe-kv-ei-dev-centralus"
  location            = local.location
  resource_group_name = azurerm_resource_group.platform["core"].name

  subnet_id = module.network.subnet_ids["snet-private-endpoints"]

  key_vault_id       = module.key_vault.key_vault_id
  virtual_network_id = module.network.vnet_id

  tags = local.common_tags
}