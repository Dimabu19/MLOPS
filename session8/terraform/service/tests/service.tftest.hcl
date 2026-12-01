mock_provider "aws" {
  override_during = plan
  mock_data "aws_availability_zones" {
    defaults = { names = ["us-east-1a", "us-east-1b"] }
  }
  mock_resource "aws_security_group" {
    defaults = { id = "sg-0123456789abcdef0" }
  }
  mock_resource "aws_iam_role" {
    defaults = { arn = "arn:aws:iam::123456789012:role/mock" }
  }
  mock_resource "aws_cloudwatch_log_group" {
    defaults = { arn = "arn:aws:logs:us-east-1:123456789012:log-group:/ecs/mlops-s8/sms" }
  }
  mock_resource "aws_lb" {
    defaults = { arn = "arn:aws:elasticloadbalancing:us-east-1:123456789012:loadbalancer/app/test/1234567890abcdef" }
  }
  mock_resource "aws_lb_target_group" {
    defaults = { arn = "arn:aws:elasticloadbalancing:us-east-1:123456789012:targetgroup/test/1234567890abcdef" }
  }
}
override_data {
  target          = data.terraform_remote_state.bootstrap
  override_during = plan
  values = {
    outputs = {
      project         = "mlops-s8", aws_region = "us-east-1", aws_account_id = "123456789012"
      repository_name = "mlops-s8/sms", repository_url = "123456789012.dkr.ecr.us-east-1.amazonaws.com/mlops-s8/sms"
      repository_arn  = "arn:aws:ecr:us-east-1:123456789012:repository/mlops-s8/sms"
    }
  }
}
variables {
  instructor_cidr = "203.0.113.42/32"
  image_digest    = "sha256:aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"
}
run "classroom_route" {
  command = plan
  assert {
    condition = (
      length(distinct(aws_subnet.public[*].availability_zone)) == 2 &&
      aws_lb_target_group.api.target_type == "ip" && aws_lb_target_group.api.health_check[0].path == "/health" &&
      aws_vpc_security_group_ingress_rule.instructor.cidr_ipv4 == var.instructor_cidr &&
      aws_vpc_security_group_ingress_rule.from_alb.referenced_security_group_id == aws_security_group.alb.id &&
      aws_vpc_security_group_ingress_rule.from_alb.from_port == 8000 &&
      aws_ecs_service.api.network_configuration[0].assign_public_ip && aws_ecs_service.api.desired_count == 1
    )
    error_message = "Review the ALB-to-task path and one-task capacity."
  }
  assert {
    condition = (
      jsondecode(aws_ecs_task_definition.api.container_definitions)[0].image == "${local.foundation.repository_url}@${var.image_digest}" &&
      aws_ecs_task_definition.api.network_mode == "awsvpc" &&
      aws_cloudwatch_log_group.api.retention_in_days == 7 &&
      aws_cloudwatch_metric_alarm.target_errors.metric_name == "HTTPCode_Target_5XX_Count" &&
      aws_iam_role.task.name != aws_iam_role.execution.name &&
      !strcontains(aws_iam_role_policy.execution.policy, "s3:")
    )
    error_message = "Review release identity, role separation and operational telemetry."
  }
}
run "earlier_digest_for_rollback" {
  command = plan
  variables { image_digest = "sha256:bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb" }
  assert {
    condition     = endswith(jsondecode(aws_ecs_task_definition.api.container_definitions)[0].image, "@${var.image_digest}")
    error_message = "A second digest must select different bytes in the same repository."
  }
}
run "reject_open_ingress" {
  command = plan
  variables { instructor_cidr = "0.0.0.0/0" }
  expect_failures = [var.instructor_cidr]
}
run "reject_mutable_image" {
  command = plan
  variables { image_digest = "latest" }
  expect_failures = [var.image_digest]
}
