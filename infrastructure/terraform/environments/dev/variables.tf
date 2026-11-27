variable "project_name" {
  description = "Enterprise platform project name"
  type        = string
  default     = "enterprise-intelligence-ai-ml-platform"
}

variable "environment" {
  description = "Deployment environment"
  type        = string
  default     = "dev"
}

variable "location" {
  description = "Azure deployment region"
  type        = string
  default     = "centralus"
}

variable "common_tags" {
  description = "Common tags applied to Azure resources"
  type        = map(string)

  default = {
    project     = "Enterprise Intelligence AI ML Platform"
    environment = "dev"
    managed_by  = "Terraform"
    purpose     = "Enterprise Banking Reference Implementation"
  }
}

variable "subscription_id" {
  description = "Azure subscription ID"
  type        = string
}

variable "key_vault_name" {
  description = "Globally unique Azure Key Vault name"
  type        = string
}

variable "vnet_name" {
  description = "Development virtual network name"
  type        = string
}

variable "vnet_address_space" {
  description = "Development VNet address space"
  type        = list(string)
}

variable "subnets" {
  description = "Development subnet configuration"
  type = map(object({
    address_prefixes = list(string)

    delegation = optional(object({
      name = string

      service_delegation = object({
        name    = string
        actions = optional(list(string), [])
      })
    }), null)
  }))
}