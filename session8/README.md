# Session 8 · AWS MLOps & Final Project

Follow an SMS prediction back to its model, dataset and image. Compare candidates, verify a release and its rollback, and review a change in incoming messages.

[PowerPoint](session8.pptx) · [Rehearsal guide and script map](REHEARSAL_GUIDE.md) · [Technical diagrams](TECHNICAL_WALKTHROUGH.md) · [Architecture and references](references/README.md)

## Labs

| Lab | What you will verify |
| --- | --- |
| [1. Select a model](labs/01-model-selection.md) | Compare precision and recall, and trace an approved model to its training data. |
| [2. Verify a release and rollback](labs/02-release-rollback.md) | Serve v1, upgrade to v2, and confirm the return to v1 over HTTP. |
| [3. Review input drift](labs/03-drift-review.md) | Compare synthetic SMS windows and identify the evidence needed to make a retraining decision. |
| [4. Trace an AWS deployment](labs/04-aws-release.md) | Follow a release through S3, ECR, ECS/Fargate and CloudWatch. |
| [Continuous training exercise](REHEARSAL_GUIDE.md#6-score-the-newer-sms-batch-on-v1) | Score newer labeled messages, fit `v3` on the updated dataset, and compare live predictions. |

With GitHub publishing enabled, applying the Terraform bootstrap plan creates a private, encrypted, versioned S3 bucket for datasets and model artifacts, an ECR repository with immutable image tags, and an IAM role and policy that let GitHub Actions publish images to that repository.

## Continuous training data

Steps 6 and 7 generate these CSVs under `session8/.work/ct/`. [Rehearsal steps](REHEARSAL_GUIDE.md#6-score-the-newer-sms-batch-on-v1)

| File | Contents |
| --- | --- |
| `imc25.csv` | Full downloaded SMS research dataset. |
| `run-*/training.csv` | The `v3` training dataset in the directory printed by the training run. It contains 3,611 original messages and 1,192 newer reports. The newer rows start at CSV line 3,613. |
| `delivery_holdout.csv` | The 14-message batch used for the live before-and-after comparison. |

## Local setup

Run commands from the `MLOPS` repository root in Bash on Linux or WSL. Use Python 3.10 for the pinned dependencies. Each lab links to saved results for offline review. Lab 4 can be completed without an AWS account.

```bash
python3.10 -m venv session8/.venv
source session8/.venv/bin/activate
python3 -m pip install -r session8/app/requirements-lab.txt
```
