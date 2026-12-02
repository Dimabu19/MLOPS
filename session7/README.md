# Session 7 — Start here

Use this folder for all four labs. Work on your own copy; keep personal notes. No names or submissions are required.

All SMS, incidents and service facts are synthetic classroom examples. No live API, trained model, AWS, Docker or GitHub setup is needed.

## Parts, objectives and main goals

| Part | Objective | Main goals |
| --- | --- | --- |
| 1. What should we monitor? | Distinguish service health from prediction quality. | Calculate signals without message bodies; Separate prediction counts from quality; Evaluate when reliable labels exist. |
| 2. Drift in SMS messages | Explain changing SMS patterns and their limits. | Compare reference and current batches; Distinguish data and concept drift; Measure length and URL-like patterns. |
| 3. A simple monitoring report | Generate and interpret a simple monitoring report. | Prepare two monitoring features; Run Evidently and explain one chart; State what remains unknown. |
| 4. What happens after an alert? | Choose a response to a monitoring alert. | Inspect data and processing; Assess available quality evidence; Justify monitoring, investigation or retraining. |
| 5. Guided lab and recap | Investigate an SMS incident and justify an action. | Compare batches and interpret drift; Separate observations from unknowns; Test an alert and justify an action. |

## Work in this order

| Guide | Working folder | Hands-on time | Task |
| --- | --- | ---: | --- |
| [LAB1.md](LAB1.md) | lab1/ | 10 min | Calculate log signals; reveal labelled quality evidence separately. |
| [LAB2.md](LAB2.md) | lab2/ | 15 min | Complete three calculations; probe a URL rule and compare features. |
| [LAB3.md](LAB3.md) | lab3/ | 25 min | Calculate rates, generate a report and run a feature experiment. |
| [LAB4.md](LAB4.md) | lab4/ | 45 min | Complete checks, test alert thresholds and justify an action. |

The session has 173 teaching minutes plus 7 flexible support minutes, with 95 minutes of hands-on work. Part 1 is 18 minutes. Prepare Python 3.10 and the pinned packages before class for Labs 2–4. Lab 1 uses standard-library Python, with a spreadsheet fallback. Use a separate environment from the existing saved model.

Open each working folder in your editor and run that guide’s commands there. Keep the supplied folder structure. Notebook cells use their lab folder as the working directory; run_report.py also works from elsewhere.

## File guide

| Files | Use |
| --- | --- |
| LAB1.md–LAB4.md | Setup, timing, tasks and fallback instructions. |
| lab1/metadata.csv, labels.csv, starter.py, WORKSHEET.md | Body-free monitoring calculations, separate synthetic truth and personal checks. records.csv is optional. |
| lab2/starter.py, reference.csv, current.csv | Three TODO summaries and two ten-message batches. |
| lab2/requirements.txt, WORKSHEET.md, EXPECTED_RESULTS.md | Setup, interpretation and calculated fallback. |
| lab3/monitoring_report.ipynb, lab4/monitoring_incident.ipynb | Guided notebooks that use the editable exercise scripts. |
| lab3/ and lab4/monitoring.py, run_report.py | Feature/report code and complete runnable scripts. |
| lab3/ and lab4/requirements.txt | Same tested packages: Evidently 0.7.23, pandas 2.2.3, NumPy 2.2.6, ipykernel 7.3.0. |
| lab3/ and lab4/data/ | Synthetic reference/current CSVs. |
| lab3/ and lab4/output/ | Prepared HTML, feature summary and actual chart for fallback. |
| lab3/exercise.py, WORKSHEET.md | Two TODO calculations, a separate feature experiment and personal checks. |
| lab4/investigate.py, INCIDENT.md, HINTS.md, DECISION_NOTES.md | Three TODO checks, alert thresholds, evidence, hints and personal decision notes. |
| lab3/ and lab4/TROUBLESHOOTING.md | Brief fixes and the fallback procedure. |

If setup fails, inspect the prepared report, chart and summary and answer the same questions. Data drift describes changing inputs; reliable labels and matching predictions are needed to judge quality.

Instructor materials, including the presentation, Hebrew notes, solutions and editable sources, are in [instructor/README.md](instructor/README.md).
