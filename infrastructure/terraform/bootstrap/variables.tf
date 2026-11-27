variable "subscription_id" {
  description = "Azure subscription ID"
  type        = string
}

variable "location" {
  description = "Azure deployment region"
  type        = string
  default     = "centralus"
}

variable "resource_group_name" {
  description = "Resource group for Terraform state infrastructure"
  type        = string
  default     = "rg-ei-tfstate-centralus"
}

variable "storage_account_name" {
  description = "Globally unique Terraform state storage account name"
  type        = string
}

variable "container_name" {
  description = "Blob container for Terraform state"
  type        = string
  default     = "tfstate"
}

variable "tags" {
  description = "Tags for bootstrap resources"
  type        = map(string)

  default = {
    project    = "Enterprise Intelligence AI ML Platform"
    purpose    = "Terraform Remote State"
    managed_by = "Terraform"
  }
}