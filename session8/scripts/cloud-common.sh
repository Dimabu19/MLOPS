#!/usr/bin/env bash
# Sourced by scripts running from the MLOPS root.
foundation_output() { terraform -chdir=session8/terraform/bootstrap output -raw "$1"; }
check_release() {
  [[ ${1:-} =~ ^v[1-3]$ ]] || { echo 'Select v1, v2 or v3.' >&2; return 2; }
}
require_committed_source() {
  local status
  status=$(git status --porcelain --untracked-files=all -- \
    session8/app session8/scripts session8/references/sms/SMSSpamCollection \
    session8/references/training .github/workflows/session8.yml) || return 1
  if [[ -n $status ]]; then
    echo 'Commit the Session 8 release inputs before archiving or publishing a tagged Git revision.' >&2
    return 1
  fi
}
check_account() {
  local actual
  actual=$(aws sts get-caller-identity --query Account --output text) || return 1
  [[ $actual == "$1" ]] || { echo "Expected account $1, received $actual. Check AWS_PROFILE." >&2; return 1; }
}
