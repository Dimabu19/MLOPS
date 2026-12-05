# Terraform mock provider; these runs never create an AWS client or write to AWS.
mock_provider "aws" {
  override_during = plan
  mock_resource "aws_ecr_repository" {
    defaults = { arn = "arn:aws:ecr:us-east-1:123456789012:repository/mlops-s8/sms" }
  }
  mock_data "aws_iam_openid_connect_provider" {
    defaults = { arn = "arn:aws:iam::123456789012:oidc-provider/token.actions.githubusercontent.com" }
  }
}
variables {
  aws_account_id = "123456789012"
  aws_region     = "us-east-1"
}
run "storage_only" {
  command = plan
  assert {
    condition = (
      aws_s3_bucket_versioning.artifacts.versioning_configuration[0].status == "Enabled" &&
      aws_s3_bucket_public_access_block.artifacts.block_public_acls &&
      aws_s3_bucket_public_access_block.artifacts.block_public_policy &&
      aws_s3_bucket_public_access_block.artifacts.ignore_public_acls &&
      aws_s3_bucket_public_access_block.artifacts.restrict_public_buckets &&
      aws_s3_bucket.artifacts.force_destroy &&
      aws_ecr_repository.sms.force_delete &&
      aws_ecr_repository.sms.image_tag_mutability == "IMMUTABLE" &&
      length(aws_iam_role.publisher) == 0
    )
    error_message = "Review storage privacy, version retention/teardown and bootstrap-only identity."
  }
}
run "scoped_ci_role" {
  command = plan
  variables { github_oidc_subject = "repo:example@123/sms@456:ref:refs/heads/main" }
  assert {
    condition = (
      jsondecode(aws_iam_role.publisher[0].assume_role_policy).Statement[0].Condition.StringEquals["token.actions.githubusercontent.com:sub"] == var.github_oidc_subject &&
      jsondecode(aws_iam_role.publisher[0].assume_role_policy).Statement[0].Condition.StringEquals["token.actions.githubusercontent.com:aud"] == "sts.amazonaws.com" &&
      jsondecode(aws_iam_role_policy.publish[0].policy).Statement[1].Resource == aws_ecr_repository.sms.arn &&
      alltrue([for action in flatten(jsondecode(aws_iam_role_policy.publish[0].policy).Statement[*].Action) : startswith(action, "ecr:")])
    )
    error_message = "Require exact OIDC audience/subject and ECR-only publication."
  }
}
run "reject_wildcard_subject" {
  command = plan
  variables { github_oidc_subject = "repo:example/*:ref:refs/heads/main" }
  expect_failures = [var.github_oidc_subject]
}
