# What happened in the Session 8 AWS rehearsal

We built and published `v1` and `v2` from WSL, then used Terraform in WSL to deploy `v1`, update to `v2`, and roll back to `v1`. Live smoke tests passed through the same ALB. We also dispatched GitHub Actions from `main` to publish `v2`, then used WSL to train, publish, and deploy `v3`. The lab resources have since been destroyed. [Rehearsal guide](REHEARSAL_GUIDE.md)

## What ran from WSL in this rehearsal

The scripts use `git rev-parse HEAD` to read the Git commit SHA from the **local checkout**. They include it in the ECR tag, such as `v1-775b0b4…`, and record it as `source_revision` in the running API. Together, the release name and SHA identify the approved bundle and source used in the build. We started both builds by running `publish-image.sh` in WSL. [Publisher](scripts/publish-image.sh) · [Image check](scripts/check-image.sh)

```mermaid
flowchart LR
    subgraph wsl["Our WSL machine"]
        Checkout["Local checkout with FastAPI and approved model bundles"]
        Publish["We ran publish-image.sh"]
        Docker["Local Docker build and smoke test"]
        Archive["We ran archive-artifacts.sh"]
        Rollout["We ran rollout.sh with an ECR digest"]
        Checkout --> Publish --> Docker
        Checkout --> Archive
    end
    subgraph aws["AWS lab"]
        ECR["ECR stores the tested image"]
        S3["S3 stores versioned artifacts and receipts"]
        ECS["ECS service runs the image on Fargate"]
        ALB["ALB on port 80"]
        Logs["CloudWatch logs and metrics"]
        ECR -->|Fargate pulls image by digest| ECS
        ALB -->|HTTP to task on port 8000| ECS
        ECS --> Logs
        ALB --> Logs
    end
    Docker -->|Docker push from WSL| ECR
    Archive -->|Upload from WSL| S3
    Rollout -->|Terraform updates service configuration| ECS
    Client["Browser or smoke script"] --> ALB
```

### Model preparation and artifact storage

The fitted pipeline contains a TF-IDF vectorizer followed by a Multinomial Naive Bayes classifier. TF-IDF turns an SMS message into numerical features using vocabulary and weights learned during training. The classifier uses those features to predict `ham` or `spam`. Keeping both in one serialized pipeline ensures inference uses the same fitted transformation. [Training helpers](references/training/session4_train.py) · [FastAPI application](app/main.py)

The local comparison verifies the SMS corpus checksum, deduplicates normalized messages, and uses 3,611 training rows, 774 validation rows, and 774 held-out rows. It fits three candidates on the same training split. The original `v1` bundle uses `alpha=1.0`. The `v2` bundle uses `alpha=0.1`, chosen for its higher spam recall among challengers meeting the 90% precision floor. The recorded validation recall is 70.83% for `v1` and 92.71% for `v2`. There are three finished runs in local MLflow. The cloud release used the approved files checked into Git. [Training script](scripts/train.py) · [Saved comparison](evidence/model-comparison.json) · [v1 manifest](app/approved/v1/manifest.json) · [v2 manifest](app/approved/v2/manifest.json)

The S3 archive stores a version of the dataset, a model file, and a manifest. The script then writes a release receipt with the exact S3 keys, VersionIds, and checksums of those objects. Both local `archive-v*.json` files contain a reference to the corresponding receipt. The app reads the model bundled in the image at startup. An S3 upload alone therefore leaves the deployed model identifier unchanged. [Archive script](scripts/archive-artifacts.sh) · [Dockerfile](app/Dockerfile)

### Why the Docker build ran locally

We used WSL to rehearse the complete release with our existing AWS credentials and local Terraform state. `publish-image.sh` looked up the immutable release tag in ECR. For a new tag, it called the image check, which staged the approved bundle, ran the FastAPI tests, built the image, and started a temporary local container. The smoke check confirmed the release identity, two synthetic predictions, and invalid-input handling. The check removes the temporary container on exit. The publisher then pushed the tested image and read back the ECR digest. [Image check](scripts/check-image.sh) · [Publisher](scripts/publish-image.sh)

The build showed cached layers. The `v2` push reused layers already in ECR and uploaded the changed layer containing the new bundle. The brief connection resets appeared while the local container was starting. The readiness check retried, the smoke tests passed, and both pushes reported ECR digests. [Dockerfile](app/Dockerfile) · [Image check](scripts/check-image.sh)

### Script map for CI, publication, and deployment

In the GitHub Actions run we used, the **check** job ran `check-image.sh` for `v1` and `v2`. The manual **publish** job on `main` assumed the AWS role via OIDC and published the selected `v2` release. The WSL path used our shell credentials. Either path gave us an ECR digest. Deployment continued in WSL with the local Terraform state and a reviewed plan. [GitHub workflow](../.github/workflows/session8.yml) · [Publication setup](REHEARSAL_GUIDE.md#2-create-the-bootstrap-stack)

```mermaid
flowchart TD
    subgraph hosted["GitHub Actions path we ran"]
        Trigger["Matching push or PR, or manual workflow dispatch"]
        CI["check job · check-image.sh for v1 and v2"]
        Decision{"Manual dispatch on main and checks passed?"}
        Checks["End with check results"]
        OIDC["publish job · AWS login with OIDC"]
        HostedPublish["publish-image.sh for the selected release"]
        Trigger --> CI --> Decision
        Decision -->|No| Checks
        Decision -->|Yes| OIDC --> HostedPublish
    end
    subgraph local["WSL path we ran"]
        ManualPublish["Run publish-image.sh with shell AWS credentials"]
    end
    HostedPublish --> Exists{"Release tag already in ECR?"}
    ManualPublish --> Exists
    Exists -->|Yes| Digest["Report the ECR image digest"]
    Exists -->|New tag| Build["check-image.sh runs on the publishing machine"]
    Build --> Stage["approve.py, pytest, Docker build, then smoke.py on loopback"]
    Stage --> Push["Push tested image to ECR"]
    Push --> Digest
    subgraph delivery["Manual delivery from WSL for either path"]
        Apply["rollout.sh · review and apply the plan with the chosen digest"]
        Verify["smoke.py checks the live API and observe.sh reads AWS status"]
        Apply --> Verify
    end
    Digest -->|Operator uses the digest| Apply
```

- **`check-image.sh`** calls `approve.py`, runs `pytest`, builds the image, and calls `smoke.py` against the temporary container. The GitHub `check` job runs it to validate both approved images. The publisher also runs it on whichever machine will push a new tag, so the image being pushed passes the local checks. [Image check](scripts/check-image.sh)
- **`publish-image.sh`** uses the same release logic in WSL or on the GitHub runner. When an immutable tag already exists, it reports the stored digest. For a new tag, it builds, tests, and pushes the image. [Publisher](scripts/publish-image.sh)
- **From WSL**, use `archive-artifacts.sh` to keep the dataset and model traceable in S3. Use `rollout.sh` to deploy with the local Terraform state and an explicit `deploy` confirmation. After apply, use `smoke.py` to test the live endpoint and `observe.sh` to see the ECS rollout, ALB and CloudWatch status. When the lab ends, use `cleanup.sh` to destroy the resources tracked in the two local states. [AWS release lab](labs/04-aws-release.md)

### Identifiers to point out live

| Identifier | What it identifies | Where to show it |
| --- | --- | --- |
| Git commit SHA | The checked-out source revision used for the build | Git, the ECR tag, and `/version` as `source_revision` |
| Model version `v1`, `v2`, or `v3` | The name of the approved fitted pipeline release | The release manifest and `/version` |
| Model SHA-256 | The bytes of `model.joblib` | The manifest and `/version` as `model_sha256` |
| Dataset SHA-256 | The bytes of the labeled dataset | The manifest, S3 receipt, and `/version` |
| S3 VersionId | One upload of a specific object key | The archive receipt and S3 console |
| Docker image ID | The local image’s configuration identity shown by Docker | The local build log |
| ECR image digest | The image manifest pulled by ECS | The publish output, Terraform `image_digest`, and the task definition’s image field |
| ECS task definition revision | The versioned ECS configuration for launching a task | ECS service deployment and task definition ARN |

Both rehearsal images used Git commit `775b0b4…`. Their model bytes and ECR image digests differed. These short values make a useful side-by-side demo. [Release identity endpoint](app/main.py) · [Service configuration](terraform/service/ecs.tf)

| Phase | Task definition revision | ECR digest prefix | Model checksum prefix | Evidence |
| --- | --- | --- | --- | --- |
| First deployment | `:1` | `b5b2e102…` | `b04000c0…` | Live smoke passed |
| Update | `:2` | `cace40da…` | `0fd311af…` | Live smoke passed |
| Rollback | `:3` | `b5b2e102…` | `b04000c0…` | Live smoke passed on `v1` |

## What Terraform changed

The bootstrap stack created the S3 and ECR resources. In the default Terraform workspace, its state is `terraform/bootstrap/terraform.tfstate`. The service stack reads that file’s outputs for the account, Region, project, and ECR repository. Its own state is `terraform/service/terraform.tfstate`. State lets Terraform map the configuration to AWS resource identities through updates and teardown. The first apply reported **6 added** for bootstrap and **24 added** for the service. [Bootstrap configuration](terraform/bootstrap/main.tf) · [Service configuration](terraform/service/main.tf) · [Terraform backend defaults](https://developer.hashicorp.com/terraform/language/backend#default-backend)

### One deployment from plan to a serving API

This is a single `v1` deployment. It starts after bootstrap and image publication. In the first deployment, Terraform creates the service stack. In later deploys, the same command can point the ECS service at the next task definition revision. [Rollout script](scripts/rollout.sh) · [Service configuration](terraform/service/ecs.tf)

```mermaid
flowchart TD
    Run["In WSL, run rollout.sh with the v1 ECR digest"]
    Plan["Terraform checks the digest in ECR and saves the service plan"]
    Apply["Type deploy after review. Terraform registers task definition :1 and sets it on the ECS service"]
    Start["Fargate pulls the image by digest and starts FastAPI"]
    Verify["ALB checks /health, then you use /version and /predict"]
    Run --> Plan --> Apply --> Start --> Verify
```

1. `rollout.sh` receives the ECR digest and saves a Terraform plan. The plan resolves the digest in the lab ECR repository and places `repository@sha256:…` in the task definition’s container `image` field.
2. After you type `deploy`, the script records the chosen digest and applies that saved plan. If the input changes the image, Terraform registers a new task definition revision and points the existing ECS service at it. The original `yes` response at the wrapper prompt stopped before apply because the wrapper expects `deploy`.
3. ECS starts tasks from the new revision. The execution role is used to pull from ECR and send logs. Each task runs FastAPI with the fitted model inside the image. The ALB checks `/health` before sending traffic to healthy targets, and ECS retires the old tasks during the rollout. The old deployment can still appear in a status snapshot while this transition completes.
4. When you pass the earlier digest again, Terraform registers another new revision carrying the earlier image. That is why the rollback can show task definition `:3` while `/version` is expected to return model `v1`. Use the same ALB URL and repeat the smoke checks to verify the rollback from a client’s perspective.

The `v2` apply reported **1 added, 1 changed, 1 destroyed**. In that plan, the new and replaced resources were task definition revisions. The updated resource was the ECS service. The ALB, VPC, and repositories continued serving their roles throughout the update. [Rollout script](scripts/rollout.sh) · [ECS service](terraform/service/ecs.tf) · [AWS rolling deployments](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/deployment-type-ecs.html)

## See the model make a prediction

The smoke tests sent both synthetic messages through the ALB. In Swagger UI, you can enter a message yourself and see the request and the classifier’s `ham` or `spam` response. [FastAPI interactive docs](https://fastapi.tiangolo.com/tutorial/first-steps/#interactive-api-docs)

```mermaid
sequenceDiagram
    participant Browser as Swagger UI in the browser
    participant ALB as Application Load Balancer
    participant API as FastAPI task on Fargate
    participant Model as Fitted pipeline inside the task
    Browser->>ALB: POST /predict with a synthetic SMS
    ALB->>API: Forward to the healthy task on port 8000
    API->>Model: Pass the message to pipeline.predict
    Note over Model: TF-IDF extracts features.<br/>Naive Bayes predicts the label.
    Model-->>API: ham or spam
    API-->>ALB: HTTP 200 with the label as JSON
    ALB-->>Browser: Display the response
```

1. In the rehearsal terminal, print the Swagger UI URL and open that `http://` address from the same network that ran the smoke test.

   ```bash
   api=$(terraform -chdir=session8/terraform/service output -raw api_url) &&
     printf '%s/docs\n' "$api"
   ```

2. Expand **GET `/version`**, choose **Try it out**, and click **Execute**. The expected rollback response has `model_version: v1` and a `model_sha256` beginning `b04000c0`. This checks the live API after local state recorded the rollback.
3. Expand **POST `/predict`**, choose **Try it out**, and execute each sample separately. Read the HTTP status and the response body after each request.

   | Request body | Expected HTTP 200 response |
   | --- | --- |
   | `{"message":"Can we meet in the classroom at five today?"}` | `{"label":"ham"}` |
   | `{"message":"Congratulations! Claim your FREE cash prize now! Text WIN to collect your cash reward now."}` | `{"label":"spam"}` |

4. Try a third synthetic message to make the release change visible during the next rollout.

   ```json
   {"message":"Reply YES to claim your reward today."}
   ```

   I checked this input locally against both approved bundles. `v1` predicts `ham` and `v2` predicts `spam`. Use `/version` to show which release answered. To explain why `v2` was selected, compare precision and recall across the labeled validation set in MLflow. [Model-selection lab](labs/01-model-selection.md)

From the repo root, run the experiment and open `http://127.0.0.1:5000` to compare the three `alpha` runs in `session8_sms`.

```bash
python3 session8/scripts/train.py --mlflow
mlflow ui --backend-store-uri "sqlite:///$PWD/session8/.work/mlflow.db" \
  --host 127.0.0.1 --port 5000
```

### How we verified continuous training

We sent 14 labeled delivery spam messages to `v2` and compared each prediction to its known label. The separate 119-message trigger batch scored below our 80% recall threshold. We refit the pipeline on the original training split plus 1,192 labeled reports from 2020–2022. After checking the candidate against separate modern and original holdouts, we deployed the approved `v3` image with the WSL rollout and reran the exact same delivery batch. `v2` caught 2 of 14 and `v3` caught 13 of 14. [Current live exercise](REHEARSAL_GUIDE.md#6-score-the-newer-sms-batch-on-v1) · [Holdout results](evidence/ct-comparison.json)

## What the checks prove

- **Availability and identity.** The ALB reached the container on port 8000. `/health` returned HTTP 200, and `/version` matched the expected model version, model checksum, dataset checksum, and build commit. The two `/predict` examples tested the serving path, and a blank message returned 422. [Smoke test](scripts/smoke.py)
- **Operational monitoring.** CloudWatch showed the target 5xx alarm in `OK` and app log lines with `model_version=v1` and `model_version=v2`. ECS service CPU and memory and ALB target metrics are infrastructure signals. The app logs release identity with each prediction. Model precision and recall are validation metrics in the local experiment records. [Observer](scripts/observe.sh) · [Alarm and log group](terraform/service/cloudwatch.tf) · [ECS CloudWatch metrics](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/cloudwatch-metrics.html)
- **Input drift.** Evidently used two local synthetic batches of 200 messages each. Both had a mean length of 75.7 characters. The URL-like count went from 20 to 140. The inputs illustrate a distribution change. An assessment of model quality needs predictions matched to reliable labels. [Saved drift summary](evidence/drift-summary.json) · [Drift lab](labs/03-drift-review.md)

The [script map](REHEARSAL_GUIDE.md#script-map) lists each command and where it runs.
