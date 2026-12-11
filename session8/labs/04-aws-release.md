# Lab 4 · Trace an AWS deployment

Follow one release from source revision to inference. Use the [architecture diagram](../references/architecture.svg), the [bootstrap configuration](../terraform/bootstrap/) and the [service configuration](../terraform/service/).

1. Locate the dataset and approved model in the S3 release flow. Match the model checksum, the S3 object `VersionId` and the ECR image digest to the object each identifies.
2. Open the [Session 8 GitHub Actions workflow](../../.github/workflows/session8.yml) and the [saved run records](../evidence/prior-ci.json) from the earlier CI lab. Identify which step prevents a failed release from reaching a build. Explain how an OIDC role scopes publication to one ECR repository.
3. Trace a request from the application load balancer to an ECS task on Fargate. Find the target group health check and the CloudWatch log group. Explain which signal you would use for an unhealthy service and how `/version` would confirm a rollback.

### Test the configuration locally

Use Terraform 1.11 or later in the 1.x series for the plan-time mocks. Terraform downloads the pinned AWS provider during initialization. The mock tests run without AWS credentials. [Terraform 1.11 release notes](https://github.com/hashicorp/terraform/releases/tag/v1.11.0)

```bash
for root in session8/terraform/bootstrap session8/terraform/service; do
  terraform -chdir="$root" init -backend=false -lockfile=readonly
  terraform -chdir="$root" validate
  terraform -chdir="$root" test
done
```

With `jq` installed, run the release script tests against local command fixtures.

```bash
python3 session8/scripts/test_cloud_workflow.py
```

### Optional deployment in a dedicated AWS account

Use a committed Git checkout and a dedicated lab account where you have permission to deploy and remove these resources. The commands require AWS CLI v2, Terraform, Docker, `jq`, `curl` and the Python environment from the [setup guide](../README.md#local-setup). Check the cost of the chosen Region and use synthetic requests. The lab endpoint uses HTTP and restricts ingress to the configured public `/32`.

1. Select your AWS profile. Copy `terraform.tfvars.example` to `terraform.tfvars` in both Terraform roots. Set the account ID, Region, a unique project name and your public `/32`. Keep both local state files in the default workspace through cleanup.

   ```bash
   boot=session8/terraform/bootstrap
   svc=session8/terraform/service
   aws sts get-caller-identity --query Account --output text
   terraform -chdir="$boot" init -lockfile=readonly
   terraform -chdir="$boot" plan
   terraform -chdir="$boot" apply
   export AWS_REGION="$(terraform -chdir="$boot" output -raw aws_region)"
   ```

2. After first enabling S3 Versioning, allow 15 minutes before uploading. Archive the approved bundles and retain the output receipts. Publish the two container images and copy their `sha256:…` digests into `v1_digest` and `v2_digest` in the current shell.

   ```bash
   mkdir -p session8/.work
   bash session8/scripts/archive-artifacts.sh v1 > session8/.work/archive-v1.json
   bash session8/scripts/archive-artifacts.sh v2 > session8/.work/archive-v2.json
   bash session8/scripts/publish-image.sh v1
   bash session8/scripts/publish-image.sh v2
   ```

3. Deploy v1, switch to v2, then return to v1. At each rollout, review the Terraform plan before entering `deploy`. Verify the release, observe the health and logs and compare the first and final model checksums.

   ```bash
   revision=$(git rev-parse HEAD)
   bash session8/scripts/rollout.sh "$v1_digest"
   api=$(terraform -chdir="$svc" output -raw api_url)
   python3 session8/scripts/smoke.py "$api" --version v1 --source-revision "$revision"
   bash session8/scripts/observe.sh
   bash session8/scripts/rollout.sh "$v2_digest"
   python3 session8/scripts/smoke.py "$api" --version v2 --source-revision "$revision"
   bash session8/scripts/rollout.sh "$v1_digest"
   python3 session8/scripts/smoke.py "$api" --version v1 --source-revision "$revision"
   ```

4. When finished, use the two original state files to remove the dedicated lab resources. The script destroys the service before the storage and removes the lab’s S3 object versions and ECR images. Review each destroy plan and verify the lab resources are gone from the account.

   ```bash
   bash session8/scripts/cleanup.sh
   ```
