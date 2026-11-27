variable "vnet_name" {
  description = "Name of the virtual network"
  type        = string
}

variable "location" {
  description = "Azure deployment region"
  type        = string
}

variable "resource_group_name" {
  description = "Resource group hosting the virtual network"
  type        = string
}

variable "address_space" {
  description = "Virtual network address range"
  type        = list(string)
}

variable "subnets" {
  description = "Subnet configuration"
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

variable "tags" {
  description = "Resource tags"
  type        = map(string)
  default     = {}
}