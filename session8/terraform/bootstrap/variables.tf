variable "aws_account_id" {
  description = "Approved 12-digit classroom AWS account."
  type        = string
  validation {
    condition     = can(regex("^[0-9]{12}$", var.aws_account_id))
    error_message = "Enter the approved 12-digit AWS account ID."
  }
}
variable "aws_region" {
  type        = string
  description = "AWS commercial Region used for the entire session."
}
variable "project" {
  type        = string
  default     = "mlops-s8"
  description = "Unique classroom name in this account and Region."
  validation {
    condition     = can(regex("^[a-z][a-z0-9-]{1,16}[a-z0-9]$", var.project))
    error_message = "Use 3–18 lowercase letters, digits or internal hyphens."
  }
}
variable "github_oidc_subject" {
  type        = string
  default     = null
  description = "Exact subject for the authorized repository main branch. Set only with an existing GitHub OIDC provider in this account."
  validation {
    condition     = var.github_oidc_subject == null ? true : can(regex("^repo:[A-Za-z0-9_.-]+(@[0-9]+)?/[A-Za-z0-9_.-]+(@[0-9]+)?:ref:refs/heads/main$", var.github_oidc_subject))
    error_message = "Expected an exact repo:OWNER/REPO:ref:refs/heads/main subject, optionally with immutable @IDs."
  }
}
