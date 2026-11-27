variable "name" {
  description = "Name of the Key Vault private endpoint"
  type        = string
}

variable "location" {
  description = "Azure region"
  type        = string
}

variable "resource_group_name" {
  description = "Resource group for the private endpoint"
  type        = string
}

variable "subnet_id" {
  description = "ID of the private endpoint subnet"
  type        = string
}

variable "key_vault_id" {
  description = "Resource ID of the Key Vault"
  type        = string
}

variable "virtual_network_id" {
  description = "ID of the VNet linked to private DNS"
  type        = string
}

variable "tags" {
  description = "Common resource tags"
  type        = map(string)
}