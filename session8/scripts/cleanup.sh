#!/usr/bin/env bash
# DESTRUCTIVE: one classroom, after explicit approval, using its original states.
set -euo pipefail
cd "$(dirname "$0")/../.."
# shellcheck source=session8/scripts/cloud-common.sh
source session8/scripts/cloud-common.sh
exec 9<session8/terraform/service
flock -nx 9 || { echo 'Another rollout or cleanup is in progress.' >&2; exit 1; }
account=$(foundation_output aws_account_id)
region=$(foundation_output aws_region)
project=$(foundation_output project)
export AWS_REGION="$region"
check_account "$account"
bucket=$(foundation_output bucket_name)
repository=$(foundation_output repository_name)
printf 'Destroy %s in %s/%s. Purges ALL versions and delete markers in %s, ALL images in %s and the service/logs/network.\n' "$project" "$account" "$region" "$bucket" "$repository"
read -r -p "Type the project name to proceed to destroy plans: " answer
[[ $answer == "$project" ]] || exit 1
for stage in service bootstrap; do
  root="session8/terraform/$stage"
  if [[ $stage == service && ! -s $root/terraform.tfstate ]]; then
    # A missing state can mean a lost state file. Refuse if a live service cluster exists.
    remaining=$(aws ecs describe-clusters --clusters "$project" --query "clusters[?status=='ACTIVE'].clusterName" --output text)
    [[ -z $remaining ]] || { echo 'Found the cluster; recover its service state before cleanup.' >&2; exit 1; }
    # A failed creation can leave a VPC, logs or ALB before ECS exists.
    tagged=$(aws resourcegroupstaggingapi get-resources --tag-filters "Key=Project,Values=$project" 'Key=Session,Values=8' \
      --resource-type-filters ec2:vpc elasticloadbalancing:loadbalancer logs:log-group \
      --query 'ResourceTagMappingList[].ResourceARN' --output text)
    [[ -z $tagged ]] || { printf 'Service state missing; recover it and inspect these resources: %s\n' "$tagged" >&2; exit 1; }
    echo 'No active classroom cluster or tagged service VPC, ALB or log group found. Verify the account inventory for partial infrastructure before approving bootstrap destruction.'
    continue
  fi
  terraform -chdir="$root" init -input=false -lockfile=readonly
  # Terraform prints the destroy plan; instructor must enter yes for each stage.
  terraform -chdir="$root" destroy
done
