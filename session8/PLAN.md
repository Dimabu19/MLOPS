# Session 8 · AWS MLOps & Final Project

An instructor runs a familiar SMS classifier from an approved artifact, follows an image release to an endpoint, and decides whether an input change warrants investigation. Students can follow the full class without accounts or speaking. Work from the MLOPS repository root.

## Discovery checkpoint

The clean starting revision was `0ff441e`. No applicable AGENTS.md was found. The course skill and its Session 8 brief and acceptance checks are under `.agents/skills/mlops-session-builder/` in this checkout.

| Evidence inspected | Decision carried into Session 8 |
| --- | --- |
| `session2/dataset/SMSSpamCollection` | Read the checked-in UTF-8 tab-separated label and message. 5,574 rows, 4,827 ham and 747 spam before deduplication. Training uses the public corpus privately. Class examples and log output contain only synthetic inputs or aggregate results. |
| `session3/Session3_Lab.ipynb`, `session4/train.py` | Keep local MLflow tracking, stratified splitting, training-only TF-IDF fitting and validation spam precision/recall. Deal with duplicate texts before splitting. Reserve the test set. |
| `session5/docker/sms-service`, `session6/sms-service` | Keep the fitted scikit-learn pipeline, port 8000, GET /health and POST /predict with message → label. Add traceability and privacy tests. |
| `../marcotech/.github/workflows/session6-final-lab-ci.yml` | Prior instructor example tests and builds with path filters. Session 8 adds a dedicated workflow and manual immutable ECR publication. No authenticated remote CI result was available during discovery. |
| `session7/lab4/{monitoring.py,data,output}` | Compare aggregate input features from separately prepared synthetic windows. Use the saved Evidently report when offline. |
| `session7/README.md` and sibling `../marcotech/sqlabs/Session7 - for instructor/` | The former contains the student materials. In the latter, inspect `slides/part*/CONTENT.md`, manifest, diagram definitions, build/render scripts, design guidelines, Hebrew guides and final QA. Retain five parts, native editable shapes, progressive diagrams, English slide text, Hebrew notes, transitions and prepared fallback evidence. |
| Reference binary availability | The sibling final QA identifies a 45-slide presentation rendered with LibreOffice. Its PPTX and rendered pages are absent from the checkout. Use the generation source and measured layout (16:9, left grid, green title rule, large type, part and page markers). |

## Instructor demonstration and slide map

E = explanation, D = instructor demonstration or guided evidence walkthrough, I = optional interpretation (instructor provides the answer if nobody responds). All minutes include transitions. Each part has at most one invitation for discussion.

| # | Slide | Min | Demo or evidence to show |
|---:|---|---:|---|
| 1 | From Local ML to the Cloud | 3 | State the final task: identify the release behind a synthetic reply. |
| 2 | What We Have Built | 5 | Follow one public corpus, a fitted pipeline, an API test and the Session 7 report. |
| 3 | The Complete ML Lifecycle | 8 | Trace the cloud-neutral lifecycle with one release receipt. |
| 4 | Why Do We Need the Cloud? | 4 | Optional discussion of a stable classroom endpoint. |
| 5 | AWS Basics — Regions and Services | 5 | Locate the selected Region and identify two Availability Zones. |
| 6 | IAM — Identities, Roles and Permissions | 10 | Compare execution, task and CI policy/trust. |
| 7 | S3 — Object Storage | 8 | Follow a private dataset key to a model artifact. |
| 8 | S3 — Data and Model Versioning | 5 | Compare VersionId, model version and checksum. |
| 9 | ECR — Container Registry | 7 | Read a release tag and the image digest. |
| 10 | ECS — Container Orchestration | 8 | Inspect task definition, service and desired count. |
| 11 | Fargate — Serverless Compute | 7 | Trace image pull and a task's ENI, CPU and memory. |
| 12 | CloudWatch — Logs and Metrics | 7 | Read operational evidence for one request. |
| 13 | SageMaker AI — Managed Machine Learning | 5 | Identify where managed training or hosting could fit. |
| 14 | How the Services Work Together | 3 | Optional trace from release to prediction. Break 10 min. |
| 15 | Preparing Data and Model Artifacts | 10 | Inspect split, validation and approved pipeline receipt. |
| 16 | Packaging Our ML Application | 10 | Build or inspect image, run both synthetic labels. |
| 17 | GitHub Actions and ECR Integration | 10 | Follow tests, build, manual publication and returned digest. |
| 18 | Deploying FastAPI to ECS/Fargate | 15 | Trace VPC, subnets, security groups and ALB /health to a task. |
| 19 | Testing and Monitoring Our Cloud API | 15 | Exercise health, valid/invalid requests, version and logs. |
| 20 | The Complete AWS Architecture | 5 | Optional end-to-end trace, including offline review. Break 10 min. |
| 21 | Security — Protecting Data and Applications | 10 | Inspect restricted access, private artifacts and safe logging. |
| 22 | Cloud Costs — What Are We Paying For? | 10 | Calculate a four-hour example; inspect cleanup order. |
| 23 | Monitoring, Failure and Rollback | 12 | Switch between two releases, then verify the original. Optional diagnosis. |
| 24 | From MLOps to LLMOps (optional) | 3 | Compare an SMS release receipt with a prompt/model evaluation record. If skipped, use 3 min for rollback verification. |
| 25 | The Complete MLOps Project | 5 | Assemble evidence from data, training, CI, deployment and monitoring. |
| 26 | Live End-to-End Demonstration | 15 | Instructor repeats the release and smoke sequence, using prebuilt artifacts when needed. |
| 27 | Model Degradation and Retraining Decisions | 10 | Optional interpretation of two synthetic input windows; decide what labels to collect. |
| 28 | What We Learned Throughout the Course | 5 | Connect evidence to a decision to retain or replace a release. |

| Part | Clock including breaks | E / D / I minutes |
|---|---|---|
| 1 · Reconnect the lifecycle | 00:00–00:20 | 10 / 7 / 3 |
| 2 · AWS services we actually need | 00:20–01:25, break to 01:35 | 32 / 29 / 4 |
| 3 · One AWS reference architecture | 01:35–02:40, break to 02:50 | 16 / 44 / 5 |
| 4 · Production essentials | 02:50–03:25 | 14 / 17 / 4 |
| 5 · Final project demonstration | 03:25–04:00 | 10 / 20 / 5 |

Total 82 minutes explanation, 117 demonstration, 21 optional interpretation. Each fallback takes the same slot as its live counterpart.

## Build order and gates

1. **Discovery.** Verify source paths, counts, reference presentation evidence, diagram and run map, service documentation, timing and design boundaries before implementation.
2. **Foundation.** Prepare two trusted releases; test requests and drift evidence locally; validate infrastructure and CI. Bootstrap versioned S3 and ECR before publishing. Deploy only a digest, through Terraform, after approval. Record unavailable checks with their reason and fallback.
3. **Presentation.** With stage 2 results available, author five English Markdown parts and one final PPTX. Check counts, titles, times, notes, diagram consistency and visual layout before writing instructor materials.
4. **Instructor materials.** Tie Hebrew slide guidance, sequential demonstrations, rehearsal, troubleshooting and cleanup to validated files. Audit slide/time mapping, paths, command order and evidence before the final audit.
5. **Acceptance.** Re-run available local checks, reconcile plan, sources, deck and guides, publish README and VALIDATION with remaining external checks.

### Recorded checkpoints

- Stage 1 passed. The slide map was compared programmatically with the skill (28 matched titles and durations, 220 teaching minutes). Both reference repositories were clean on discovery. The official service documentation and itemized cost assumptions are in ARCHITECTURE.md. The final Session 7 binary was unavailable, while its builder and render measurements were available.
- Stage 2 passed the local release gate. Real Uvicorn HTTP verified v1 → v2 → v1; both Linux/amd64 Docker images passed eight API/privacy tests and an HTTP smoke. An initial Docker readiness reset prompted a bounded retry fix. Both infrastructure roots initialized, formatted and validated; mock-provider plans passed 3 bootstrap and 4 service cases. MLflow and Evidently executed locally. The external deployment and hosted Session 8 CI checks remain unexecuted. Proceed to presentation using these results.
- Stage 3 passed. Built the final editable PPTX and seven matching SVG diagrams. Compared the 28 titles/minutes with the plan and rendered every slide and Notes page with LibreOffice and Aptos. All 56 rendered pages matched native text and passed page-bound checks. Reviewed the four slide contact sheets and the final architecture slide at full size. Shortened one wrapped label and re-rendered before starting instructor guidance.
- Stage 4 passed. The detailed Hebrew guide matches all 28 titles and time slots. The sequential runbook, preparation checklist and troubleshooting guide cover local and approved cloud operation, the two releases, saved output and teardown. Parsed all Bash blocks and checked their named demo scripts and local links before the acceptance audit.
- Stage 5 completed the local acceptance audit. Final results, preservation checks, recovered issues and approval-dependent live checks are recorded in VALIDATION.md.
