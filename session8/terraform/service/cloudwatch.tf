resource "aws_cloudwatch_log_group" "api" {
  name              = "/ecs/${local.project}/sms"
  retention_in_days = 7
}
# Alarm state is visible in CloudWatch. There is no notification subscription.
resource "aws_cloudwatch_metric_alarm" "target_errors" {
  alarm_name          = "${local.project}-target-5xx"
  alarm_description   = "At least one API target 5xx in one minute"
  namespace           = "AWS/ApplicationELB"
  metric_name         = "HTTPCode_Target_5XX_Count"
  statistic           = "Sum"
  period              = 60
  evaluation_periods  = 1
  threshold           = 1
  comparison_operator = "GreaterThanOrEqualToThreshold"
  treat_missing_data  = "notBreaching"
  dimensions          = { LoadBalancer = aws_lb.api.arn_suffix, TargetGroup = aws_lb_target_group.api.arn_suffix }
}
