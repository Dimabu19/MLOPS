# The instructor runs both roots from one checkout, using Terraform's default
# local backend/workspace. Only bootstrap owns the artifact bucket and ECR.
data "terraform_remote_state" "bootstrap" {
  backend = "local"
  config  = { path = "${path.module}/../bootstrap/terraform.tfstate" }
}
locals {
  foundation = data.terraform_remote_state.bootstrap.outputs
  project    = local.foundation.project
  region     = local.foundation.aws_region
}
provider "aws" {
  region              = local.region
  allowed_account_ids = [local.foundation.aws_account_id]
  default_tags {
    tags = { Project = local.project, Course = "MLOps", Session = "8" }
  }
}
variable "instructor_cidr" {
  description = "Public IPv4 address of the instructor's egress, with a /32 prefix."
  type        = string
  validation {
    condition     = can(cidrnetmask(var.instructor_cidr)) && endswith(var.instructor_cidr, "/32")
    error_message = "Enter a single instructor IPv4 CIDR with /32."
  }
}
variable "image_digest" {
  description = "Published ECR digest selected for this release or rollback."
  type        = string
  validation {
    condition     = can(regex("^sha256:[0-9a-f]{64}$", var.image_digest))
    error_message = "Select an ECR sha256 image digest."
  }
}
# Fail during plan if the selected digest does not exist in this exact ECR.
data "aws_ecr_image" "approved" {
  registry_id     = local.foundation.aws_account_id
  repository_name = local.foundation.repository_name
  image_digest    = var.image_digest
}
