#!/usr/bin/env bash
# Read an already deployed Session 8 service. Run after the approved API smoke.
set -euo pipefail
session=$(cd "$(dirname "$0")/.." && pwd)
boot() { terraform -chdir="$session/terraform/bootstrap" output -raw "$1"; }
service_output() { terraform -chdir="$session/terraform/service" output -raw "$1"; }

region=$(boot aws_region)
expected_account=$(boot aws_account_id)
export AWS_PAGER=""
read_aws() { aws --region "$region" "$@"; }
actual_account=$(read_aws sts get-caller-identity --query Account --output text)
if [[ "$actual_account" != "$expected_account" ]]; then
    echo "Select the AWS profile for the bootstrap account." >&2
    exit 1
fi
cluster=$(service_output cluster)
service=$(service_output service)
group=$(service_output target_group_arn)
alarm=$(service_output alarm_name)
logs=$(service_output log_group)
read_aws ecs describe-services --cluster "$cluster" --services "$service" \
    --query 'services[].{Desired:desiredCount,Running:runningCount,Pending:pendingCount,Deployments:deployments[].{Status:rolloutState,Task:taskDefinition}}'
read_aws elbv2 describe-target-health --target-group-arn "$group" \
    --query 'TargetHealthDescriptions[].{Port:Target.Port,Health:TargetHealth.State,Reason:TargetHealth.Reason}'
read_aws cloudwatch describe-alarms --alarm-names "$alarm" \
    --query 'MetricAlarms[].{Alarm:AlarmName,State:StateValue,Signal:MetricName,Threshold:Threshold}'
# Keep this scoped to the classroom group. The application logs safe route summaries.
read_aws logs tail "$logs" --since 10m --format short
