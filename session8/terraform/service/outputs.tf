output "api_url" { value = "http://${aws_lb.api.dns_name}" }
output "cluster" { value = aws_ecs_cluster.class.name }
output "service" { value = aws_ecs_service.api.name }
output "task_definition" { value = aws_ecs_task_definition.api.arn }
output "image_digest" { value = var.image_digest }
output "log_group" { value = aws_cloudwatch_log_group.api.name }
output "target_group_arn" { value = aws_lb_target_group.api.arn }
output "alarm_name" { value = aws_cloudwatch_metric_alarm.target_errors.alarm_name }
