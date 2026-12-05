#!/usr/bin/env bash
# Cloud deployment: only run after approval. Same command rolls back a digest.
set -euo pipefail
cd "$(dirname "$0")/../.."
digest=${1:-}
[[ $digest =~ ^sha256:[0-9a-f]{64}$ ]] || { echo 'Usage: rollout.sh sha256:<64 hex digits>' >&2; exit 2; }
root=session8/terraform/service
# Protect desired release, saved plan and state from competing classroom runs.
exec 9<"$root"
flock -nx 9 || { echo 'Another rollout or cleanup is in progress.' >&2; exit 1; }
umask 077
temporary=$(mktemp -d)
trap 'rm -rf -- "$temporary"' EXIT
terraform -chdir="$root" init -input=false -lockfile=readonly
terraform -chdir="$root" plan -input=false -var="image_digest=$digest" -out="$temporary/service.tfplan"
read -r -p "Apply this exact service plan for $digest? Type deploy: " answer
[[ $answer == deploy ]] || { echo 'Stopped before apply.'; exit 1; }
# Keep the requested digest for future local plan/destroy, including if apply is interrupted.
record=$(mktemp "$root/.release.XXXXXX")
jq -n --arg digest "$digest" '{image_digest:$digest}' > "$record"
mv -- "$record" "$root/release.auto.tfvars.json"
terraform -chdir="$root" apply "$temporary/service.tfplan"
terraform -chdir="$root" output -raw api_url
printf '\n'
