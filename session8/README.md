# Session 8 · AWS MLOps & Final Project

Follow an SMS prediction back to its model, dataset and image. Compare candidates, verify a release and its rollback, and review a change in incoming messages.

[Download the PowerPoint](session8.pptx) · [Architecture and references](references/README.md)

## Labs

| Lab | What you will verify |
| --- | --- |
| [1. Select a model](labs/01-model-selection.md) | Compare precision and recall, and trace an approved model to its training data. |
| [2. Verify a release and rollback](labs/02-release-rollback.md) | Serve v1, upgrade to v2, and confirm the return to v1 over HTTP. |
| [3. Review input drift](labs/03-drift-review.md) | Compare synthetic SMS windows and identify the evidence needed to make a retraining decision. |
| [4. Trace an AWS deployment](labs/04-aws-release.md) | Follow a release through S3, ECR, ECS/Fargate and CloudWatch. |

## Local setup

Run commands from the `MLOPS` repository root in Bash on Linux or WSL. Use Python 3.10 for the pinned dependencies. Each lab links to saved results for offline review. Lab 4 can be completed without an AWS account.

```bash
python3.10 -m venv session8/.venv
source session8/.venv/bin/activate
python -m pip install -r session8/app/requirements-lab.txt
```
