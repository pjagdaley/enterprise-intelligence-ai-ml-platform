module "network" {
  source = "../../modules/network"

  vnet_name           = var.vnet_name
  location            = local.location
  resource_group_name = azurerm_resource_group.platform["core"].name

  address_space = var.vnet_address_space
  subnets       = var.subnets

  tags = local.common_tags
}