#!/usr/bin/env bash
# Cloud write: run only with approval to publish to the classroom ECR.
set -euo pipefail
cd "$(dirname "$0")/../.."
# shellcheck source=session8/scripts/cloud-common.sh
source session8/scripts/cloud-common.sh
version=${1:-}
check_release "$version"
require_committed_source
revision=$(git rev-parse HEAD)
tag="$version-$revision"
# CI supplies these two non-secret values. Local CLI reads bootstrap state.
region=${AWS_REGION:-$(foundation_output aws_region)}
repository_url=${ECR_REPOSITORY_URL:-$(foundation_output repository_url)}
[[ $repository_url =~ ^([0-9]{12})\.dkr\.ecr\.([a-z0-9-]+)\.amazonaws\.com/(.+)$ ]] || { echo 'Invalid commercial ECR repository URL.' >&2; exit 1; }
account=${BASH_REMATCH[1]}
[[ ${BASH_REMATCH[2]} == "$region" ]] || { echo 'ECR region mismatch.' >&2; exit 1; }
repository=${repository_url#*/}
export AWS_REGION="$region"
check_account "$account"
digest_for_tag() {
  aws ecr batch-get-image --registry-id "$account" --repository-name "$repository" --image-ids "imageTag=$tag" --output json |
    jq -er 'if (.images | length) == 1 then .images[0].imageId.imageDigest elif .failures[0].failureCode == "ImageNotFound" then "missing" else error("Unexpected ECR response") end'
}
digest=$(digest_for_tag)
if [[ $digest == missing ]]; then
  bash session8/scripts/check-image.sh "$version"
  require_committed_source
  registry=${repository_url%%/*}
  docker_config=$(mktemp -d)
  trap 'rm -rf -- "$docker_config"' EXIT
  aws ecr get-login-password --region "$region" | docker --config "$docker_config" login --username AWS --password-stdin "$registry"
  docker tag "session8-sms:$tag" "$repository_url:$tag"
  # An overlapping publication may have already populated this immutable tag.
  if ! docker --config "$docker_config" push "$repository_url:$tag"; then
    echo 'Push did not finish; checking immutable tag before returning.' >&2
  fi
  digest=$(digest_for_tag)
fi
[[ $digest =~ ^sha256:[0-9a-f]{64}$ ]] || { echo 'No published digest found.' >&2; exit 1; }
printf 'Release %s\nImage %s@%s\n' "$tag" "$repository_url" "$digest"
if [[ -n ${GITHUB_STEP_SUMMARY:-} ]]; then
  printf 'Published %s:%s at %s.\n' "$repository_url" "$tag" "$digest" >> "$GITHUB_STEP_SUMMARY"
fi
