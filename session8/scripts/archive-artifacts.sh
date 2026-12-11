#!/usr/bin/env bash
# Cloud write: archive an approved bundle and its checksummed training dataset.
set -euo pipefail
cd "$(dirname "$0")/../.."
# shellcheck source=session8/scripts/cloud-common.sh
source session8/scripts/cloud-common.sh
version=${1:-}
check_release "$version"
dataset=session8/references/sms/SMSSpamCollection
if [[ $version == v3 ]]; then
  dataset=${2:?Usage: archive-artifacts.sh v3 training.csv}
fi
require_committed_source
revision=$(git rev-parse HEAD)
account=$(foundation_output aws_account_id)
region=$(foundation_output aws_region)
export AWS_REGION="$region"
check_account "$account"
bucket=$(foundation_output bucket_name)
bundle="session8/app/approved/$version"
manifest="$bundle/manifest.json"
# approve.py checks the trusted release receipt, model and manifest before staging.
exec 9<session8/app
flock -x 9
python3 session8/scripts/approve.py "$version" >&2
flock -u 9
sha_file() { sha256sum "$1" | cut -d' ' -f1; }
data_sha=$(sha_file "$dataset")
model_sha=$(sha_file "$bundle/model.joblib")
jq -e --arg v "$version" --arg d "$data_sha" --arg m "$model_sha" '.model_version == $v and .dataset_sha256 == $d and .model_sha256 == $m' "$manifest" >/dev/null
status=$(aws s3api get-bucket-versioning --bucket "$bucket" --expected-bucket-owner "$account" --query Status --output text)
[[ $status == Enabled ]] || { echo 'Versioning must be enabled.' >&2; exit 1; }
upload() {
  local path=$1 key=$2 sha version_id
  sha=$(sha_file "$path")
  version_id=$(aws s3api put-object --bucket "$bucket" --expected-bucket-owner "$account" --key "$key" --body "$path" --checksum-algorithm SHA256 --metadata "sha256=$sha" --query VersionId --output text)
  [[ -n $version_id && $version_id != None && $version_id != null ]] || { echo "Missing VersionId for $key" >&2; return 1; }
  jq -nc --arg key "$key" --arg id "$version_id" --arg sha "$sha" '{key:$key, version_id:$id, sha256:$sha}'
}
# Each object is complete in itself. A retry can add new S3 versions. The final
# receipt is written last and binds these exact three versions together.
data_record=$(upload "$dataset" "datasets/$data_sha/$(basename -- "$dataset")")
model_record=$(upload "$bundle/model.joblib" "models/$version/$model_sha/model.joblib")
manifest_record=$(upload "$manifest" "models/$version/$model_sha/manifest.json")
receipt=$(mktemp)
trap 'rm -f -- "$receipt"' EXIT
jq -n --arg version "$version" --arg revision "$revision" --argjson data "$data_record" --argjson model "$model_record" --argjson manifest "$manifest_record" \
  '{model_version:$version,source_revision:$revision,image_tag:($version+"-"+$revision),dataset:$data,model:$model,manifest:$manifest}' > "$receipt"
receipt_record=$(upload "$receipt" "releases/$version/$revision/receipt.json")
jq -n --arg bucket "$bucket" --argjson record "$receipt_record" '{bucket:$bucket,receipt:$record}'
