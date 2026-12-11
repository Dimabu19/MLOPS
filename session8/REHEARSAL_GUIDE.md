# Session 8 rehearsal guide

Start with an empty Session 8 lab in AWS. Put the workflow, release scripts, and approved `v1` and `v2` bundles on GitHub `main` before the demo. Run local commands from the `MLOPS` root with AWS credentials and the lab Python environment active. Use Terraform 1.11 or later in the 1.x series and the default workspace. [Python setup](README.md#local-setup)

## 1. Explain the AWS services

Start with **AWS Basics — Regions and Services** and use **The Complete AWS Architecture** to show how the services connect. IAM gives GitHub and ECS tasks their AWS permissions. S3 holds versioned datasets and model artifacts. ECR holds container images. ECS manages the tasks, Fargate runs them, the load balancer routes requests to FastAPI, and CloudWatch shows logs and metrics. [Lecture](session8.pptx) · [Architecture](references/architecture.svg)

## 2. Create the bootstrap stack

In AWS IAM, check **Identity providers** for `token.actions.githubusercontent.com`. If the account needs the provider, add an **OpenID Connect** provider with URL `https://token.actions.githubusercontent.com` and audience `sts.amazonaws.com`. [GitHub OIDC setup](https://docs.github.com/en/actions/how-tos/secure-your-work/security-harden-deployments/oidc-in-aws#adding-the-identity-provider-to-aws)

```bash
cd /home/dima/git/MLOPS
boot=session8/terraform/bootstrap
svc=session8/terraform/service
aws sts get-caller-identity --query Account --output text
```

In `$boot/terraform.tfvars`, set `aws_account_id`, `aws_region`, and `project`. Set `github_oidc_subject` to the exact subject for the repository's `main` branch. The standard form is `repo:OWNER/REPO:ref:refs/heads/main`. For immutable subjects, use `repo:OWNER@OWNER-ID/REPO@REPO-ID:ref:refs/heads/main`. [Bootstrap variables example](terraform/bootstrap/terraform.tfvars.example) · [GitHub subject formats](https://docs.github.com/en/actions/reference/security/oidc#immutable-subject-claims)

```bash
terraform -chdir="$boot" init -lockfile=readonly
terraform -chdir="$boot" plan
terraform -chdir="$boot" apply
```

Review and confirm the apply. Bootstrap creates S3, ECR, and the GitHub publisher role. Add these values under **GitHub → Settings → Secrets and variables → Actions → Variables**.

| Repository variable | Command |
| --- | --- |
| `S8_AWS_REGION` | `terraform -chdir="$boot" output -raw aws_region` |
| `S8_ECR_URL` | `terraform -chdir="$boot" output -raw repository_url` |
| `S8_PUBLISHER_ROLE` | `terraform -chdir="$boot" output -raw publisher_role_arn` |

## 3. Publish and deploy v1

In **Actions → Session 8 SMS releases → Run workflow**, select branch **main** and release **v1**. The workflow checks the baseline bundles and publishes the selected image to ECR. From the successful **publish** job, save the full digest after `@` on the `Image` line and the commit SHA after `v1-` on the `Release` line. Keep both for rollback. [GitHub workflow](../.github/workflows/session8.yml)

The service stack can now create the VPC, load balancer, and ECS service using the published image. Set `instructor_cidr` in `$svc/terraform.tfvars` to your public IPv4 with `/32` appended. [Service variables example](terraform/service/terraform.tfvars.example)

```bash
curl -4fsS https://checkip.amazonaws.com
```

Create or update `$svc/release.auto.tfvars.json` with the full `v1` digest.

```json
{"image_digest": "sha256:PASTE_V1_DIGEST_HERE"}
```

```bash
terraform -chdir="$svc" init -lockfile=readonly
terraform -chdir="$svc" plan
terraform -chdir="$svc" apply
```

Applying this plan creates 24 resources for the `v1` API, including its VPC and public subnets, Application Load Balancer, ECS cluster and Fargate service, task IAM roles, and a CloudWatch log group and HTTP 5xx alarm.

After ECS is ready, verify the release with the GitHub run's commit SHA.

```bash
api=$(terraform -chdir="$svc" output -raw api_url)
python3 session8/scripts/smoke.py "$api" --version v1 --source-revision "V1_GIT_SHA"
printf '%s/docs\n' "$api"
```

Open Swagger and run **GET `/version`**. Try this synthetic message with **POST `/predict`**. It should return `ham`.

```json
{"message":"Reply YES to claim your reward today."}
```

## 4. Publish and deploy v2

Dispatch the same workflow on **main** with **v2**. Take the digest and Git commit from its **publish** job. Replace `image_digest` in `$svc/release.auto.tfvars.json` with the new digest. Terraform registers a new ECS task definition revision with the image by digest and updates the service to use that revision.

```bash
terraform -chdir="$svc" plan
terraform -chdir="$svc" apply
python3 session8/scripts/smoke.py "$api" --version v2 --source-revision "V2_GIT_SHA"
bash session8/scripts/observe.sh
```

Use the same Swagger URL and message. Show `v2` in **GET `/version`** and `spam` in **POST `/predict`**.

## 5. Roll back to v1

Put the saved `v1` digest back in `$svc/release.auto.tfvars.json`.

```bash
terraform -chdir="$svc" plan
terraform -chdir="$svc" apply
python3 session8/scripts/smoke.py "$api" --version v1 --source-revision "V1_GIT_SHA"
```

In Swagger, verify that the same message returns `ham` again.

If demonstrating the S3 receipts, run these commands from the commit used by the two baseline workflow runs. Start the first uploads at least 15 minutes after bootstrap enabled S3 Versioning. [S3 Versioning guidance](https://docs.aws.amazon.com/AmazonS3/latest/userguide/manage-versioning-examples.html)

```bash
bash session8/scripts/archive-artifacts.sh v1
bash session8/scripts/archive-artifacts.sh v2
```

## 6. Score the newer SMS batch on v1

With `v1` serving after the rollback, export 14 redacted delivery messages from the pinned ACM IMC 2025 research dataset (CC BY 4.0). If you kept `v2` live, use `--version v2` in the batch check. [Research dataset](https://github.com/reportsmishing/Smishing-Dataset-IMC25) · [Study](https://doi.org/10.1145/3730567.3764431)

```bash
source session8/.venv/bin/activate
ct=session8/.work/ct
mkdir -p "$ct"
curl -fsSL 'https://raw.githubusercontent.com/reportsmishing/Smishing-Dataset-IMC25/a6175560b57387199871e51fbef6bc523d2516b4/dataset/final_dataset_output.csv' \
  -o "$ct/imc25.csv" &&
  python3 session8/labs/continuous_training.py --export-delivery "$ct/delivery_holdout.csv" &&
  python3 session8/labs/review_batch.py "$api" "$ct/delivery_holdout.csv" --version v1
```

Open `session8/.work/ct/imc25.csv` to see the full downloaded dataset and `session8/.work/ct/delivery_holdout.csv` to see the 14 messages sent to the live model. Keep the holdout CSV and the printed results directory. Show spam recall in `quality.json` and find messages labeled `spam` that the model predicted as `ham` in `predictions.csv`.

## 7. Train and approve v3

```bash
python3 session8/labs/continuous_training.py
```

The training script scores both approved models on a separate trigger batch. When `v2` falls below the 80% recall gate, it refits the pipeline on the original training split plus labeled reports from 2020–2022. The 14 demo messages are part of the later holdout. Review the recall and precision checks in `comparison.json` from the printed run directory. [Saved gate results](evidence/ct-comparison.json)

Open `training.csv` in the printed run directory under `session8/.work/ct/` to see the dataset used to train `v3`. It contains 3,611 original messages followed by 1,192 newer reports starting at CSV line 3,613.

After `promotion_passed` is `true`, copy `v3/model.joblib` and `v3/manifest.json` from that run directory into `session8/app/approved/v3/`. Get both generated files onto GitHub `main` before dispatching `v3`.

## 8. Publish and deploy v3

Dispatch **Session 8 SMS releases** on **main** with **v3**. This run adds the `v3` image check and publishes the approved image to ECR. Set `image_digest` to the `v3` digest and use the commit SHA from the new workflow run for the smoke test.

```bash
terraform -chdir="$svc" plan
terraform -chdir="$svc" apply
python3 session8/scripts/smoke.py "$api" --version v3 --source-revision "V3_GIT_SHA"
```

## 9. Compare the baseline and v3 on the same batch

```bash
python3 session8/labs/review_batch.py "$api" "$ct/delivery_holdout.csv" --version v3
python3 session8/labs/compare_batches.py "BASELINE_RESULTS_DIRECTORY" "V3_RESULTS_DIRECTORY"
```

Substitute the results directories from steps 6 and 9 and open `comparison.html`. In local scoring, `v1` caught 0 of 14, `v2` caught 2 of 14, and the retrained `v3` caught 13 of 14. Use the live comparison to show how many of the same known spam messages each release caught.

## 10. Clean up

Keep both Terraform state files until teardown finishes. From the repository root, run cleanup, confirm the project name, and review each destroy plan. The service goes first, then the bootstrap resources, including S3 object versions and ECR images. Verify the lab resources are gone in the AWS console.

```bash
bash session8/scripts/cleanup.sh
```

## Script map

| Script | What it does |
| --- | --- |
| [GitHub workflow](../.github/workflows/session8.yml) · [publish-image.sh](scripts/publish-image.sh) | Check the release, publish its image to ECR, and print the digest. |
| [smoke.py](scripts/smoke.py) · [observe.sh](scripts/observe.sh) | Verify live release identity and predictions, then show ECS, load balancer, and CloudWatch status. |
| [archive-artifacts.sh](scripts/archive-artifacts.sh) | Upload the model, manifest, and training dataset to versioned S3. |
| [continuous_training.py](labs/continuous_training.py) | Export the delivery holdout, check the recall gate, and train and evaluate `v3`. |
| [review_batch.py](labs/review_batch.py) · [compare_batches.py](labs/compare_batches.py) | Score the fixed batch and compare the live predictions. |
| [cleanup.sh](scripts/cleanup.sh) | Destroy the service before the bootstrap resources. |
