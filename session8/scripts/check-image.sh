#!/usr/bin/env bash
# Requires Python test dependencies, Docker and curl. All requests are local.
set -euo pipefail
cd "$(dirname "$0")/../.."
version=${1:-}
[[ $version =~ ^v[1-3]$ ]] || { echo "Usage: check-image.sh v1|v2|v3" >&2; exit 2; }
revision=$(git rev-parse HEAD)
if [[ -n $(git status --porcelain --untracked-files=all -- session8/app session8/scripts .github/workflows/session8.yml) ]]; then
  revision="working-tree-${revision:0:12}"
fi
image="session8-sms:$version-$revision"
# Serialize bundle staging through docker build within one instructor checkout.
exec 9<session8/app
flock -x 9
python3 session8/scripts/approve.py "$version"
python3 -m pytest -q session8/app
docker build --platform linux/amd64 --build-arg SOURCE_REVISION="$revision" -t "$image" session8/app
flock -u 9
container=$(docker run -d --platform linux/amd64 -p 127.0.0.1::8000 "$image")
trap 'docker rm -f "$container" >/dev/null' EXIT
url="http://$(docker port "$container" 8000/tcp)"
curl --fail --silent --show-error --retry 20 --retry-delay 1 --retry-all-errors --max-time 4 "$url/health" >/dev/null
python3 session8/scripts/smoke.py "$url" --version "$version" --source-revision "$revision"
printf 'Checked image %s\n' "$image"
