# Session 8 · AWS MLOps & Final Project

**Instructor-led, 240 minutes.** Follow one synthetic SMS prediction back to the image, model, training data and experiment that produced it. Run two approved releases, recover the earlier one and use an Evidently report to decide what evidence would justify retraining. Students can attend without an AWS account.

**Teach from the [English PowerPoint](presentation/session8.pptx) and the [Hebrew instructor guide](instructor/instructor-guide.md).** The deck contains 28 slides and 28 Hebrew speaker notes pages. Use the [preparation checklist](instructor/preparation-checklist.md) before class, the [sequential demo runbook](instructor/demo-runbook.md) at the lectern, and [troubleshooting](instructor/troubleshooting.md) when a demo fails.

## Run order

1. **Rehearse locally.** From the MLOPS repository root, use Linux, Bash and Python 3.10. Install the lab dependencies once with network access. The checked-in approved bundles let the class run without retraining.

   ```bash
   python3.10 -m venv session8/.venv
   source session8/.venv/bin/activate
   python -m pip install -r session8/app/requirements-lab.txt
   python3 session8/scripts/check_session.py --with-guide
   python3 session8/scripts/evidence.py all
   ```

2. **Prepare training and drift evidence.** Run from the same shell. The MLflow SQLite database, candidate model files and generated aggregate report stay in the Session 8 work directory.

   ```bash
   mkdir -p session8/.work
   (cd session8/.work && python ../scripts/train.py --mlflow)
   python session8/scripts/drift.py
   ```

3. **Exercise the actual release path locally.** Start Docker before the first two commands. Each builds and checks an image. The last command starts Uvicorn on loopback and verifies v1 → v2 → v1 over HTTP, including release hashes, both synthetic labels and a validation error. It also runs on a machine with the Python dependencies and no Docker.

   ```bash
   bash session8/scripts/check-image.sh v1
   bash session8/scripts/check-image.sh v2
   python session8/scripts/rehearse.py
   ```

4. **Teach Parts 1–5.** Plan 20, 65, 65, 35 and 35 teaching minutes. Take ten-minute breaks after Parts 2 and 3. Within Part 5, reserve 15 minutes for the end-to-end demonstration. The entire class can use the [local HTTP transcript](evidence/local-http.txt), [model history](evidence/mlflow-runs.json), [historical CI runs](evidence/prior-ci.json) and [saved drift report](../session7/lab4/output/monitoring_report.html) when live tools are unavailable.
5. **For a separately approved AWS rehearsal**, follow sections 5, 6 and 8 of the runbook in order. Bootstrap private S3 and ECR → archive approved files and record VersionIds → publish both images and save their ECR digests → deploy v1 through Terraform → smoke and inspect → update to v2 → roll back to v1 and verify → obtain approval and remove service resources before storage. The [Session 8 CI workflow](../.github/workflows/session8.yml) tests/builds both releases; manual OIDC publication and instructor-controlled Terraform deployment are distinct actions.

## Contents

| Material | Entry point |
|---|---|
| Timing, discovery and checkpoints | [Plan and slide map](PLAN.md) |
| Release and request flow, IAM, networking, cost calculation and official reading by part | [Architecture](ARCHITECTURE.md) |
| Exact results, initial failures and external checks | [Validation](VALIDATION.md) |
| Editable English slide sources and Hebrew notes | [Part 1](slides/part1/CONTENT.md) · [Part 2](slides/part2/CONTENT.md) · [Part 3](slides/part3/CONTENT.md) · [Part 4](slides/part4/CONTENT.md) · [Part 5](slides/part5/CONTENT.md) |
| Editable diagrams and final topology | [Diagram definitions and SVGs](assets/diagrams/) · [Final diagram](assets/diagrams/architecture-6.svg) |
| Serving, training, smoke tests, rollback and offline evidence | [Application and trusted bundles](app/) · [Scripts](scripts/) · [Recorded evidence](evidence/) |
| Infrastructure, provider lockfiles and example variables | [Bootstrap](terraform/bootstrap/) · [Service](terraform/service/) |

To rebuild the deck, install `presentation/requirements.txt` in a separate Python environment, then run the two commands below from the repository root. Editing the five Markdown parts changes slide text and notes. The shared diagram definitions control both the native PowerPoint shapes and the SVG exports.

```bash
python -m pip install -r session8/presentation/requirements.txt
python session8/scripts/build_presentation.py
python session8/scripts/check_session.py --with-guide
```
