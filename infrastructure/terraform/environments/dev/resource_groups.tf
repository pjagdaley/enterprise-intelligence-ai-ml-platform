resource "azurerm_resource_group" "platform" {
  for_each = local.resource_groups

  name     = each.value
  location = var.location
  tags     = local.common_tags
}