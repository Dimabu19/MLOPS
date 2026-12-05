resource "aws_ecs_cluster" "class" {
  name = local.project
}
resource "aws_ecs_task_definition" "api" {
  family                   = "${local.project}-api"
  network_mode             = "awsvpc"
  requires_compatibilities = ["FARGATE"]
  cpu                      = "256"
  memory                   = "512"
  execution_role_arn       = aws_iam_role.execution.arn
  task_role_arn            = aws_iam_role.task.arn
  runtime_platform {
    operating_system_family = "LINUX"
    cpu_architecture        = "X86_64"
  }
  container_definitions = jsonencode([{
    name         = "sms", essential = true
    image        = "${local.foundation.repository_url}@${data.aws_ecr_image.approved.image_digest}"
    portMappings = [{ containerPort = 8000, protocol = "tcp" }]
    logConfiguration = {
      logDriver = "awslogs"
      options = {
        awslogs-group         = aws_cloudwatch_log_group.api.name
        awslogs-region        = local.region
        awslogs-stream-prefix = "sms"
      }
    }
  }])
  lifecycle { create_before_destroy = true }
}
resource "aws_ecs_service" "api" {
  name                               = "${local.project}-api"
  cluster                            = aws_ecs_cluster.class.id
  task_definition                    = aws_ecs_task_definition.api.arn
  launch_type                        = "FARGATE"
  desired_count                      = 1
  deployment_minimum_healthy_percent = 100
  deployment_maximum_percent         = 200
  health_check_grace_period_seconds  = 60
  wait_for_steady_state              = true
  deployment_circuit_breaker {
    enable   = true
    rollback = false # The instructor selects the previous digest in Terraform.
  }
  network_configuration {
    subnets          = aws_subnet.public[*].id
    security_groups  = [aws_security_group.task.id]
    assign_public_ip = true
  }
  load_balancer {
    target_group_arn = aws_lb_target_group.api.arn
    container_name   = "sms"
    container_port   = 8000
  }
  depends_on = [
    aws_lb_listener.api, aws_iam_role_policy.execution, aws_route_table_association.public,
    aws_vpc_security_group_ingress_rule.from_alb, aws_vpc_security_group_egress_rule.task_https,
    aws_vpc_security_group_egress_rule.to_task
  ]
}
